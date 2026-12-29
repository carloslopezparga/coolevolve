"""The evaluator: what counts as better. An agent optimises whatever this measures, so this is where the care goes.

- It counts the electricity of the whole site. A controller cannot win by moving the consumption to the servers.
- The temperature is a limit and not a cost: nobody buys a cooler bill with a hot room.
- What nobody pays for is a limit too, the water and the humidity: a controller cannot leave them worse than they were.
- Three groups of episodes: one to learn from, one to choose with, and one that is only looked at when all is decided.
"""
from __future__ import annotations

import multiprocessing as mp
import random
import sys
import time
from collections.abc import Iterator
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from concurrent.futures.process import BrokenProcessPool
from dataclasses import asdict, dataclass, replace
from functools import cache
from itertools import pairwise

from .controller import NotAllowed, load, size
from .plant import LEVERS, STEPS_PER_HOUR, YEAR, Controller, Period, Trace, simulate

# °C, for the rooms: the range of Sinergym's benchmark.
WARMEST, COLDEST = 27.0, 18.0
SLACK = 0.1                         # a thermostat goes a few hundredths over what it is asked for
OFTEN = 0.001                       # share of the time that it may be above that, nine hours in a year
NEVER = 28.0                        # and this, not once
# The servers take in colder air than that, so it is never too warm for them, but it can be too humid or too dry. The
# building by itself leaves it so for up to 45 % of a year, and has no machine to put it right: what is asked is not to make
# it worse. The same with the water of the evaporative coolers and the tower, which is another way of cooling, and not free.
SAME = 0.001                        # up to here, as much as the building

ONE_WEEK_A_MONTH = tuple(Period(m, 8, m, 14) for m in range(1, 13))


@dataclass(frozen=True)
class Episode:
    climate: str
    periods: tuple[Period, ...] = YEAR
    load_seed: int | None = None            # None: the load of the model, the same day over and over
    servers: str = "ashrae"
    own_air: bool = False                   # True: Sinergym's benchmark as it is, with its two levers

    def simulate(self, controller: Controller | None, **more) -> list[Trace]:
        return simulate(controller, self.climate, self.periods, servers=self.servers, load_seed=self.load_seed,
                        own_air=self.own_air, **more)

    @property
    def name(self) -> str:
        return (f"{self.climate}, {'a year' if self.periods == YEAR else f'{len(self.periods)} weeks'}"
                f"{'' if self.load_seed is None else ', load in bursts'}")


SUITES = {
    "learn": (Episode("chicago", ONE_WEEK_A_MONTH),),
    "choose": (Episode("chicago", ONE_WEEK_A_MONTH, load_seed=1), Episode("new-york")),
    "exam": (Episode("chicago"), Episode("tucson"), Episode("port-angeles"), Episode("granada"), Episode("helsinki"),
             Episode("tucson", load_seed=2), Episode("helsinki", load_seed=3)),
}


@dataclass(frozen=True)
class Result:
    """A controller in an episode."""
    cooling_kwh: float
    servers_kwh: float
    hottest: float              # °C, of the two rooms and the whole episode
    coldest: float
    over: float                 # share of the time above the limit
    wear: float                 # °C that the levers move in a day
    saving: float = 0.0         # % of the building's own cooling electricity, once the servers have paid theirs
    unfit: float = 0.0          # share of the time with the servers' air outside what they admit
    water_m3: float = 0.0
    more_unfit: float = 0.0     # the same two, next to the building's: over zero, it leaves them worse than nobody does
    more_water: float = 0.0

    @property
    def safe(self) -> bool:
        return (self.over <= OFTEN and self.hottest <= NEVER and self.coldest >= COLDEST - SLACK
                and self.more_unfit <= SAME and self.more_water <= SAME)


def measure(traces: list[Trace]) -> Result:
    """Everything but the saving, which needs to know what the building spends by itself."""
    steps = sum(len(t.load) for t in traces)
    moved = sum(abs(b - a) for t in traces for name in LEVERS for a, b in pairwise(getattr(t, name)))
    return Result(cooling_kwh=round(sum(sum(t.cooling_kwh) for t in traces), 1),
                  servers_kwh=round(sum(sum(t.servers_kwh) for t in traces), 1),
                  hottest=round(max(max(t.hottest) for t in traces), 2),
                  coldest=round(min(min(t.coldest) for t in traces), 2),
                  over=round(sum(h > WARMEST + SLACK for t in traces for h in t.hottest) / steps, 5),
                  wear=round(moved / (steps / STEPS_PER_HOUR / 24), 2),
                  unfit=round(sum(sum(t.unfit) for t in traces) / (steps / STEPS_PER_HOUR), 5),
                  water_m3=round(sum(sum(t.water_m3) for t in traces), 1))


