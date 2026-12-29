"""What there is to beat. Winning against a building that nobody has adjusted says little, so there is also the best that
three fixed numbers can do: whatever a controller adds on top of that, it adds by deciding."""
from __future__ import annotations

from itertools import product

from .evaluate import Bench, Score

FIXED = '''def controller(obs, memory):
    return {{"room": {}, "water": {}, "air": {}}}
'''
GRID = {"room": (25.0, 26.0, 27.0), "water": (5.0, 7.0, 10.0), "air": (15.0, 16.0, 17.0, 17.5, 18.0, 18.5, 19.0, 20.0)}


def best_fixed(workers: int = 2, suite: str = "learn") -> tuple[str, Score, int]:
    """(program, score, how many were tried) of the best three numbers that keep within the limits."""
    programs = [FIXED.format(*numbers) for numbers in product(*GRID.values())]
    with Bench(workers) as bench:
        marks = dict(bench.scores(programs, suite))
    i = max((i for i in marks if marks[i].safe), key=lambda i: marks[i].saving)
    return programs[i], marks[i], len(programs)
