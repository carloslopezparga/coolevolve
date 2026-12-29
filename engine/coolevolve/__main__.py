"""The command line: python -m coolevolve --help"""
from __future__ import annotations

import argparse
import json
import os
import random
import sys
from pathlib import Path

from .baselines import best_fixed
from .controller import size
from .evaluate import SUITES, Score, score
from .evolve import Archive, choose, evolve, exam
from .propose import SEED, Chance, Claude, brief
from .report import look

RUNS = Path(__file__).resolve().parents[1] / "runs"


def _table(episodes, result: Score) -> str:
    lines = [f"{'':38s}{'saves':>9s}{'cooling':>14s}{'servers':>14s}{'hottest':>10s}{'over 27 °C':>12s}"
             f"{'water':>8s}{'unfit air':>11s}"]
    for episode, r in zip(episodes, result.results):
        lines.append(f"{episode.name:38s}{r.saving:7.2f} %{r.cooling_kwh:10,.0f} kWh{r.servers_kwh:10,.0f} kWh"
                     f"{r.hottest:7.2f} °C{100 * r.over:10.2f} %{100 * r.more_water:+6.0f} %{100 * r.more_unfit:+9.1f} %"
                     f"{'' if r.safe else '  NOT SAFE'}")
    return "\n".join([*lines, "The last two, next to the building by itself: over zero, it is out."])


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="coolevolve", description="Controllers for a data centre, written as code and marked "
                                 "by EnergyPlus.")
    ap.add_argument("--workers", type=int, default=min(4, os.cpu_count() or 1), help="simulations at once")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("try", help="mark one controller")
    p.add_argument("file", type=Path)
    p.add_argument("--in", dest="suite", choices=("learn", "choose"), default="learn")
    p = sub.add_parser("look", help="where the electricity goes, and when it gets too hot")
    p.add_argument("file", type=Path)
    sub.add_parser("fixed", help="the best that three fixed numbers can do")
    p = sub.add_parser("evolve", help="run the loop")
    p.add_argument("run", help="name of the folder, inside engine/runs; if it exists, it goes on from there")
    p.add_argument("--with", dest="who", choices=("chance", "claude"), default="chance")
    p.add_argument("--model", default="claude-sonnet-5-6")
    p.add_argument("--budget", type=int, default=200, help="programs in the archive when it ends")
    p.add_argument("--most", type=int, help="with claude: tokens that it may write in all, which is what costs money")
    p.add_argument("--seed", type=int, default=0)
    p = sub.add_parser("ask", help="print what the next author needs to know: a person, or an agent without an API")
    p.add_argument("run")
    p = sub.add_parser("tell", help="mark a program written by somebody else, and keep it in the run")
    p.add_argument("run")
    p.add_argument("file", type=Path)
    p.add_argument("--by", required=True, help="who wrote it")
    p.add_argument("--note", default="", help="what it changes and why")
    p = sub.add_parser("choose", help="the winner of one or more runs, in episodes where none of them learnt")
    p.add_argument("run", nargs="+")
    p.add_argument("--finalists", type=int, default=6, help="of each run")
    p = sub.add_parser("exam", help="the hidden episodes: once, when everything is decided")
    p.add_argument("file", type=Path)
    a = ap.parse_args(argv)

    if a.cmd == "try":
        result = score(a.file.read_text(encoding="utf-8"), a.suite)
        print(result.error or _table(SUITES[a.suite], result))
        return 0 if result.safe else 1
    if a.cmd == "look":
        print(look(a.file.read_text(encoding="utf-8"), {"building": None}))
    elif a.cmd == "fixed":
        code, result, tried = best_fixed(a.workers)
        print(f"The best of {tried}:\n\n{code}\n{_table(SUITES['learn'], result)}")
    elif a.cmd == "evolve":
        archive = Archive(RUNS / a.run)
        author = Claude(a.model, most=a.most) if a.who == "claude" else Chance(a.seed + len(archive))
        best = evolve(archive, author, a.budget, workers=a.workers, seed=a.seed)
        print(f"\n{best.code}\n{_table(SUITES['learn'], best.score)}")
        if a.who == "claude":
            print(f"\n{author.name}: {author.tokens['input']:,} tokens read and {author.tokens['output']:,} written")
    elif a.cmd == "ask":
        archive = Archive(RUNS / a.run)
        if not archive.rows:
            archive.add(SEED, score(SEED, "learn"), "seed")
        parents = archive.parents(random.Random(len(archive)))
        print(brief(parents, archive.failures(), look(parents[0].code, {"building": None})))
    elif a.cmd == "tell":
        archive, code = Archive(RUNS / a.run), a.file.read_text(encoding="utf-8")
        result = score(code, "learn")
        before = archive.best()
        program = archive.add(code, result, a.by, note=a.note)
        print(result.error or _table(SUITES["learn"], result))
        print(f"\nnumber {program.id}, {size(code) if not result.error else 0} nodes"
              + (", the best so far" if archive.best() and archive.best()[0].id == program.id else "")
              + (f" (before: {before[0].score.saving:.2f} %)" if before else ""))
        return 0 if result.safe else 1
    elif a.cmd == "choose":
        finalists = [p for run in a.run for p in Archive(RUNS / run).best(a.finalists)]
        for program, mark in choose(finalists, a.workers):
            print(f"\n{program.code}\n{_table(SUITES['choose'], mark)}")
    else:
        code = a.file.read_text(encoding="utf-8")
        result = exam(code, a.workers)
        print(result.error or _table(SUITES["exam"], result))
        print(json.dumps(result.as_dict()), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
