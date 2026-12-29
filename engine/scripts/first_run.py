"""From the archives of the first run to its numbers. Everything the README says comes out of results/first-run/numbers.json.

    python scripts/first_run.py             # choose, sit the exam and write numbers.json and winner.py: some minutes
    python scripts/first_run.py agents      # only one part: parts (what each rule is worth), short (the winner without its
                                            # memory), tuned (that one, with its numbers by brute force), trap (what the
                                            # servers do), agents (the networks) or sensors (thermometers that are not
                                            # perfect)

The order matters. First the finalists are marked in episodes where nobody has learnt, and one wins. Only then does the
winner sit the exam, next to the best that chance found and to the best fixed numbers, which are there to compare.
"""
from __future__ import annotations

import itertools
import json
import sys
from dataclasses import asdict
from pathlib import Path

import numpy as np

from coolevolve import rl
from coolevolve.baselines import GRID, best_fixed
from coolevolve.controller import load
from coolevolve.evaluate import SUITES, Bench, Episode, real_sensors, reference, run, score
from coolevolve.evolve import Archive, choose, exam
from coolevolve.propose import Program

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
        "short": short(),
        "tuned": tuned(),
        "trap": trap(),
        "agents": agents(),
    }
    write(numbers)
    write({**numbers, "sensors": sensors(numbers)})
    (HERE / "winner.py").write_text(winner.code, encoding="utf-8")


def parts(code: str) -> dict:
    """The winner without each of its rules, where it learnt and in the exam. With a neural network this cannot be done."""
    out = {}
    for rule, (there, without) in RULES.items():
        assert code.count(there) == 1, rule
        less = code.replace(there, without)
        mark, sat = score(less, "learn"), exam(less)
        out[rule] = {"saving": mark.saving, "safe": mark.safe,
                     "exam": {"saving": sat.saving, "safe": sat.safe, "each": [r.saving for r in sat.results]}}
        print("without", rule, out[rule], flush=True)
    return out


def short() -> dict:
    """The winner without its memory, written again by hand: half as long. With bad sensors, both are the same program."""
    code = (HERE / "short.py").read_text(encoding="utf-8")
    out = {"learn": score(code, "learn").as_dict(), "exam": exam(code).as_dict()}
    print("short", {name: (mark["saving"], mark["safe"]) for name, mark in out.items()}, flush=True)
    return out


def tuned() -> dict:
    """The short one with every number chosen by brute force: what was left to gain in them once the shape is known."""
    code = (HERE / "short.py").read_text(encoding="utf-8")
    there = ("out + 1.5,", "18.2", "dp > 12.5", "out < 18:")
    assert all(text in code for text in there)
    codes = []
    for numbers in itertools.product((0, 0.5, 1, 1.5, 2, 3), (18.0, 18.2), (10, 12.5, 15, 99), (-99, 12, 18, 99)):
        other = code
        for text, new in zip(there, ("out + {},", "{}", "dp > {}", "out < {}:")):
            other = other.replace(text, new.format(numbers[there.index(text)]))
        codes.append(other)
    with Bench(2, patience=400) as bench:
        learnt = dict(bench.scores(codes, "learn"))
    finalists = sorted(range(len(codes)), key=lambda i: learnt[i].rank, reverse=True)[:6]
    best, mark = choose([Program(codes[i], learnt[i], i) for i in finalists])[0]
    out = {"tried": len(codes), "code": best.code, "learn": best.score.as_dict(), "choose": mark.as_dict(),
           "exam": exam(best.code).as_dict()}
    print("tuned", {name: (out[name]["saving"], out[name]["safe"]) for name in SUITES}, flush=True)
    return out


def trap() -> dict:
    """Sinergym's benchmark as it is, with its two levers, and a controller that does nothing but warm the rooms."""
    warm, out = "def controller(obs, memory):\n    return {'room': 27.0, 'water': 7.0}\n", {}
    for servers in ("published", "ashrae"):
        year = Episode("chicago", servers=servers, own_air=True)
        out[servers] = {"at 23": asdict(reference(year)), "at 27": asdict(run(warm, year))}
        print(servers, out[servers], flush=True)
    return out


def agents() -> dict:
    """The networks of coolevolve/rl.py, with the same marks. The fine is what they pay for each step over the limit."""
    out = {}
    for name in ("ppo", "sac"):
        history = json.loads((HERE / name / "history.json").read_text(encoding="utf-8"))
        kept = np.load(HERE / name / "network.npz")
        program = rl.frozen(HERE / name / "network.npz")
        out[name] = {
            "episodes": history[-1]["episodes"], "weights": int(sum(kept[k].size for k in kept.files if k != "kind")),
            "climb": [[h["episodes"], h["saving"], h["safe"]] for h in history],
            **{suite: rl.mark(program, SUITES[suite]).as_dict() for suite in SUITES},
        }
        print(name, {k: (v["saving"], v["safe"], [(r["saving"], r["hottest"], r["over"], r["wear"]) for r in v["results"]])
                     for k, v in out[name].items() if k in SUITES}, flush=True)
    return out


def sensors(numbers: dict) -> dict:
    """Each one in the weeks that it learnt from, with thermometers and meters that are not perfect, five times."""
    rows = {name: Archive(HERE / name).rows for name in BY_CHANCE}
    learnt = max((row for r in rows.values() for row in r if row["score"]["safe"]), key=lambda row: row["score"]["saving"])
    lucky = next(c for c in numbers["choose"] if c["by"] in BY_CHANCE)
    who = {"winner": load((HERE / "winner.py").read_text(encoding="utf-8")),
           "fixed": load(numbers["learn"]["fixed"]["code"]),
           "chance, the best at learning": load(learnt["code"]), "chance": load(rows[lucky["by"]][lucky["id"]]["code"]),
           **{name: rl.frozen(HERE / name / "network.npz") for name in ("ppo", "sac")}}
    out = {}
    for name, controller in who.items():
        marks = [rl.mark(real_sensors(controller, seed), SUITES["learn"]) for seed in range(5)]
        out[name] = {"saving": [m.saving for m in marks], "safe": [m.safe for m in marks],
                     "hottest": max(m.results[0].hottest for m in marks), "wear": max(m.results[0].wear for m in marks)}
        if name == "winner":
            sat = rl.mark(real_sensors(controller, 0), SUITES["exam"])
            out[name]["exam"] = {"saving": sat.saving, "safe": sat.safe}
        print(name, out[name], flush=True)
    return out


def write(numbers: dict) -> None:
    (HERE / "numbers.json").write_text(json.dumps(numbers, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        main()
    else:
        done = json.loads((HERE / "numbers.json").read_text(encoding="utf-8"))
        again = {"parts": lambda: parts((HERE / "winner.py").read_text(encoding="utf-8")), "short": short, "tuned": tuned,
                 "trap": trap, "agents": agents, "sensors": lambda: sensors(done)}
        write({**done, **{name: again[name]() for name in sys.argv[1:]}})
