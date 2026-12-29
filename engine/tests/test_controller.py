"""What a controller can and cannot say. The text may have been written by a language model."""
import pytest

from coolevolve.controller import MAX_SIZE, NotAllowed, load, size

OBS = {"month": 7, "hour": 13.5, "outdoor_temp": 31.0, "outdoor_dewpoint": 18.0, "it_load": 1.0, "east_temp": 26.0,
       "west_temp": 26.5, "cooling_w": 20000.0, "room": 26.0, "water": 7.0}


def body(*lines: str) -> str:
    return "def controller(obs, memory):\n" + "".join(f"    {line}\n" for line in lines)


def test_it_computes():
    source = '''
"""Warmer when there is little to cool."""
LIMIT = 27.0


def margin(load: float) -> float:
    return 0.5 * max(load - 0.8, 0.0)


def controller(obs: dict, memory: dict) -> dict:
    """It remembers the last temperatures."""
    seen = memory.setdefault("seen", [])
    seen.append(max(obs["east_temp"], obs["west_temp"]))
    trend: float = seen[-1] - seen[0]
    room = LIMIT - margin(obs["it_load"]) - (0.2 if trend > 0.5 else 0.0)
    for limit, water in ((20.0, 10.0), (28.0, 8.0)):
        if obs["outdoor_temp"] < limit:
            break
    return {"room": room, "water": water}
'''
    controller, memory = load(source), {}
    assert controller(dict(OBS), memory) == {"room": pytest.approx(26.9), "water": 8.0}
    assert controller({**OBS, "east_temp": 27.1}, memory)["room"] == pytest.approx(26.7)
    assert memory["seen"] == [26.5, 27.1]


@pytest.mark.parametrize("source, why", [
    ("def controller(obs, memory:", "not valid Python"),
    ("x = 1", "needs a function called controller"),
    ("def controller(obs):\n    return {}", "needs a function called controller"),
    ("import os\n" + body("return {}"), "Import is not allowed"),
    (body("import os", "return {}"), "Import is not allowed"),
    (body("while True:", "    pass"), "While is not allowed"),
    (body("return (lambda: 1)()"), "Lambda is not allowed"),
    (body("try:", "    return {}", "except Exception:", "    pass"), "Try is not allowed"),
    (body("return ().__class__"), "__class__ is not allowed"),
    (body("return math.__loader__"), "__loader__ is not allowed"),
    (body("return obs.values()"), "values is not allowed"),
    (body("return open('x')"), "open"),
    (body("return __import__('os')"), "underscore|not known"),
    (body("return controller(obs, memory)"), r"controller\(\) is not known"),
    (body("x = 'a' * 1000000000", "return {}"), "text can only be"),
    (body("x = [0] * 1000000000", "return {}"), "arithmetic is for numbers"),
    (body("return 10 ** 10 ** 10"), "fixed exponent"),
    (body("return 10 ** 1000"), "fixed exponent"),
    (body("for i in range(100000000):", "    pass"), "range"),
    (body("n = 10", "for i in range(n):", "    pass"), "range"),
    (body("for x in memory.get('a', []):", "    pass"), "loops go over"),
    (body("a = [1.0]", "for x in a:", "    a.append(x)", "return {}"), "cannot grow"),
    (body("return {'room': obs['price'], 'water': 7}"), "obs only has"),
    (body("return min(1, 2, key=abs)"), "keyword is not allowed"),
    (body("return f'{obs}'"), "JoinedStr is not allowed"),
    (body("def inner():", "    return 1", "return inner()"), "inside another"),
    ("def controller(obs, memory, x=1):\n    return {}", "plain function"),
    ("@abs\n" + body("return {}"), "plain function"),
    ("print(1)\n" + body("return {}"), "outside the functions"),
    ("def a():\n    return b()\n\ndef b():\n    return a()\n\n" + body("return a()"), r"b\(\) is not known"),
    (body(*[f"x{i} = {i} + {i}" for i in range(MAX_SIZE)], "return {}"), "too long to be read"),
])
def test_it_does_nothing_else(source, why):
    with pytest.raises(NotAllowed, match=why):
        load(source)


def test_size_counts_code_and_not_words():
    short = body("return {'room': 27.0, 'water': 10.0}")
    assert size(short) == size('"""Why."""\n' + short.replace(":\n", ':\n    """More words."""  # and more\n', 1))
    assert size(short) < size(body("room = 27.0 if obs['it_load'] < 0.9 else 26.5", "return {'room': room, 'water': 10.0}"))
