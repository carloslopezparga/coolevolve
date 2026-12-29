"""Who proposes and what is kept. Without EnergyPlus: the marks are made up."""
import ast
from types import SimpleNamespace

import pytest

from coolevolve import evolve as loop
from coolevolve.controller import MAX_SIZE, READS, NotAllowed, load, size
from coolevolve.evaluate import Result, Score
from coolevolve.evolve import Archive, evolve
from coolevolve.propose import SEED, TASK, Chance, Claude, Program, brief, code_in


def mark(saving=10.0, over=0.0, nodes=30, cooling=1000.0):
    return Score((Result(cooling, 5000.0, 27.0, 20.0, over, 1.0, saving),), nodes)


def test_chance_always_writes_something_that_runs():
    chance, parents = Chance(3), [Program(SEED, mark())]
    for _ in range(300):
        code = chance(parents)
        load(code)
        assert size(code) <= MAX_SIZE and code != parents[0].code
        parents = [Program(code, mark()), *parents[:2]]
    assert Chance(3)([Program(SEED, mark())]) == Chance(3)([Program(SEED, mark())])     # the same seed, the same program


def test_the_brief_says_what_matters():
    text = brief([Program(SEED, mark(21.5))], [Program("bad", Score(error="Import is not allowed"))], "a closer look")
    assert TASK in text and "saves 21.50 %" in text and "within the limits" in text
    assert "Import is not allowed" in text and "a closer look" in text and SEED.strip() in text
    assert "NOT SAFE" in brief([Program(SEED, mark(30, over=0.02))])


def test_code_in_an_answer():
    assert code_in(f"I change this.\n```python\n{SEED}```\nDone.") == SEED
    assert code_in(f"```\nx\n```\n```python\n{SEED}```") == SEED
    with pytest.raises(NotAllowed, match="no ```python block"):
        code_in("I would rather not.")


class Fake:
    """Anthropic's client, with the answers already written."""

    def __init__(self, *answers):
        self.answers, self.asked, self.messages = list(answers), [], self

    def create(self, **request):
        self.asked.append([dict(m) for m in request["messages"]])
        return SimpleNamespace(content=[SimpleNamespace(type="text", text=self.answers.pop(0))],
                               usage=SimpleNamespace(input_tokens=100, output_tokens=10))


def test_a_model_gets_a_second_chance_with_the_reason():
    client = Fake("```python\nimport os\n```", f"```python\n{SEED}```")
    claude = Claude("a-model", client)
    assert claude([Program("x", mark())], (), lambda: "THE REPORT") == SEED
    assert "THE REPORT" in client.asked[0][0]["content"]
    assert "Import is not allowed" in client.asked[1][-1]["content"] and claude.tokens == {"input": 200, "output": 20}


def test_no_key_no_model(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(SystemExit, match="ANTHROPIC_API_KEY"):
        Claude()


class FakeBench:
    """It likes warm rooms, and nothing else."""

    def __init__(self, *_, **__):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *_):
        pass

    def scores(self, sources, suite):
        for i, source in enumerate(sources):
            asked = load(source)(dict.fromkeys(READS, 20.0), {})
            room = min(asked["room"], 27.0)
            yield i, mark(saving=5 * (room - 23), nodes=size(source), cooling=1000 - room)


def test_it_gets_better_and_it_can_stop_and_go_on(tmp_path, monkeypatch):
    monkeypatch.setattr(loop, "Bench", FakeBench)
    first = evolve(Archive(tmp_path), Chance(1), 40, say=lambda _: None)
    assert len(Archive(tmp_path)) == 40 and first.score.saving > 0
    archive = Archive(tmp_path)
    best = evolve(archive, Chance(1), 150, say=lambda _: None)
    assert len(archive) == 150 and best.score.saving >= first.score.saving
    assert [row["id"] for row in Archive(tmp_path).rows] == list(range(150))
    assert archive.rows[0]["by"] == "seed" and archive.rows[-1]["by"] == "chance"
    assert all(set(row["parents"]) <= set(range(row["id"])) for row in archive.rows)


def test_what_the_archive_calls_best(tmp_path):
    archive = Archive(tmp_path)
    archive.add("short", mark(20.0, nodes=30, cooling=900), "me")
    archive.add("long", mark(20.05, nodes=200, cooling=899), "me")
    archive.add("the same as short", mark(20.0, nodes=40, cooling=900), "me")
    archive.add("hot", mark(35.0, over=0.05, cooling=700), "me")
    archive.add("broken", Score(error="no"), "me", note="why")
    assert [p.code for p in archive.best(5)] == ["short", "long"]
    assert "hot" in [p.code for p in archive.best(5, safe=False)]
    assert [p.code for p in archive.failures()] == ["hot", "broken"]
    assert "short" in archive and archive.rows[-1]["note"] == "why"


def test_programs_stay_readable():
    code = Chance(9)([Program(SEED, mark())])
    assert ast.unparse(ast.parse(code)) + "\n" == code
