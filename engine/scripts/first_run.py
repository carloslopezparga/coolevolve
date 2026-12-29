"""From the archives of the first run to its numbers. Everything the README says comes out of results/first-run/numbers.json.

    python scripts/first_run.py             # choose, sit the exam and write numbers.json and winner.py: some minutes

The order matters. First the finalists are marked in episodes where nobody has learnt, and one wins. Only then does the
winner sit the exam, next to the best that chance found and to the best fixed numbers, which are there to compare.
"""
from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from coolevolve.baselines import FIXED, GRID, best_fixed
from coolevolve.evaluate import SUITES, Episode, reference, run
from coolevolve.evolve import Archive, choose, exam

HERE = Path(__file__).resolve().parents[1] / "results" / "first-run"
BY_THE_MODEL, BY_CHANCE = "claude", ("chance-1", "chance-2", "chance-3")
FINALISTS = 4                       # of each archive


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

    # The trap: the same building with the servers of EnergyPlus's example, and a controller that only warms the rooms.
    trap, real = Episode("chicago", servers="published"), Episode("chicago")
    warm = FIXED.format(27.0, 7.0, 18.0)
    numbers = {
        "learn": {"tried": {name: len(a) for name, a in archives.items()},
                  "climb": {name: climb(a) for name, a in archives.items()},
                  "fixed": {"code": fixed, "saving": fixed_mark.saving, "tried": tried, "grid": GRID}},
        "choose": [{"by": who[p.code], "id": p.id, "size": p.score.size, "learnt": p.score.saving, **mark.as_dict()}
                   for p, mark in ranking],
        "exam": {"episodes": [e.name for e in SUITES["exam"]],
                 "building": [asdict(reference(e)) for e in SUITES["exam"]],
                 **{name: mark.as_dict() for name, mark in sat.items()}},
        "trap": {"building": asdict(reference(trap)), "warm": asdict(run(warm, trap)),
                 "building_ashrae": asdict(reference(real)), "warm_ashrae": asdict(run(warm, real))},
    }
    (HERE / "numbers.json").write_text(json.dumps(numbers, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (HERE / "winner.py").write_text(winner.code, encoding="utf-8")


if __name__ == "__main__":
    main()
