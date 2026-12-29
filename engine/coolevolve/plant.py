"""The data centre: Sinergym's two-zone model, run by EnergyPlus with a controller at the wheel.

Sinergym brings the building, the weather files and the rules of its benchmark: six steps an hour and the design days of
each climate. EnergyPlus is called directly, without an agent loop in between: a year takes about ten seconds, and it also
runs on Windows, where Sinergym does not. `tests/test_plant.py` checks that both give the same energy.
"""
from __future__ import annotations

import importlib.util
import json
import random
import shutil
import tempfile
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from functools import lru_cache
from itertools import chain
from pathlib import Path

STEPS_PER_HOUR = 6
BUILDING = "2ZoneDataCenterHVAC_wEconomizer_CW.epJSON"
CLIMATES = {
    "chicago": "USA_IL_Chicago-OHare.Intl.AP.725300_TMY3",          # these four are Sinergym's data centre benchmark
    "tucson": "USA_AZ_Davis-Monthan.AFB.722745_TMY3",
    "new-york": "USA_NY_New.York-J.F.Kennedy.Intl.AP.744860_TMY3",
    "port-angeles": "USA_WA_Port.Angeles-William.R.Fairchild.Intl.AP.727885_TMY3",
    "granada": "ESP_Granada.084190_SWEC",                           # and these come with it for other buildings
    "helsinki": "FIN_Helsinki.029740_IWEC",
}

# What a controller moves, in °C. The benchmark moves the first two. The third is the one that a real data centre moves
# first, and there it is fixed: the building sends the air at 18 °C whenever that is enough.
LEVERS = {
    "room": (20.0, 27.0),       # what the thermostats ask for. The benchmark lets it go to 30, past what ASHRAE recommends
    "water": (5.0, 10.0),       # the chilled water that leaves the chiller
    "air": (12.0, 24.0),        # the air that the machines send to the servers
}
SCHEDULES = {"room": "Cooling Setpoints", "water": "CW Loop Temp Schedule", "air": "Supply Air"}
AS_BUILT = {"room": 23.0, "water": 7.0, "air": 18.0}
STEP = 1.0                      # the most that a lever moves in ten minutes: a real plant does not jump

# What a controller reads: nothing that a real building does not know.
SENSORS = {
    "outdoor_temp": ("Site Outdoor Air Drybulb Temperature", "Environment"),
    "outdoor_dewpoint": ("Site Outdoor Air Dewpoint Temperature", "Environment"),
    "it_load": ("Schedule Value", "Data Center CPU Loading Schedule"),
    "east_temp": ("Zone Air Temperature", "East Zone"),
    "west_temp": ("Zone Air Temperature", "West Zone"),
    "cooling_w": ("Facility Total HVAC Electricity Demand Rate", "Whole Building"),
}
METERS = {                      # what the evaluator reads: the meters of the building, not samples of its power
    "cooling_kwh": ("Electricity:HVAC", "Electricity:Plant"),           # fans and evaporative coolers; chiller, pumps, tower
    "servers_kwh": ("Electricity:Building",),                           # the servers, their losses and the lights
    "water_m3": ("Water:Facility",),                                    # evaporative coolers and tower
}
UNIT = {"cooling_kwh": 3.6e6, "servers_kwh": 3.6e6, "water_m3": 1.0}    # joules in a kWh
# And how long the air that the servers take in has been outside what they admit. EnergyPlus knows it: their class in the
# model is ASHRAE's A3, which leaves out the air with more than 85 % of humidity and the very dry one.
INLETS = {room: ("ITE Air Inlet Operating Range Exceeded Time", f"{room}DataCenter_Equip") for room in ("East", "West")}

Levers = dict[str, float]
Controller = Callable[[dict, dict], Levers]     # (what it reads, its memory) -> what it asks for; a lever left out stays


@dataclass(frozen=True)
class Period:
    """Days of one year, both included."""
    month: int
    day: int
    end_month: int
    end_day: int


YEAR = (Period(1, 1, 12, 31),)


