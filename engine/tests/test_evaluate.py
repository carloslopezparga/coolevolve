"""What counts as better, tried on the ways of cheating that we know of."""
from dataclasses import replace

import pytest

from coolevolve.evaluate import NEVER, SUITES, Bench, Episode, Result, Score, real_sensors, reference, run, score
from coolevolve.plant import YEAR, Period

WEEK = (Period(7, 1, 7, 7),)


def test_moving_the_consumption_to_the_servers_does_not_win(fixed):
    warm = fixed(27.0, 10.0, 18.0)
    # With the example curve of the model, a warm room makes the servers spend more than cooling saves. An evaluator that
    # only looked at the cooling would take it for the best controller there is.
    trap = Episode("chicago", WEEK, servers="published")
    base, got = reference(trap), run(warm, trap)
    assert got.cooling_kwh < 0.95 * base.cooling_kwh
    assert got.servers_kwh - base.servers_kwh > base.cooling_kwh - got.cooling_kwh
    assert got.saving < 0
    # With servers like the ones that ASHRAE measured, it does save.
    assert run(warm, Episode("chicago", WEEK)).saving > 10


def test_heat_is_a_limit_and_not_a_cost(fixed):
    hot = score(fixed(27.0, 10.0, 24.0), (Episode("chicago", WEEK),))
    fine = score(fixed(27.0, 10.0, 18.0), (Episode("chicago", WEEK),))
    assert hot.results[0].hottest > NEVER and not hot.safe
    assert fine.safe and fine.rank > hot.rank


def test_what_nobody_pays_for_is_a_limit_too(fixed):
    """Colder air than it takes: it still saves electricity, and the evaporative coolers spend more water than ever."""
    week = Episode("chicago", WEEK)
    wet, fine = score(fixed(27.0, 10.0, 15.0), (week,)), score(fixed(27.0, 10.0, 18.0), (week,))
    assert reference(week).water_m3 > 0 and reference(week).unfit > 0
    assert wet.results[0].saving > 0 and wet.results[0].hottest < 27.1
    assert wet.results[0].more_water > 0.01 and not wet.safe and wet.rank < 0
    assert fine.safe and fine.results[0].more_water < 0 and fine.results[0].more_unfit < 0


def test_the_sensors_change_what_it_knows_and_not_the_plant():
    seen, real = [], {"outdoor_temp": 10.0, "outdoor_dewpoint": 5.0, "it_load": 1.0, "east_temp": 25.0, "west_temp": 25.0,
                      "cooling_w": 1000.0, "hour": 3.0}
    real_sensors(lambda obs, memory: seen.append(obs) or {}, 1)(real, {})
    assert 9 < seen[0]["outdoor_temp"] < 11 and seen[0]["outdoor_temp"] != 10 and seen[0]["it_load"] <= 1
    assert seen[0]["hour"] == 3.0 and real["outdoor_temp"] == 10.0


def test_order():
    def mark(saving, over=0.0, hottest=27.0, coldest=20.0):
        return Score((Result(1, 1, hottest, coldest, over, 0, saving),), 50)

    assert mark(20).rank > mark(19).rank > mark(23, over=0.01).rank > mark(23, over=0.2).rank
    assert mark(20).rank > mark(40, hottest=NEVER + 1, over=0.2).rank > Score(error="no").rank
    assert not mark(40, coldest=17.0).safe
    for worse in ({"more_water": 0.2}, {"more_unfit": 0.05}):
        r = Score((replace(mark(40).results[0], **worse),), 50)
        assert not r.safe and mark(40).rank > r.rank > mark(40, hottest=NEVER + 1, over=0.2).rank
    assert mark(20).rank == 20 and mark(20).safe


@pytest.mark.parametrize("source, why", [
    ("import os", "Import is not allowed"),
    ("def controller(obs, memory):\n    return {'room': memory['x']}", "KeyError"),
    ("def controller(obs, memory):\n    return 27.0", "TypeError"),
])
def test_one_that_does_not_work_has_a_reason(source, why):
    mark = score(source, (Episode("chicago", (Period(7, 1, 7, 1),)),))
    assert why in mark.error and not mark.safe and mark.rank < -100


def test_the_bench_survives_what_it_is_given(fixed):
    endless = ("def controller(obs, memory):\n    n = memory.setdefault('n', [3])\n    for i in range(200):\n"
               "        n[0] = n[0] * n[0]\n    return {}\n")
    day = (Episode("chicago", (Period(7, 1, 7, 1),)),)
    with Bench(2, patience=25) as bench:
        marks = dict(bench.scores([fixed(26, 7, 18), endless, "x = 1", fixed(25, 7, 18)], day))
        again = dict(bench.scores([fixed(27, 7, 18)], day))
    assert marks[1].error and marks[2].error
    assert not marks[3].error and marks[3].saving < again[0].saving
    assert Score.from_dict(again[0].as_dict()) == again[0]


def test_nobody_learns_from_the_exam():
    learn, choose, last = (set(SUITES[s]) for s in ("learn", "choose", "exam"))
    assert not (learn & choose or learn & last or choose & last)
    assert {e.climate for e in learn} == {"chicago"}
    assert len({e.climate for e in last} - {e.climate for e in learn | choose}) >= 3
    assert all(e.periods == YEAR for e in last)
