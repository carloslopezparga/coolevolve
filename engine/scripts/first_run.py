"""From the archives of the first run to its numbers. Everything the README says comes out of results/first-run/numbers.json.

    python scripts/first_run.py             # choose, sit the exam and write numbers.json and winner.py: some minutes
    python scripts/first_run.py parts trap  # only what each rule is worth and what the servers do: it can be repeated

The order matters. First the finalists are marked in episodes where nobody has learnt, and one wins. Only then does the
winner sit the exam, next to the best that chance found and to the best fixed numbers, which are there to compare.
"""
from __future__ import annotations

import json
import sys
from dataclasses import asdict
from pathlib import Path

from coolevolve.baselines import GRID, best_fixed
from coolevolve.evaluate import SUITES, Episode, reference, run, score
from coolevolve.evolve import Archive, choose, exam

HERE = Path(__file__).resolve().parents[1] / "results" / "first-run"
BY_THE_MODEL, BY_CHANCE = "claude", ("chance-1", "chance-2", "chance-3")
FINALISTS = 4                       # of each archive
RULES = {                           # what the winner does, and how to take it out of its text
    "follows the air outside": ('air = max(obs["outdoor_temp"] + 1.5, 12.0)', "air = warmest"),
    "lets the rooms warm up": ('"room": 27.0', '"room": 23.0'),
    "remembers yesterday's load": ("if len(seen) > 2 * DAY and", "if False and"),
    "shuts out the humid air": ('if obs["outdoor_dewpoint"] > 12.5:', "if False:"),
    "changes the water": ('water = 10.0 if obs["outdoor_temp"] < 18.0 else 5.0', "water = 7.0"),
}


def climb(archive: Archive) -> list[list[float]]:
    """[programs tried, best saving so far] every time that it gets better."""
    out, best = [], None
    for row in archive.rows:
        s = row["score"]
        if s["safe"] and (best is None or s["saving"] > best):
            best = s["saving"]
            out.append([row["id"] + 1, best])
    return [*out, [len(archive), best]]


def main() -> None:
    archives = {name: Archive(HERE / name) for name in (BY_THE_MODEL, *BY_CHANCE)}
    fixed, fixed_mark, tried = best_fixed()
    print(f"best of {tried} fixed: {fixed_mark.saving:.2f} %", flush=True)

    ranking = choose([p for a in archives.values() for p in a.best(FINALISTS)])
    who = {p.code: name for name, a in archives.items() for p in a.best(FINALISTS)}
    for p, mark in ranking:
        print(f"{who[p.code]:10s} n. {p.id:3d}  learnt {p.score.saving:6.2f} %  chosen on {mark.saving:6.2f} %  "
              f"{'safe' if mark.safe else 'NOT SAFE'}  {p.score.size} nodes", flush=True)
    winner = ranking[0][0]
    lucky = next(p for p, _ in ranking if who[p.code] != who[winner.code] and who[p.code] in BY_CHANCE)

    sat = {}
    for name, code in (("winner", winner.code), ("chance", lucky.code), ("fixed", fixed)):
        sat[name] = exam(code)
        print(name, sat[name].saving, [(r.saving, r.hottest, r.safe) for r in sat[name].results], flush=True)

    numbers = {
        "learn": {"tried": {name: len(a) for name, a in archives.items()},
                  "climb": {name: climb(a) for name, a in archives.items()},
                  "fixed": {"code": fixed, "saving": fixed_mark.saving, "tried": tried, "grid": GRID}},
        "choose": [{"by": who[p.code], "id": p.id, "size": p.score.size, "learnt": p.score.saving, **mark.as_dict()}
                   for p, mark in ranking],
        "exam": {"episodes": [e.name for e in SUITES["exam"]],
                 "building": [asdict(reference(e)) for e in SUITES["exam"]],
                 **{name: mark.as_dict() for name, mark in sat.items()}},
        "parts": parts(winner.code),
        "trap": trap(),
    }
    write(numbers)
    (HERE / "winner.py").write_text(winner.code, encoding="utf-8")


def parts(code: str) -> dict:
    """The winner without each of its rules, in the weeks that it learnt from. With a neural network this cannot be done."""
    out = {}
    for rule, (there, without) in RULES.items():
        assert code.count(there) == 1, rule
        mark = score(code.replace(there, without), "learn")
        out[rule] = {"saving": mark.saving, "safe": mark.safe}
        print("without", rule, out[rule], flush=True)
    return out


def trap() -> dict:
    """Sinergym's benchmark as it is, with its two levers, and a controller that does nothing but warm the rooms."""
    warm, out = "def controller(obs, memory):\n    return {'room': 27.0, 'water': 7.0}\n", {}
    for servers in ("published", "ashrae"):
        year = Episode("chicago", servers=servers, own_air=True)
        out[servers] = {"at 23": asdict(reference(year)), "at 27": asdict(run(warm, year))}
        print(servers, out[servers], flush=True)
    return out


def write(numbers: dict) -> None:
    (HERE / "numbers.json").write_text(json.dumps(numbers, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        main()
    else:
        done = json.loads((HERE / "numbers.json").read_text(encoding="utf-8"))
        again = {"parts": lambda: parts((HERE / "winner.py").read_text(encoding="utf-8")), "trap": trap}
        write({**done, **{name: again[name]() for name in sys.argv[1:]}})
