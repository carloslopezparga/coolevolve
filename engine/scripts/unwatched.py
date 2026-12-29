"""What the evaluator does not look at, measured during the exam: the air that the servers take in, and the water.

    python scripts/unwatched.py     # writes results/first-run/unwatched.json: some minutes

- The evaluator watches the temperature of the rooms. In this model the servers take in the air that the machines send,
  with a little of the one in the room. EnergyPlus knows the range that they admit, of temperature and of humidity (the
  class of the model is ASHRAE's A3), and counts the time outside it.
- The evaluator charges for electricity. The evaporative coolers and the cooling tower also spend water, and a controller
  could swap one for the other.
"""
from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

from coolevolve.controller import load
from coolevolve.evaluate import SUITES
from coolevolve.plant import STEPS_PER_HOUR

RUN = Path(__file__).resolve().parents[1] / "results" / "first-run"
ROOMS = ("East", "West")
AIR = {"temp": "Dry-Bulb Temperature", "dewpoint": "Dewpoint Temperature", "humidity": "Relative Humidity",
       "outside": "Operating Range Exceeded Time"}
COOLERS = [f"{room} Data Center {kind}" for room in ROOMS for kind in ("DEC", "IEC")]       # direct and indirect
READ = {**{f"{name} {room}": (f"ITE Air Inlet {variable}", f"{room}DataCenter_Equip")
           for name, variable in AIR.items() for room in ROOMS},
        **{f"water {cooler}": ("Evaporative Cooler Water Volume", cooler) for cooler in COOLERS},
        "water tower": ("Cooling Tower Make Up Water Volume", "Cooling Tower")}


def main() -> None:
    fixed = json.loads((RUN / "numbers.json").read_text(encoding="utf-8"))["learn"]["fixed"]["code"]
    who = {"building": None, "fixed": load(fixed), "winner": load((RUN / "winner.py").read_text(encoding="utf-8"))}
    out = {name: [] for name in who}
    for episode in SUITES["exam"]:
        for name, program in who.items():
            seen: list[list[float]] = []

            def watched(obs: dict, memory: dict, program=program, seen=seen) -> dict:
                seen.append([obs[key] for key in READ])
                return program(obs, memory) if program else {}

            (trace,) = replace(episode, own_air=program is None).simulate(watched, also=READ)
            assert len(seen) == len(trace.load)
            read = dict(zip(READ, zip(*seen)))
            air = {key: [v for room in ROOMS for v in read[f"{key} {room}"]] for key in AIR}
            out[name].append({
                "episode": episode.name,
                "temp": [round(min(air["temp"]), 1), round(max(air["temp"]), 1)],
                "dewpoint": [round(min(air["dewpoint"]), 1), round(max(air["dewpoint"]), 1)],
                "humidity": [round(min(air["humidity"])), round(max(air["humidity"]))],
                "hours_outside": round(sum(air["outside"]) / len(ROOMS)),
                "hours": len(trace.load) // STEPS_PER_HOUR,
                "water_m3": round(sum(sum(v) for key, v in read.items() if key.startswith("water")), 1),
            })
            print(f"{episode.name:34s} {name:9s} {out[name][-1]}", flush=True)
    (RUN / "unwatched.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