@dataclass
class Trace:
    """What happened in a period, step by step."""
    outdoor: list[float] = field(default_factory=list)
    load: list[float] = field(default_factory=list)
    hottest: list[float] = field(default_factory=list)      # the warmer of the two rooms
    coldest: list[float] = field(default_factory=list)
    cooling_w: list[float] = field(default_factory=list)
    cooling_kwh: list[float] = field(default_factory=list)
    servers_kwh: list[float] = field(default_factory=list)
    water_m3: list[float] = field(default_factory=list)
    unfit: list[float] = field(default_factory=list)        # hours of the step with the servers' air outside their class
    room: list[float] = field(default_factory=list)
    water: list[float] = field(default_factory=list)
    air: list[float] = field(default_factory=list)


class SimulationFailed(RuntimeError):
    pass


# ------------------------------------------------------------------------------------------------------------ the model
def _data() -> Path:
    spec = importlib.util.find_spec("sinergym")         # found, not imported: importing it fails on Windows
    if spec is None or not spec.submodule_search_locations:
        raise SimulationFailed("Sinergym is not installed: pip install -e engine")
    return Path(spec.submodule_search_locations[0]) / "data"


DESIGN_DAY = (
    "month", "day_of_month", "day_type", "maximum_dry_bulb_temperature", "daily_dry_bulb_temperature_range",
    "dry_bulb_temperature_range_modifier_type", "dry_bulb_temperature_range_modifier_day_schedule_name",
    "humidity_condition_type", "wetbulb_or_dewpoint_at_maximum_dry_bulb", "humidity_condition_day_schedule_name",
    "humidity_ratio_at_maximum_dry_bulb", "enthalpy_at_maximum_dry_bulb", "daily_wet_bulb_temperature_range",
    "barometric_pressure", "wind_speed", "wind_direction", "rain_indicator", "snow_indicator",
    "daylight_saving_time_indicator", "solar_model_indicator", "beam_solar_day_schedule_name",
    "diffuse_solar_day_schedule_name", "ashrae_clear_sky_optical_depth_for_beam_irradiance_taub",
    "ashrae_clear_sky_optical_depth_for_diffuse_irradiance_taud", "sky_clearness",
)
COLDEST_DAY, HOTTEST_DAY = "Ann Htg 99.6% Condns DB", "Ann Clg .4% Condns DB=>MWB"      # the two that Sinergym takes


def _value(text: str):
    for kind in (int, float):
        try:
            return kind(text)
        except ValueError:
            pass
    return "WetBulb" if text.lower() == "wetbulb" else text


@lru_cache
def _place(climate: str) -> tuple[dict, dict]:
    """The location and the design days of a climate: the machines are sized for them, as Sinergym does."""
    text = (_data() / "weather" / f"{CLIMATES[climate]}.ddy").read_text(encoding="latin-1")
    objects = [[f.strip() for f in o.split(",")] for o in "".join(
        line.split("!")[0] + "\n" for line in text.splitlines()).split(";")]
    where = next(o for o in objects if o[0].lower() == "site:location")
    days = {}
    for wanted in (COLDEST_DAY, HOTTEST_DAY):
        o = next(o for o in objects if o[0].lower() == "sizingperiod:designday" and wanted in o[1])
        days[o[1].lower()] = {k: _value(v) for k, v in zip(DESIGN_DAY, o[2:]) if v}
    return ({where[1].lower(): dict(zip(("latitude", "longitude", "time_zone", "elevation"), map(float, where[2:6])))},
            days)


def _building(climate: str, periods: Iterable[Period], servers: str, free_air: bool, sensors: dict) -> dict:
    model = json.loads((_data() / "buildings" / BUILDING).read_text(encoding="utf-8"))
    model["Site:Location"], model["SizingPeriod:DesignDay"] = _place(climate)
    next(iter(model["Timestep"].values()))["number_of_timesteps_per_hour"] = STEPS_PER_HOUR
    like = next(iter(model["RunPeriod"].values()))
    model["RunPeriod"] = {
        f"period {i}": {**like, "begin_month": p.month, "begin_day_of_month": p.day, "begin_year": 1991,
                        "end_month": p.end_month, "end_day_of_month": p.end_day, "end_year": 1991}
        for i, p in enumerate(periods)}
    for period in model["RunPeriod"].values():
        period.pop("day_of_week_for_start_day", None)       # the year says it, and no schedule here depends on it
    model["Output:Variable"] = {
        f"o{i}": {"key_value": key, "variable_name": name, "reporting_frequency": "Timestep"}
        for i, (name, key) in enumerate(sensors.values())}
    if free_air:
        _free_the_air(model)
    if servers == "ashrae":
        calibrate_servers(model)
    elif servers != "published":
        raise ValueError(servers)
    return model


