"""EnergyPlus for real: some seconds each."""
import json
import os
import shutil
import subprocess
import sys
from itertools import pairwise
from pathlib import Path

import pytest

from coolevolve import plant
from coolevolve.plant import CLIMATES, LEVERS, STEP, STEPS_PER_HOUR, Period, simulate

SINERGYM = """
import json, os, sys, types
os.chdir(sys.argv[1])
import gymnasium, numpy as np, sinergym, sinergym.simulators.eplus as eplus
class Quiet:
    n = 0
    def __getattr__(self, _): return lambda *a, **k: None
eplus.tqdm = lambda *a, **k: Quiet()
env = gymnasium.make("Eplus-datacenter_cw-chicago-continuous-v1", building_config={
    "runperiod": (1, 7, 1991, 7, 7, 1991), "timesteps_per_hour": 6})
obs, _ = env.reset(seed=0)
where = env.unwrapped.observation_variables.index("HVAC_electricity_demand_rate")
power, done = [float(obs[where])], False
while not done:
    obs, _, terminated, truncated, _ = env.step(np.array([23.0, 7.0], dtype=np.float32))
    done = terminated or truncated
    power.append(float(obs[where]))
print("POWER", json.dumps(power[:-1]))
"""


@pytest.mark.skipif(sys.platform == "win32", reason="Sinergym does not run on Windows")
def test_the_building_spends_what_sinergym_says(july, tmp_path):
    import eppy
    # Sinergym reads the design days with a dictionary of EnergyPlus's that the Python package does not bring; eppy has an
    # older one where they are the same.
    shutil.copy(Path(eppy.__file__).parent / "resources" / "iddfiles" / "Energy+V9_2_0.idd", tmp_path / "Energy+.idd")
    out = subprocess.run([sys.executable, "-W", "ignore", "-c", SINERGYM, str(tmp_path)], capture_output=True, text=True,
                         env={**os.environ, "EPLUS_PATH": str(tmp_path)}, timeout=300)
    line = next((x for x in out.stdout.splitlines() if x.startswith("POWER")), None)
    assert line, out.stderr[-2000:]
    theirs = sum(json.loads(line.removeprefix("POWER")))
    ours = sum(simulate(None, "chicago", july, servers="published")[0].cooling_w)
    assert ours == pytest.approx(theirs, rel=1e-3)


def test_the_meters_and_the_power_agree(july):
    t = simulate(None, "chicago", july)[0]
    assert len(t.load) == 7 * 24 * STEPS_PER_HOUR
    assert sum(t.cooling_kwh) == pytest.approx(sum(t.cooling_w) / STEPS_PER_HOUR / 1000, rel=0.02)
    assert 22.9 < min(t.coldest) and max(t.hottest) < 24.1         # the building holds its 23 °C


def test_nothing_is_left_out_of_the_bill(july):
    whole, site = 0.0, {"site_w": ("Facility Total Electricity Demand Rate", "Whole Building")}

    def watched(obs, memory):
        nonlocal whole
        whole += obs["site_w"] / STEPS_PER_HOUR / 1000
        return {}

    t = simulate(watched, "chicago", july, own_air=True, also=site)[0]
    # the meters add everything up; the power is a sample at the end of each step
    assert sum(t.cooling_kwh) + sum(t.servers_kwh) == pytest.approx(whole, rel=5e-3)


def test_levers_do_not_jump_nor_leave_their_range(july):
    def restless(obs, memory):
        memory["n"] = memory.get("n", 0) + 1
        extreme = 1000.0 if memory["n"] // 20 % 2 else -1000.0
        return {"room": extreme, "air": extreme}

    t = simulate(restless, "chicago", (Period(7, 1, 7, 2),))[0]
    for lever, (low, high) in LEVERS.items():
        moves = getattr(t, lever)
        assert min(moves) >= low and max(moves) <= high
        assert max(abs(b - a) for a, b in pairwise(moves)) <= STEP + 1e-9
    assert set(t.water) == {7.0}                                    # a lever that is left out stays where it was
    assert max(t.air) - min(t.air) > 5


def test_every_period_starts_from_scratch():
    lengths = []

    def counts(obs, memory):
        memory["n"] = memory.get("n", 0) + 1
        lengths.append(memory["n"])
        return {}

    a, b = simulate(counts, "chicago", (Period(1, 8, 1, 9), Period(7, 8, 7, 8)))
    assert (len(a.load), len(b.load)) == (288, 144)
    assert lengths.count(1) == 2 and max(lengths) == 288
    assert max(a.outdoor) < min(b.outdoor)


def test_a_load_in_blocks():
    t = simulate(None, "granada", (Period(4, 1, 4, 4),), load_seed=5)[0]
    changes = [i for i, (a, b) in enumerate(pairwise(t.load)) if a != b]
    assert len(set(t.load)) > 5 and all(0.35 <= x <= 1 for x in t.load)
    assert min(b - a for a, b in pairwise(changes[1:])) >= STEPS_PER_HOUR
    assert plant.bursts(500, 5) == plant.bursts(500, 5) != plant.bursts(500, 6)


def test_what_a_controller_does_wrong_comes_out(july):
    with pytest.raises(ZeroDivisionError):
        simulate(lambda obs, memory: {"room": 1 / 0}, "chicago", july)
    with pytest.raises(ValueError, match="not a number"):
        simulate(lambda obs, memory: {"room": float("nan")}, "chicago", july)


@pytest.mark.parametrize("climate", CLIMATES)
def test_climates_have_their_design_days(climate):
    where, days = plant._place(climate)
    (cold, hot), place = days.values(), next(iter(where.values()))
    assert cold["day_type"] == "WinterDesignDay" and hot["day_type"] == "SummerDesignDay"
    assert cold["maximum_dry_bulb_temperature"] < 5 < 20 < hot["maximum_dry_bulb_temperature"]
    assert -90 < place["latitude"] < 90 and {type(cold["month"]), type(hot["day_of_month"])} == {int}


def test_with_the_air_of_the_building_that_lever_does_nothing(july):
    still, moved = (simulate(lambda obs, memory, air=air: {"room": 25.0, "air": air}, "chicago", july, own_air=True)[0]
                    for air in (14.0, 22.0))
    assert still.cooling_kwh == moved.cooling_kwh and still.hottest == moved.hottest
    assert max(still.hottest) > 24.5                                # and the other two work
