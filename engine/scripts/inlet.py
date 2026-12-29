"""The air that the servers take in during the exam, which the evaluator does not look at: it watches the rooms.

    python scripts/inlet.py         # writes results/first-run/inlet.json: some minutes

In this model the servers take in the air that the machines send, with a little of the one in the room. EnergyPlus knows
the range that they admit, of temperature and of humidity (the class of the model is ASHRAE's A3), and counts the time
outside it.
"""
from __future__ import annotations

import json
from pathlib import Path

from coolevolve.controller import load
from coolevolve.evaluate import SUITES
from coolevolve.plant import STEPS_PER_HOUR

RUN = Path(__file__).resolve().parents[1] / "results" / "first-run"
ROOMS = ("EastDataCenter_Equip", "WestDataCenter_Equip")
READ = {"temp": "Dry-Bulb Temperature", "dewpoint": "Dewpoint Temperature", "humidity": "Relative Humidity",
        "outside": "Operating Range Exceeded Time"}


def main() -> None:
    also = {f"{name} {room}": (f"ITE Air Inlet {variable}", room) for name, variable in READ.items() for room in ROOMS}
    fixed = json.loads((RUN / "numbers.json").read_text(encoding="utf-8"))["learn"]["fixed"]["code"]
    who = {"building": None, "fixed": load(fixed), "winner": load((RUN / "winner.py").read_text(encoding="utf-8"))}
    out = {name: [] for name in who}
    for episode in SUITES["exam"]:
        for name, program in who.items():
            seen: dict[str, list[float]] = {key: [] for key in READ}

            def watched(obs: dict, memory: dict, program=program, seen=seen) -> dict:
                for key in READ:
                    seen[key] += [obs[f"{key} {room}"] for room in ROOMS]
                return program(obs, memory) if program else {}

            episode_ = episode if program else type(episode)(**{**vars(episode), "own_air": True})
            (trace,) = episode_.simulate(watched, also=also)
            assert len(seen["temp"]) == len(ROOMS) * len(trace.load)
            out[name].append({
                "episode": episode.name,
                "temp": [round(min(seen["temp"]), 1), round(max(seen["temp"]), 1)],
                "dewpoint": [round(min(seen["dewpoint"]), 1), round(max(seen["dewpoint"]), 1)],
                "humidity": [round(min(seen["humidity"])), round(max(seen["humidity"]))],
                "hours_outside": round(sum(seen["outside"]) / len(ROOMS)),
                "hours": len(trace.load) // STEPS_PER_HOUR,
            })
            print(f"{episode.name:34s} {name:9s} {out[name][-1]}", flush=True)
    (RUN / "inlet.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
