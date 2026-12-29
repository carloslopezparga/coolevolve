"""Who proposes and what is kept. Without EnergyPlus: the marks are made up."""
import ast
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread
from types import SimpleNamespace

import pytest

from coolevolve import evolve as loop
from coolevolve.controller import MAX_SIZE, READS, NotAllowed, load, size
from coolevolve.evaluate import Result, Score
from coolevolve.evolve import Archive, evolve
from coolevolve.propose import ANSWER, SEED, TASK, Chance, Claude, Program, brief, code_in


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
        (message,) = request["messages"]
        self.asked.append(message["content"])
        text = self.answers.pop(0)
        blocks = [SimpleNamespace(type="thinking", thinking=""), SimpleNamespace(type="text", text=text)]
        return SimpleNamespace(content=blocks, usage=SimpleNamespace(input_tokens=100, output_tokens=10),
                               stop_reason="end_turn" if text else "max_tokens")


def test_a_model_gets_a_second_chance_with_the_reason():
    client = Fake("```python\nimport os\n```", "", f"```python\n{SEED}```")
    claude = Claude("a-model", client)
    assert claude([Program("x", mark())], (), lambda: "THE REPORT") == SEED
    assert "THE REPORT" in client.asked[0] and "cannot run" not in client.asked[0]
    assert "Import is not allowed" in client.asked[1] and "import os" in client.asked[1] and "THE REPORT" in client.asked[1]
    assert "did not get to its end (max_tokens)" in client.asked[2]
    assert claude.tokens == {"input": 300, "output": 30}


def test_with_the_real_library_and_an_answer_already_written(monkeypatch):
    """Everything but Anthropic: its library builds the request, sends it to this computer and reads the answer."""
    anthropic, asked = pytest.importorskip("anthropic"), []
    reply = json.dumps({
        "id": "msg_1", "type": "message", "role": "assistant", "model": "claude-sonnet-5-6", "stop_reason": "end_turn",
        "stop_sequence": None, "usage": {"input_tokens": 1500, "output_tokens": 900},
        "content": [{"type": "thinking", "thinking": "", "signature": "x"},
                    {"type": "text", "text": f"Colder water.\n\n```python\n{SEED}```"}]}).encode()

    class Desk(BaseHTTPRequestHandler):
        def do_POST(self):
            asked.append((self.path, json.loads(self.rfile.read(int(self.headers["Content-Length"])))))
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(reply)))
            self.end_headers()
            self.wfile.write(reply)

        def log_message(self, *_):
            pass

    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    with HTTPServer(("127.0.0.1", 0), Desk) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        claude = Claude(client=anthropic.Anthropic(api_key="none", base_url=f"http://127.0.0.1:{server.server_port}"))
        assert claude([Program(SEED, mark())]) == SEED and claude.tokens == {"input": 1500, "output": 900}
        server.shutdown()
    ((path, request),) = asked
    assert path == "/v1/messages" and set(request) == {"model", "max_tokens", "messages"}
    assert request["model"] == "claude-sonnet-5-6" and [m["role"] for m in request["messages"]] == ["user"]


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


def test_a_model_stops_before_it_spends_more_than_it_was_given(tmp_path, monkeypatch):
    monkeypatch.setattr(loop, "Bench", FakeBench)
    monkeypatch.setattr(loop, "look", lambda *_: "")
    answers = [f"```python\n{SEED.replace('23.0', str(room))}```" for room in (24.0, 25.0, 26.0, 26.5)]
    client, said = Fake(*answers), []
    # the pretend answers are of 10 tokens: with the first two written, a third could go over
    claude = Claude("a-model", client, most=ANSWER + 15)
    best = evolve(Archive(tmp_path), claude, 40, say=said.append)
    assert len(client.asked) == 2 and claude.tokens["output"] == 20
    assert [row["by"] for row in Archive(tmp_path).rows] == ["seed", "a-model", "a-model"] and "25.0" in best.code
    assert any("it has written 20 tokens" in line for line in said)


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
