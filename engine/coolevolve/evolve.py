"""The loop: choose parents, get a new program, simulate it, keep it. Everything that is tried stays in the archive.

The archive is a text file with one program per line, the good ones and the bad ones, with who wrote each and what came out
of it. A run can stop and go on from there, and anyone can go over it afterwards.
"""
from __future__ import annotations

import json
import random
import time
from collections.abc import Callable, Iterable, Sequence
from pathlib import Path

from .evaluate import SUITES, Bench, Score, score
from .propose import SEED, Program, Spent
from .report import look

PRICE_OF_A_NODE = 0.002             # % of saving: between two that do the same, the one that is easier to read


def merit(p: Program) -> float:
    return p.score.rank - PRICE_OF_A_NODE * p.score.size


class Archive:
    def __init__(self, folder: Path):
        self.file = Path(folder) / "archive.jsonl"
        self.rows: list[dict] = []
        if self.file.exists():
            self.rows = [json.loads(line) for line in self.file.read_text(encoding="utf-8").splitlines() if line]
        self.file.parent.mkdir(parents=True, exist_ok=True)

    def add(self, code: str, result: Score, by: str, parents: Sequence[int] = (), note: str = "") -> Program:
        row = {"id": len(self.rows), "by": by, "parents": list(parents), "score": result.as_dict(), "code": code}
        if note:
            row["note"] = note
        self.rows.append(row)
        with self.file.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        return self._program(row)

    @staticmethod
    def _program(row: dict) -> Program:
        return Program(row["code"], Score.from_dict(row["score"]), row["id"])

    def __len__(self) -> int:
        return len(self.rows)

    def __contains__(self, code: str) -> bool:
        return any(row["code"] == code for row in self.rows)

    def best(self, n: int = 1, *, safe: bool = True) -> list[Program]:
        """The first ones, and only one of those that do exactly the same."""
        out, seen = [], set()
        for p in sorted((self._program(r) for r in self.rows if not r["score"]["error"]), key=merit, reverse=True):
            does = tuple((r.cooling_kwh, r.servers_kwh) for r in p.score.results)
            if does not in seen and (p.score.safe or not safe):
                seen.add(does)
                out.append(p)
            if len(out) == n:
                break
        return out

    def failures(self, n: int = 2) -> list[Program]:
        return [self._program(r) for r in self.rows[-12:] if not r["score"]["safe"]][-n:]

    def parents(self, rng: random.Random, n: int = 3) -> list[Program]:
        """Half the time the best one goes first; if not, one of the next. The rest are there to give ideas."""
        good = self.best(12, safe=False)
        first = good[0] if rng.random() < 0.5 else rng.choices(good, [0.75 ** i for i in range(len(good))])[0]
        others = [p for p in good if p.id != first.id]
        return [first, *rng.sample(others, min(n - 1, len(others)))]


def evolve(archive: Archive, propose: Callable, budget: int, *, workers: int = 2, seed: int = 0,
           suite: str = "learn", say: Callable[[str], None] = print) -> Program:
    """Try programs until the archive has `budget`, or until their author cannot write any more. Returns the best one that
    keeps within the limits."""
    rng, start = random.Random(seed + len(archive)), time.monotonic()
    with Bench(workers) as bench:
        if not archive.rows:
            for _, result in bench.scores([SEED], suite):
                archive.add(SEED, result, "seed")
        while len(archive) < budget:
            batch = []
            for _ in range(min(workers, budget - len(archive))):
                parents = archive.parents(rng)
                try:
                    code = propose(parents, archive.failures(), lambda p=parents[0]: look(p.code, {"building": None}))
                except Spent as e:              # what it has already written is marked, and the run ends there
                    say(f"it stops here: {e}")
                    budget = len(archive) + len(batch)
                    break
                if code not in archive and all(code != c for c, _ in batch):
                    batch.append((code, [p.id for p in parents]))
            before = archive.best()
            for i, result in bench.scores([code for code, _ in batch], suite):
                archive.add(batch[i][0], result, propose.name, batch[i][1])
            now = archive.best()
            if now and (not before or now[0].id != before[0].id):
                say(f"{len(archive):5d} tried  {time.monotonic() - start:6.0f} s   {now[0].score.saving:6.2f} %   "
                    f"{now[0].score.size:3d} nodes")
    return archive.best()[0]


def choose(candidates: Iterable[Program], workers: int = 2) -> list[tuple[Program, Score]]:
    """The finalists again, in episodes where none of them has learnt. The first of the list is the winner."""
    candidates = list(candidates)
    with Bench(workers, patience=400) as bench:
        marks = dict(bench.scores([p.code for p in candidates], "choose"))
    return sorted(((p, marks[i]) for i, p in enumerate(candidates)),
                  key=lambda pair: pair[1].rank - PRICE_OF_A_NODE * pair[0].score.size, reverse=True)


def exam(code: str, workers: int = 2) -> Score:
    """The hidden episodes. Once, with the winner already chosen: nothing is changed after looking at this."""
    with Bench(workers, patience=400) as bench:
        parts = dict(bench.scores_by_episode(code, SUITES["exam"]))
    return Score(tuple(parts[i].results[0] for i in range(len(SUITES["exam"])) if parts[i].results),
                 next(iter(parts.values())).size, next((p.error for p in parts.values() if p.error), ""))


__all__ = ["Archive", "choose", "evolve", "exam", "merit", "score"]