def _free_the_air(model: dict) -> None:
    """The third lever. The model works out the temperature of the air for each room, always between 12 and 18 °C, and
    nearly always it is 18. Here a schedule says it, and a schedule can be moved."""
    of_the_rooms = model.pop("SetpointManager:SingleZone:Cooling")
    for name, manager in of_the_rooms.items():
        model["SetpointManager:Scheduled"][f"{name} by schedule"] = {
            "control_variable": "Temperature", "schedule_name": SCHEDULES["air"],
            "setpoint_node_or_nodelist_name": manager["setpoint_node_or_nodelist_name"]}
    model["Schedule:Compact"][SCHEDULES["air"]] = {
        **model["Schedule:Compact"][SCHEDULES["room"]],
        "data": [{"field": f} for f in ("Through: 12/31", "For: AllDays", "Until: 24:00", AS_BUILT["air"])]}


def calibrate_servers(model: dict) -> None:
    """Servers that spend 5 % more with air at 30 °C than at 15 °C.

    The model brings the example curve of EnergyPlus's manual, where the power of the processors doubles between those two
    temperatures. ASHRAE puts it at 3 to 7 %, fans included (Thermal Guidelines, 3rd edition, page 25 and its errata of
    6 September 2012). With the example curve every degree in the room costs the servers more than cooling saves."""
    model["Curve:Biquadratic"]["Data Center Servers Power fLoadTemp"].update(
        coefficient1_constant=0.0, coefficient2_x=0.95, coefficient3_x_2=0.0, coefficient4_y=0.0, coefficient5_y_2=0.0,
        coefficient6_x_y=0.05 / 15)
    for rack in model["ElectricEquipment:ITE:AirCooled"].values():
        rack["design_fan_power_input_fraction"] = 0.0       # they are inside those 3 to 7 %


# ------------------------------------------------------------------------------------------------ the load of the servers
def bursts(steps: int, seed: int) -> list[float]:
    """A load that comes in blocks, like training jobs do: from one to twelve hours, anywhere between 35 and 100 %."""
    rng, out = random.Random(seed), []
    while len(out) < steps:
        out += [round(rng.uniform(0.35, 1.0), 2)] * rng.randint(STEPS_PER_HOUR, 12 * STEPS_PER_HOUR)
    return out[:steps]


