"""Days of the exam with the winner at the wheel, for the page that shows them in a browser: MotionForge's workshop.

    python scripts/web_days.py ../../motionforge/src/taller/extras/winner/days.json

They are the same seven years as in the exam. Of each one, the 15th of January, April, July and October: a day that is
fixed beforehand, not one that looks good. The figures of every step are whole numbers, to weigh less: hundredths of a degree
and of the load for what the program reads, tenths of a degree and of a kilowatt for what happens.
"""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

from coolevolve.controller import load
from coolevolve.evaluate import SUITES
from coolevolve.plant import STEPS_PER_HOUR

RUN = Path(__file__).resolve().parents[1] / "results" / "first-run"
MONTHS, DAY = (1, 4, 7, 10), 24 * STEPS_PER_HOUR


def main() -> None:
    winner = (RUN / "winner.py").read_text(encoding="utf-8")
    saved = json.loads((RUN / "numbers.json").read_text(encoding="utf-8"))["exam"]["winner"]["results"]
    # the same program, writing down the load that it expects
    before = "    return {"
    assert winner.count(before) == 1
    program = load(winner.replace(before, '    memory["coming"] = coming\n' + before))
    years = []
    for episode, mark in zip(SUITES["exam"], saved, strict=True):
        read = []

        def watched(obs: dict, memory: dict, read=read) -> dict:
            asked = program(obs, memory)
            read.append((obs["outdoor_temp"], obs["outdoor_dewpoint"], obs["it_load"], memory["coming"]))
            return asked

        (mine,), (alone,) = episode.simulate(watched), episode.simulate(None)
        spent = [sum(t.cooling_kwh) + sum(t.servers_kwh) for t in (mine, alone)]
        saving = round(100 * (spent[1] - spent[0]) / sum(alone.cooling_kwh), 2)
        assert abs(saving - mark["saving"]) < 0.02, (episode.name, saving, mark["saving"])
        days = {}
        for month in MONTHS:
            first = (date(1991, month, 15) - date(1991, 1, 1)).days * DAY
            steps = slice(first, first + DAY)
            outdoor, dew, busy, coming = zip(*read[steps])
            days[month] = {
                "outdoor": [round(100 * v) for v in outdoor], "dew": [round(100 * v) for v in dew],
                "load": [round(100 * v) for v in busy], "coming": [round(100 * v) for v in coming],
                "air": [round(10 * v) for v in mine.air[steps]], "room": [round(10 * v) for v in mine.hottest[steps]],
                "kw": [round(10 * STEPS_PER_HOUR * v) for v in mine.cooling_kwh[steps]],
                "alone": [round(10 * STEPS_PER_HOUR * v) for v in alone.cooling_kwh[steps]],
                "kwh": [round(sum(v[steps]), 1) for v in (mine.cooling_kwh, alone.cooling_kwh, mine.servers_kwh,
                                                          alone.servers_kwh)],
            }
        place = episode.climate
        years.append({"id": place, "bursts": episode.load_seed is not None, "saving": mark["saving"], "days": days})
        print(episode.name, saving, {m: d["kwh"] for m, d in days.items()}, flush=True)
    out = Path(sys.argv[1])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"months": MONTHS, "years": years}, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"{out}: {out.stat().st_size / 1000:.0f} kB")


if __name__ == "__main__":
    main()