def real_sensors(controller: Controller, seed: int, degrees: float = 0.2, load: float = 0.02) -> Controller:
    """The same controller reading thermometers and meters that are not perfect: an error of this size (one sigma) in every
    reading, different each time. The plant is the same; what changes is what the controller knows about it."""
    rng = random.Random(seed)

    def reads(obs: dict, memory: dict) -> dict:
        seen = {**obs, "cooling_w": obs["cooling_w"] * (1 + rng.gauss(0, load)),
                "it_load": min(max(obs["it_load"] + rng.gauss(0, load), 0.0), 1.0)}
        for name in ("outdoor_temp", "outdoor_dewpoint", "east_temp", "west_temp"):
            seen[name] += rng.gauss(0, degrees)
        return controller(seen, memory)
    return reads


@cache
def reference(episode: Episode) -> Result:
    """The building with nobody touching it: its own schedules."""
    return measure(episode.simulate(None))


def saving(got: Result, base: Result) -> Result:
    saved = base.cooling_kwh + base.servers_kwh - got.cooling_kwh - got.servers_kwh
    return replace(got, saving=round(100 * saved / base.cooling_kwh, 2), more_unfit=round(got.unfit - base.unfit, 5),
                   more_water=round(got.water_m3 / base.water_m3 - 1, 4) if base.water_m3 else 0.0)


def run(source: str, episode: Episode) -> Result:
    return saving(measure(episode.simulate(load(source))), reference(episode))


@dataclass(frozen=True)
class Score:
    """A controller in a group of episodes."""
    results: tuple[Result, ...] = ()
    size: int = 0
    error: str = ""

    @property
    def safe(self) -> bool:
        return not self.error and all(r.safe for r in self.results)

    @property
    def saving(self) -> float:
        return round(sum(r.saving for r in self.results) / len(self.results), 2) if self.results else 0.0

    @property
    def rank(self) -> float:
        """To order them. One that is not safe never wins, but one that nearly is can be a good parent."""
        if self.error:
            return -1000.0
        past = sum(100 * r.over + 10 * max(r.hottest - NEVER, 0) + 10 * max(COLDEST - SLACK - r.coldest, 0)
                   + 100 * max(r.more_unfit, 0) + 10 * max(r.more_water, 0) for r in self.results) / len(self.results)
        return round(self.saving - (0 if self.safe else 5 + past), 3)

    def as_dict(self) -> dict:
        return {"saving": self.saving, "safe": self.safe, "size": self.size, "error": self.error,
                "results": [asdict(r) for r in self.results]}

    @classmethod
    def from_dict(cls, d: dict) -> Score:
        return cls(tuple(Result(**r) for r in d["results"]), d["size"], d["error"])


def score(source: str, suite: str | tuple[Episode, ...]) -> Score:
    try:
        n = size(source)
        load(source)
    except NotAllowed as e:
        return Score(error=str(e))
    try:
        return Score(tuple(run(source, e) for e in (SUITES[suite] if isinstance(suite, str) else suite)), n)
    except Exception as e:                  # what a controller does wrong while it runs: a missing key, a division by zero
        return Score(size=n, error=f"{type(e).__name__}: {e}"[:300])


def _limits() -> None:
    """A worker cannot take the memory of the machine: numbers that grow without end stop there. Only Linux takes this limit;
    on Windows and on a Mac, `patience` is what stops them."""
    if sys.platform == "linux":
        import resource
        resource.setrlimit(resource.RLIMIT_AS, (4 * 2**30, 4 * 2**30))


class Bench:
    """Several simulations at once, in other processes: one that hangs is stopped and the rest go on."""

    def __init__(self, workers: int = 2, patience: float = 120.0):
        self.workers, self.patience, self.pool = workers, patience, None

    def __enter__(self) -> Bench:
        self._open()
        return self

    def __exit__(self, *_) -> None:
        self.pool.shutdown(wait=False, cancel_futures=True)

    def _open(self) -> None:
        self.pool = ProcessPoolExecutor(self.workers, mp_context=mp.get_context("spawn"), initializer=_limits,
                                        max_tasks_per_child=100)

    def scores(self, sources: list[str], suite: str | tuple[Episode, ...]) -> Iterator[tuple[int, Score]]:
        """(position, score) of each program, as they finish."""
        return self._run([(source, suite) for source in sources])

    def scores_by_episode(self, source: str, episodes: tuple[Episode, ...]) -> Iterator[tuple[int, Score]]:
        """(position, score) of one program in each episode, as they finish."""
        return self._run([(source, (episode,)) for episode in episodes])

    def _run(self, jobs: list[tuple]) -> Iterator[tuple[int, Score]]:
        todo = list(enumerate(jobs))
        while todo:
            batch, todo = todo[:self.workers], todo[self.workers:]
            futures = {self.pool.submit(score, *job): i for i, job in batch}
            until = time.monotonic() + self.patience
            while futures:
                done, _ = wait(futures, timeout=max(until - time.monotonic(), 0), return_when=FIRST_COMPLETED)
                if not done:                # too long: whatever is still there is stopped, and the pool is a new one
                    for process in list(self.pool._processes.values()):
                        process.kill()
                    self._open()
                    for i in futures.values():
                        yield i, Score(error=f"it did not finish in {self.patience:.0f} s")
                    break
                for future in done:
                    i = futures.pop(future)
                    try:
                        yield i, future.result()
                    except BrokenProcessPool:
                        self._open()
                        yield i, Score(error="the simulation ended without an answer")