# ------------------------------------------------------------------------------------------------------------ simulating
def simulate(controller: Controller | None, climate: str, periods: Iterable[Period] = YEAR, *, servers: str = "ashrae",
             load_seed: int | None = None, own_air: bool = False, into: list[Trace] | None = None,
             also: dict[str, tuple[str, str]] | None = None) -> list[Trace]:
    """Run EnergyPlus once and return what happened in each period. Without a controller, the building as it is.

    With `load_seed` the servers' load comes in blocks (`bursts`) instead of the same day over and over. With `own_air` the
    building goes on working out the temperature of its air, as in Sinergym's benchmark, and that lever does nothing. With
    `into`, the traces can be followed from outside while they are being written. With `also`, more variables of EnergyPlus
    are read, and the controller gets them: to study a program, and not for a program to use."""
    from pyenergyplus.api import EnergyPlusAPI

    periods = list(periods)
    free_air, sensors = controller is not None and not own_air, {**SENSORS, **(also or {})}
    variables = {**sensors, **{f"inlet {room}": where for room, where in INLETS.items()}}
    traces = [] if into is None else into
    traces += [Trace() for _ in periods]
    problem: list[BaseException] = []
    handles: dict[str, int] = {}
    now: dict = {}
    api = EnergyPlusAPI()
    ex, state = api.exchange, api.state_manager.new_state()
    api.runtime.set_console_output_status(state, False)

    def prepare(s) -> None:
        for name, (variable, key) in variables.items():
            handles[name] = ex.get_variable_handle(s, variable, key)
        for meter in chain(*METERS.values()):
            handles[meter] = ex.get_meter_handle(s, meter)
        for lever, schedule in {**SCHEDULES, "load": "Data Center CPU Loading Schedule"}.items():
            if lever != "air" or free_air:
                handles[f"set {lever}"] = ex.get_actuator_handle(s, "Schedule:Compact", "Schedule Value", schedule)
        missing = [name for name, handle in handles.items() if handle < 0]
        if missing:
            raise SimulationFailed(f"EnergyPlus does not know: {', '.join(missing)}")

    def begin(s) -> None:                       # every period starts from the building as it is, and with no memory
        now.clear()
        for name, handle in handles.items():
            if name.startswith("set "):
                ex.reset_actuator(s, handle)

    def step(s) -> None:
        if problem or not ex.api_data_fully_ready(s) or ex.warmup_flag(s) or ex.kind_of_sim(s) != 3:
            return
        try:
            if not handles:
                prepare(s)
            if not now:
                # the design days come first, so the periods are the last environments
                now.update(trace=next(t for t in traces if not t.load), memory={}, levers=dict(AS_BUILT))
                now["load"] = bursts(366 * 24 * STEPS_PER_HOUR, load_seed) if load_seed is not None else None
            trace, levers = now["trace"], now["levers"]
            read = {name: ex.get_variable_value(s, handles[name]) for name in sensors}
            trace.outdoor.append(read["outdoor_temp"])
            trace.load.append(read["it_load"])
            trace.hottest.append(max(read["east_temp"], read["west_temp"]))
            trace.coldest.append(min(read["east_temp"], read["west_temp"]))
            trace.cooling_w.append(read["cooling_w"])
            for name, meters in METERS.items():
                getattr(trace, name).append(sum(ex.get_meter_value(s, handles[m]) for m in meters) / UNIT[name])
            trace.unfit.append(sum(ex.get_variable_value(s, handles[f"inlet {room}"]) for room in INLETS) / len(INLETS))
            for lever, value in levers.items():
                getattr(trace, lever).append(value)
            asked = controller({"month": ex.month(s), "hour": ex.hour(s) + ex.minutes(s) / 60, **read, **levers},
                               now["memory"]) if controller else {}
            for lever, (low, high) in LEVERS.items():
                if lever not in asked or f"set {lever}" not in handles:
                    continue
                wanted = float(asked[lever])
                if wanted != wanted:
                    raise ValueError(f"{lever} is not a number")
                wanted = min(max(wanted, low), high)
                levers[lever] = min(max(wanted, levers[lever] - STEP), levers[lever] + STEP)
                ex.set_actuator_value(s, handles[f"set {lever}"], levers[lever])
            if now["load"]:
                ex.set_actuator_value(s, handles["set load"], now["load"][len(trace.load)])
        except BaseException as e:              # an exception does not cross EnergyPlus: it is kept, and it ends there
            problem.append(e)
            api.runtime.stop_simulation(s)

    api.runtime.callback_begin_new_environment(state, begin)
    api.runtime.callback_end_zone_timestep_after_zone_reporting(state, step)
    folder = Path(tempfile.mkdtemp(prefix="coolevolve-"))
    try:
        model = folder / "model.epJSON"
        model.write_text(json.dumps(_building(climate, periods, servers, free_air, variables)), encoding="utf-8")
        code = api.runtime.run_energyplus(state, [
            "-w", str(_data() / "weather" / f"{CLIMATES[climate]}.epw"), "-d", str(folder / "out"), str(model)])
        if problem:
            raise problem[0]
        if code:
            log = folder / "out" / "eplusout.err"
            raise SimulationFailed(log.read_text(encoding="utf-8", errors="replace")[-1500:] if log.exists() else code)
        if not all(t.load for t in traces):
            raise SimulationFailed("EnergyPlus skipped a period")
        return traces
    finally:
        api.state_manager.delete_state(state)
        shutil.rmtree(folder, ignore_errors=True)
