"""The agent that learns by trial has to live in the same data centre as the programs."""
import numpy as np
import pytest

from coolevolve.evaluate import NEVER, Episode
from coolevolve.plant import LEVERS, Period, simulate
from coolevolve.rl import SCALE, Hall, asked, mark

DAY = Episode("chicago", (Period(7, 1, 7, 1), Period(10, 1, 10, 1)))


def test_the_same_answers_give_the_same_electricity():
    hall, rng, answers, total = Hall(DAY), np.random.default_rng(0), [], 0.0
    obs, _ = hall.reset()
    assert hall.observation_space.contains(obs) and len(hall.alone) == 288
    done = False
    while not done:
        action = rng.uniform(-1, 1, 3).astype(np.float32)
        answers.append(asked(action))
        obs, reward, done, _, _ = hall.step(action)
        total += reward
    assert len(answers) == 288 and np.isfinite(total) and hall.observation_space.contains(obs)
    each = iter(answers)
    traces = simulate(lambda obs, memory: next(each), "chicago", DAY.periods)
    assert [t.cooling_kwh for t in traces] == [t.cooling_kwh for t in hall.traces]


def test_what_it_is_paid_for():
    hall = Hall(DAY)
    paid = []
    for room, air in ((-1, -1), (1, 0), (1, 1)):            # cold for nothing; warm and safe; as hot as it gets
        hall.reset()
        done, total = False, 0.0
        while not done:
            _, reward, done, _, _ = hall.step(np.array([room, 1, air], dtype=np.float32))
            total += reward
        paid.append(total)
    cold, safe, hot = paid
    assert safe > cold and safe > hot
    assert max(max(t.hottest) for t in hall.traces) > NEVER


def test_it_can_leave_in_the_middle():
    hall = Hall(DAY)
    hall.reset()
    hall.step(np.zeros(3, dtype=np.float32))
    first = hall.thread
    hall.reset()
    assert not first.is_alive() and hall.thread.is_alive()
    hall.close()
    assert hall.thread is None


def test_answers_stay_in_range():
    assert asked(np.array([-9, 0, 9])) == pytest.approx({"room": 20.0, "water": 7.5, "air": 24.0})
    assert set(LEVERS) <= set(SCALE)
    assert mark(lambda obs, memory: {}, (DAY,)).results[0].hottest < 28
