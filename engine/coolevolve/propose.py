"""Who writes the next controller. All of them do the same: they get a few programs with their marks and return another.

- `Chance` changes a program at random: a number, a rule, a piece of another. No network and no key: it is the rival that a
  language model has to beat to earn its cost.
- `Claude` asks a model, through the API, with the same information.
- Anybody else, a person or an agent that is not an API, uses `brief` and `python -m coolevolve tell`.
"""
from __future__ import annotations

import ast
import copy
import os
import random
import re
from collections.abc import Callable, Sequence
from dataclasses import dataclass

from .controller import MAX_SIZE, READS, NotAllowed, load
from .evaluate import NEVER, WARMEST, Score
from .plant import AS_BUILT, LEVERS, STEP

SEED = '''def controller(obs, memory):
    room = 23.0
    water = 7.0
    air = 18.0
    return {"room": room, "water": water, "air": air}
'''


Report = Callable[[], str]          # asked for only by who is going to read it: it costs a simulation


@dataclass(frozen=True)
class Program:
    code: str
    score: Score
    id: int = 0


# --------------------------------------------------------------------------------------------------------------- by chance
RANGES = {                          # where a threshold for each reading makes sense
    "outdoor_temp": (-10, 32), "outdoor_dewpoint": (-15, 22), "it_load": (0.4, 1.0), "hour": (0, 24), "month": (1, 12),
    "east_temp": (22, 27), "west_temp": (22, 27), "cooling_w": (2000, 35000), "room": (20, 27), "water": (5, 10),
    "air": (12, 24),
}


class Chance:
    name = "chance"

    def __init__(self, seed: int = 0):
        self.rng = random.Random(seed)

    def __call__(self, parents: Sequence[Program], failures: Sequence[Program] = (), report: Report = str) -> str:
        for _ in range(50):
            tree = ast.parse(parents[0].code)
            for _ in range(self.rng.choice((1, 1, 2, 3))):
                self._change(tree, parents)
            code = ast.unparse(ast.fix_missing_locations(tree)) + "\n"
            try:
                load(code)
            except NotAllowed:
                continue
            if code != parents[0].code:
                return code
        return parents[0].code

    def _change(self, tree: ast.Module, parents: Sequence[Program]) -> None:
        body = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "controller").body
        rules = [n for n in body if isinstance(n, (ast.If, ast.AugAssign))]
        what = self.rng.choices(("number", "rule", "slope", "remove", "borrow", "reading"),     # the longer it gets, the
                                (6, 3, 2, len(rules) ** 2 / 6, len(parents) > 1, bool(rules)))[0]       # more it is cut
        if what == "number":
            self._number(tree)
        elif what == "rule":
            self._insert(body, self._rule())
        elif what == "slope":
            self._insert(body, self._slope())
        elif what == "remove":
            body.remove(self.rng.choice(rules))
        elif what == "reading":
            reads = [n for n in ast.walk(self.rng.choice(rules)) if isinstance(n, ast.Subscript)
                     and isinstance(n.slice, ast.Constant) and n.slice.value in RANGES]
            if reads:
                self.rng.choice(reads).slice = ast.Constant(self.rng.choice(list(RANGES)))
        else:
            other = ast.parse(self.rng.choice(parents[1:]).code)
            theirs = [n for f in other.body if isinstance(f, ast.FunctionDef) for n in f.body
                      if isinstance(n, (ast.If, ast.AugAssign))]
            if theirs:
                self._insert(body, copy.deepcopy(self.rng.choice(theirs)))

    def _number(self, tree: ast.Module) -> None:
        numbers = [n for n in ast.walk(tree) if isinstance(n, ast.Constant) and type(n.value) in (int, float)]
        n = self.rng.choice(numbers)
        n.value = round(n.value + self.rng.gauss(0, max(0.12 * abs(n.value), 0.05)), 2)

    def _insert(self, body: list[ast.stmt], new: ast.stmt) -> None:
        first = next((i for i, n in enumerate(body) if not isinstance(n, ast.Assign)), len(body) - 1)
        last = next(i for i, n in enumerate(body) if isinstance(n, ast.Return))
        body.insert(self.rng.randint(min(first, last), last), new)

    def _threshold(self) -> tuple[str, float]:
        reading = self.rng.choices(list(RANGES), (5, 2, 4, 1, 1, 2, 2, 1, 1, 1, 1))[0]
        low, high = RANGES[reading]
        return reading, round(self.rng.uniform(low, high), 2)

    def _rule(self) -> ast.stmt:
        reading, limit = self._threshold()
        lever = self.rng.choice(list(LEVERS))
        low, high = LEVERS[lever]
        change = (f"{lever} = {round(self.rng.uniform(low, high), 1)}" if self.rng.random() < 0.5
                  else f"{lever} += {round(self.rng.gauss(0, 1.5), 2)}")
        return ast.parse(f'if obs["{reading}"] {self.rng.choice("<>")} {limit}:\n    {change}').body[0]

    def _slope(self) -> ast.stmt:
        reading, middle = self._threshold()
        low, high = RANGES[reading]
        slope = float(f"{self.rng.gauss(0, 3) / (high - low):.2g}")
        return ast.parse(f'{self.rng.choice(list(LEVERS))} += {slope} * (obs["{reading}"] - {middle})').body[0]


