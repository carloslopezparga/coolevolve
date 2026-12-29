"""What a mark does not say: where the electricity goes, and when a room got too hot. It is what an engineer would look at
before writing the next version, and it goes to the model too."""
from __future__ import annotations

from functools import lru_cache
from itertools import pairwise
from statistics import fmean

from .controller import load
from .evaluate import SLACK, SUITES, WARMEST, Episode
from .plant import LEVERS, STEPS_PER_HOUR, Trace

BANDS = (-40, -6, 0, 6, 10, 12, 14, 16, 18, 20, 22, 24, 27, 50)      # °C outside


@lru_cache(maxsize=32)
def traces(source: str | None, episode: Episode) -> tuple[Trace, ...]:
    return tuple(episode.simulate(load(source) if source else None))


def _by_band(runs: tuple[Trace, ...]) -> list[list[tuple[Trace, int]]]:
    found: list[list[tuple[Trace, int]]] = [[] for _ in BANDS[1:]]
    for t in runs:
        for i, outside in enumerate(t.outdoor):
            found[next(b for b, high in enumerate(BANDS[1:]) if outside < high)].append((t, i))
    return found


def look(source: str, others: dict[str, str | None] | None = None, episode: Episode = SUITES["learn"][0]) -> str:
    """Cooling power by outdoor temperature next to other controllers, what nobody pays for, and the times that it went over
    the limit."""
    columns = {"this one": source, **(others or {})}
    bands = {name: _by_band(traces(code, episode)) for name, code in columns.items()}
    steps = sum(len(band) for band in bands["this one"])
    out = ["Average power of the cooling, in kW, by outdoor temperature:", "",
           f"{'outside':>12s}{'of the time':>13s}" + "".join(f"{name:>12s}" for name in columns) + f"{'its air':>12s}"]
    for b, (low, high) in enumerate(pairwise(BANDS)):
        mine = bands["this one"][b]
        if not mine:
            continue
        name = f"under {high}" if b == 0 else f"over {low}" if high == BANDS[-1] else f"{low} to {high}"
        power = [fmean(t.cooling_kwh[i] for t, i in bands[c][b]) * STEPS_PER_HOUR for c in columns]
        out.append(f"{name:>12s}{100 * len(mine) / steps:11.1f} %" + "".join(f"{p:12.1f}" for p in power)
                   + f"{fmean(t.air[i] for t, i in mine):9.1f} °C")
    water = [sum(sum(t.water_m3) for t in traces(code, episode)) for code in columns.values()]
    unfit = [100 * STEPS_PER_HOUR * sum(sum(t.unfit) for t in traces(code, episode)) / steps for code in columns.values()]
    out += ["", "What may not get worse than in the building by itself:", "",
            f"{'water, m³':>25s}" + "".join(f"{w:12.1f}" for w in water),
            f"{'time with unfit air, %':>25s}" + "".join(f"{u:12.1f}" for u in unfit)]
    over = [(t, i) for t in traces(source, episode) for i, h in enumerate(t.hottest) if h > WARMEST + SLACK]
    out += ["", f"Over {WARMEST:g} °C: {len(over)} steps of {steps}."]
    for t, i in over[:: max(len(over) // 5, 1)][:6]:
        levers = ", ".join(f"{name} {getattr(t, name)[i]:.1f}" for name in LEVERS)
        hour = i % (24 * STEPS_PER_HOUR) / STEPS_PER_HOUR
        out.append(f"- {t.hottest[i]:.2f} °C at {hour:.1f} h, {t.outdoor[i]:.0f} °C outside; "
                   f"load {t.load[max(i - 1, 0)]:.2f} and then {t.load[i]:.2f}; {levers}")
    return "\n".join(out)