# ------------------------------------------------------------------------------------------------------------ with a model
_ROOM, _WATER, _AIR = (f"{low:g} to {high:g}" for low, high in (LEVERS["room"], LEVERS["water"], LEVERS["air"]))
_ALONE = "room at {room:g}, water at {water:g} and air at {air:g} or colder when it is needed".format(**AS_BUILT)
TASK = f"""You write controllers for the cooling of a data centre. A controller is a short Python function that runs every
ten minutes, and an engineer has to be able to read it and trust it.

    def controller(obs, memory):
        return {{"room": 26.0, "water": 8.0, "air": 18.0}}

What it moves, in °C (what it asks for is kept inside the range, and moves {STEP:g} °C at most in each step):
- room, {_ROOM}: what the thermostats of the two rooms ask for. Over it, the fans send more air.
- water, {_WATER}: the chilled water that leaves the chiller.
- air, {_AIR}: the air that the machines send to the servers. Warmer air needs less chiller and more of it.

What it reads, in obs: {", ".join(READS)}.
Temperatures in °C, it_load from 0 to 1, cooling_w in watts, hour from 0 to 24; room, water and air are the levers as they
are now. memory is a dict that lasts the whole episode and starts empty.

The machines: outdoor air when it is below 23 °C and dry enough (dew point below 13.5 °C), evaporative coolers, and after
them a water chiller with its pumps and its tower. The fans can only move so much air: if it is too warm for the load, the
room heats up.

What counts: the electricity that the site stops paying, as a share of what the building spends on cooling by itself, with
{_ALONE}. What the servers spend more is charged to you.
The limit: neither room above {WARMEST:g} °C, except for one step in a thousand, and never above {NEVER:g} °C.
And two things may not get worse than in the building by itself: the water that the evaporative coolers and the tower spend,
and the time that the servers take in air that they do not admit, with more than 85 % of humidity or very dry.
It is judged on twelve weeks of a year, and later on climates and loads that you will not see: no rules for a date.

The code: plain Python. No imports (math is there), no while, no recursion, no classes, {MAX_SIZE} nodes of syntax at most.
Shorter is better when it does the same."""


def brief(parents: Sequence[Program], failures: Sequence[Program] = (), report: str = "") -> str:
    """What a model, or a person, needs to know to write the next one."""
    out = [TASK, "", "The one to improve, and others that do something different:"]
    for p in parents:
        out += ["", f"# {_mark(p.score)}", "```python", p.code.strip(), "```"]
    if report:
        out += ["", "A closer look at the one to improve:", "", "```", report, "```"]
    if failures:
        out += ["", "These failed lately:"]
        out += [line for p in failures for line in ("", f"# {_mark(p.score)}", "```python", p.code.strip(), "```")]
    out += ["", "Write one new controller that does better than all of them. Say first, in two or three sentences, what you "
            "change and why it should work in this plant. Then give the whole function in a single ```python block."]
    return "\n".join(out)


def _mark(score: Score) -> str:
    if score.error:
        return f"does not work: {score.error}"
    r = score.results[0]
    return (f"saves {score.saving:.2f} %, {'within the limits' if score.safe else 'NOT SAFE'}: {r.hottest:.2f} °C at most, "
            f"{100 * r.over:.2f} % of the time above the limit; cooling {r.cooling_kwh:,.0f} kWh, servers "
            f"{r.servers_kwh:,.0f} kWh; next to the building, {100 * r.more_water:+.0f} % of water and "
            f"{100 * r.more_unfit:+.0f} points of the time with air that the servers do not admit; {score.size} nodes")


def code_in(answer: str) -> str:
    blocks = re.findall(r"```(?:python|py)?[ \t]*\n(.*?)```", answer, re.DOTALL)
    if not blocks:
        raise NotAllowed("the answer has no ```python block")
    return max(blocks, key=lambda b: ("def controller" in b, len(b))).strip() + "\n"


ANSWER = 20_000                     # tokens: what it thinks counts too. From 21,333 on the answer would have to be streamed


class Spent(RuntimeError):
    """The author cannot write any more: the next answer could go over what it was given."""


class Claude:
    """A model through Anthropic's API. It needs `pip install -e engine[llm]` and ANTHROPIC_API_KEY. With `most`, it stops
    before it writes more than so many tokens: they are nearly all of what it costs."""

    def __init__(self, model: str = "claude-sonnet-5-6", client=None, most: int | None = None):
        if client is None:
            if not os.environ.get("ANTHROPIC_API_KEY"):
                raise SystemExit("ANTHROPIC_API_KEY is not set. Without it: --with chance, or ask and tell.")
            from anthropic import Anthropic
            client = Anthropic()
        self.name, self.client, self.most = model, client, most
        self.tokens = {"input": 0, "output": 0}

    def __call__(self, parents: Sequence[Program], failures: Sequence[Program] = (), report: Report = str) -> str:
        task, last = brief(parents, failures, report()), ""
        for _ in range(3):                      # one that is not allowed goes back to its author, with the reason
            if self.most is not None and self.tokens["output"] + ANSWER > self.most:
                raise Spent(f"it has written {self.tokens['output']:,} tokens, and the next answer could go over "
                            f"{self.most:,}")
            reply = self.client.messages.create(model=self.name, max_tokens=ANSWER,
                                                messages=[{"role": "user", "content": task + last}])
            self.tokens["input"] += reply.usage.input_tokens
            self.tokens["output"] += reply.usage.output_tokens
            text = "".join(block.text for block in reply.content if block.type == "text")
            try:
                if reply.stop_reason != "end_turn":
                    raise NotAllowed(f"the answer did not get to its end ({reply.stop_reason})")
                code = code_in(text)
                load(code)
                return code
            except NotAllowed as e:
                last = (f"\n\nYour last answer cannot run: {e}. It was:\n\n{text or '(empty)'}\n\n"
                        "Send the whole function again.")
        return SEED
