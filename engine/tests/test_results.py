"""What the README says is what the run gave: the figures, the charts and the winner."""
import ast
import importlib.util
import json
import re
from dataclasses import replace
from pathlib import Path

import pytest

from coolevolve import rl
from coolevolve.controller import size
from coolevolve.evaluate import SUITES, Score, score
from coolevolve.evolve import Archive

ENGINE = Path(__file__).resolve().parents[1]
RUN = ENGINE / "results" / "first-run"
NUMBERS = json.loads((RUN / "numbers.json").read_text(encoding="utf-8"))
WINNER = (RUN / "winner.py").read_text(encoding="utf-8")
PAGES = {lang: (ENGINE / page).read_text(encoding="utf-8") for lang, page in (("en", "README.md"), ("es", "README.es.md"))}
STORIES = {lang: (ENGINE.parent / "docs" / page).read_text(encoding="utf-8")
           for lang, page in (("en", "CASE_STUDY.md"), ("es", "CASE_STUDY.es.md"))}


def share(value: float, lang: str, digits: int = 1) -> str:
    """35.0% in English, 35,0 % in Spanish."""
    return f"{value:.{digits}f}%" if lang == "en" else f"{value:.{digits}f} %".replace(".", ",")


def count(n: int, lang: str) -> str:
    return f"{n:,}" if lang == "en" else f"{n:,}".replace(",", ".")


def megawatts(kwh: float, lang: str) -> str:
    text = f"{kwh / 1000:,.1f}"
    return text if lang == "en" else text.translate(str.maketrans(",.", ".,"))


def line_of(page: str, *starts: str) -> str:
    return next(line for line in page.splitlines() if line.startswith(starts))


def rows(page: str) -> list[list[str]]:
    """The cells of every row of every table."""
    return [[cell.strip(" *") for cell in line.strip("|").split("|")] for line in page.splitlines() if line.startswith("| ")]


@pytest.mark.parametrize("lang", PAGES)
def test_the_table_of_the_run(lang):
    learn, exam, table = NUMBERS["learn"], NUMBERS["exam"], rows(PAGES[lang])
    lucky = [name for name in learn["tried"] if name.startswith("chance")]
    # the first program of every archive is the one that they all start from
    for best, sat, tried in (
        (learn["climb"]["claude"][-1][1], "winner", learn["tried"]["claude"] - 1),
        (max(learn["climb"][name][-1][1] for name in lucky), "chance", sum(learn["tried"][name] - 1 for name in lucky)),
        (learn["fixed"]["saving"], "fixed", learn["fixed"]["tried"]),
    ):
        row = next(row for row in table if str(tried) in row[0].split())
        assert row[1:] == [share(best, lang), share(exam[sat]["saving"], lang)]


@pytest.mark.parametrize("lang", PAGES)
def test_the_seven_years_together(lang):
    exam = NUMBERS["exam"]

    def spent(who: str) -> float:
        """kWh of cooling, plus what the servers spend more."""
        return sum(b["cooling_kwh"] * (1 - r["saving"] / 100) for b, r in zip(exam["building"], exam[who]["results"]))

    together = 1 - spent("winner") / sum(b["cooling_kwh"] for b in exam["building"]), 1 - spent("winner") / spent("fixed")
    said = [share(100 * part, lang, 0) for part in together]
    line = line_of(PAGES[lang], "With the seven years", "Con los siete años")
    assert all(part in line for part in said), said


@pytest.mark.parametrize("lang", PAGES)
def test_what_each_rule_is_worth(lang):
    parts, whole = NUMBERS["parts"], NUMBERS["exam"]["winner"]
    worth = [[share(part["saving"], lang), share(part["exam"]["saving"], lang)] for part in parts.values()]
    table = [row[1:] for row in rows(PAGES[lang])]
    start = table.index(worth[0])
    everything = [share(NUMBERS["learn"]["climb"]["claude"][-1][1], lang), share(whole["saving"], lang)]
    assert table[start:start + len(worth) + 1] == [*worth, everything]
    assert all(part["safe"] and part["exam"]["safe"] for part in parts.values())
    # what remembering yesterday is worth in each year
    memory = parts["remembers yesterday's load"]
    won = [r["saving"] - less for r, less in zip(whole["results"], memory["exam"]["each"])]
    assert round(won[0]) == 6 and round(won[3]) == -2 and 0 < whole["saving"] - memory["exam"]["saving"] < 1


@pytest.mark.parametrize("lang", PAGES)
def test_what_the_servers_pay(lang):
    cool, warm = (NUMBERS["trap"]["published"][at] for at in ("at 23", "at 27"))
    spent = [(r["cooling_kwh"], r["servers_kwh"], r["cooling_kwh"] + r["servers_kwh"]) for r in (cool, warm)]
    cooling, _, site = (share(100 * abs(b / a - 1), lang, 0) for a, b in zip(*spent))
    for page in (PAGES[lang], STORIES[lang]):
        picture = next(line for line in page.splitlines() if "trap-wide" in line and "alt=" in line)
        assert all(megawatts(kwh, lang) in picture for year in spent for kwh in year) and site in picture
        assert f"{cooling} " in page.replace(picture, "")


def test_the_story():
    """The sentences that carry a figure."""
    exam, archive = NUMBERS["exam"], Archive(RUN / "claude")
    assert max(r["hottest"] for who in ("winner", "chance", "fixed") for r in exam[who]["results"]) == 27.02
    assert len(WINNER.splitlines()) == 18 and size(WINNER) == exam["winner"]["size"]
    lucky = [c for c in NUMBERS["choose"] if c["by"].startswith("chance")]
    assert (len(lucky), sum(not c["safe"] for c in lucky)) == (12, 10)
    bursts, new_york = zip(*([r["over"] <= 0.001 and r["hottest"] <= 28 for r in c["results"]] for c in lucky))
    assert bursts.count(False) == 8 and sum(b and not n for b, n in zip(bursts, new_york)) == 2
    first = [row["score"] for row in archive.rows[1:12]]
    assert not any(s["safe"] for s in first) and int(max(s["saving"] for s in first)) == 36
    assert all(0.001 < s["results"][0]["over"] < 0.003 for s in first) and archive.rows[12]["score"]["safe"]


@pytest.mark.parametrize("lang", PAGES)
def test_what_nobody_was_watching(lang):
    winner, building = NUMBERS["exam"]["winner"]["results"], NUMBERS["exam"]["building"]
    assert all(r["more_unfit"] < 0 and r["more_water"] < 0 for r in winner)
    for years in (winner, building):
        hours = [round(8760 * r["unfit"]) for r in years]
        for n in (min(hours), max(hours)):
            assert count(n, lang) in PAGES[lang] and count(n, lang) in STORIES[lang]
    less = [-100 * r["more_water"] for r in winner]
    low, high = f"{min(less):.0f}", share(max(less), lang, 0)
    said = f"{low} to {high}" if lang == "en" else f"entre un {low} y un {high}"
    assert said in PAGES[lang] and said in STORIES[lang]
    # the random programs that kept the limit of temperature and fall with the other two
    lucky = [Score.from_dict(row["score"]) for n in (1, 2, 3) for row in Archive(RUN / f"chance-{n}").rows[1:]]
    fall = [s for s in lucky if s.results and not s.safe
            and all(replace(r, more_unfit=0.0, more_water=0.0).safe for r in s.results)]
    line = line_of(PAGES[lang], "The limits of water", "Los límites de agua")
    assert f" {len(fall)} " in line and max(s.saving for s in fall) < 13


def bare(code: str) -> str:
    """The program without its comments nor its docstring, however it is laid out."""
    tree = ast.parse(code)
    for f in ast.walk(tree):
        if isinstance(f, ast.FunctionDef) and ast.get_docstring(f) is not None:
            f.body = f.body[1:]
    return ast.dump(tree)


@pytest.mark.parametrize("lang", PAGES)
def test_the_website_shows_the_real_programs(lang):
    page = (ENGINE.parent / "web" / "content" / f"{lang}.ts").read_text(encoding="utf-8")
    listing = page[page.index("lines: ["):page.index("legendAdd")]
    lines = [(m["q"] and json.loads(f'"{m["q"]}"') or m["s"] or "", int(m["a"]), int(m["b"] or 9)) for m in re.finditer(
        r"""text: (?:"(?P<q>[^"]*)"|'(?P<s>[^']*)'), from: (?P<a>\d)(?:, until: (?P<b>\d))?""", listing)]
    archive = Archive(RUN / "claude")
    for stage, number in enumerate((0, 17, 27)):
        shown = "\n".join(text for text, first, last in lines if first <= stage < last)
        assert bare(shown) == bare(archive.rows[number]["code"]), number


def test_the_short_one_is_the_winner_without_its_memory():
    short, memory = NUMBERS["short"], NUMBERS["parts"]["remembers yesterday's load"]
    assert [short["learn"]["saving"], short["exam"]["saving"]] == [memory["saving"], memory["exam"]["saving"]]
    code = (RUN / "short.py").read_text(encoding="utf-8")
    assert size(code) < size(WINNER) / 2
    for lang, page in PAGES.items():
        assert bare(re.search(r"```python\n(.*?)```", page, re.DOTALL)[1]) == bare(code)
        assert "[`short.py`](results/first-run/short.py)" in page and share(short["exam"]["saving"], lang) in page


@pytest.mark.parametrize("lang", PAGES)
def test_what_was_left_in_its_numbers(lang):
    tuned, whole = NUMBERS["tuned"], NUMBERS["exam"]["winner"]["saving"]
    assert tuned["exam"]["safe"] and NUMBERS["short"]["exam"]["saving"] < tuned["exam"]["saving"] < whole
    line = line_of(PAGES[lang], "There was little left", "En sus números")
    assert f" {tuned['tried']} " in line and share(tuned["exam"]["saving"], lang) in line


@pytest.mark.parametrize("lang", PAGES)
def test_the_networks_in_the_same_exam(lang):
    agents, winner, table = NUMBERS["agents"], NUMBERS["exam"]["winner"]["results"], rows(PAGES[lang])
    story = STORIES[lang]
    for name, over in (("sac", 3), ("ppo", 5)):
        agent, sat = agents[name], agents[name]["exam"]
        assert agent["learn"]["safe"] and sum(r["over"] > 0.001 or r["hottest"] > 28 for r in sat["results"]) == over
        assert all(mine["saving"] > r["saving"] for mine, r in zip(winner, sat["results"]))
        row = next(row for row in table if row[0].startswith(f"{name.upper()}, {agent['episodes']} "))
        assert row[1] == share(agent["learn"]["saving"], lang) and row[1] in story and f" {agent['episodes']}" in story
        assert row[2].startswith(share(sat["saving"], lang)) and f" {over} " in row[2]
        assert count(agent["weights"], lang) in PAGES[lang]
    moves = [r["wear"] for agent in agents.values() for r in agent["exam"]["results"]], [r["wear"] for r in winner]
    said = [str(round(edge(wear))) for wear in moves for edge in (min, max)]
    assert re.findall(r"\d+", line_of(PAGES[lang], "- **They never", "- **No se están")) == said
    assert re.findall(r"\d+", line_of(story, "In the exam both", "En el examen las dos")) == said


@pytest.mark.parametrize("lang", PAGES)
def test_what_the_networks_learnt(lang):
    chance = max(steps[-1][1] for name, steps in NUMBERS["learn"]["climb"].items() if name.startswith("chance"))
    passed = next(n for n, saving, safe in NUMBERS["agents"]["sac"]["climb"] if safe and saving > chance)
    assert f" {passed} " in line_of(PAGES[lang], "- **SAC learns fast", "- **SAC aprende deprisa")
    fined = [h for fine in (10, 20) for h in json.loads((RUN / "ppo" / f"fine-{fine}.json").read_text(encoding="utf-8"))]
    line = line_of(PAGES[lang], "- **The fine", "- **La multa")
    broken = sum(not h["safe"] for h in fined)
    assert share(max(h["saving"] for h in fined), lang, 0) in line and re.search(rf" {broken} (of|de) {len(fined)} ", line)


@pytest.mark.parametrize("lang", PAGES)
def test_with_sensors_that_are_not_perfect(lang):
    table, real = rows(PAGES[lang]), NUMBERS["sensors"]
    start = table.index(["", "Perfect", "Not perfect"] if lang == "en" else ["", "Perfectos", "No perfectos"]) + 2
    for row, who in zip(table[start:], ("winner", "sac", "ppo", "chance, the best at learning", "fixed")):
        saved, broken = real[who]["saving"], real[who]["safe"].count(False)
        ends = sorted({f"{edge(saved):.1f}" for edge in (min, max)})
        assert re.findall(r"\d+", row[2])[0] == str(broken) if broken else (
            re.findall(r"\d+[.,]\d", row[2]) == [e if lang == "en" else e.replace(".", ",") for e in ends]), who
    assert real["winner"]["exam"]["safe"] and share(real["winner"]["exam"]["saving"], lang) in PAGES[lang]


@pytest.mark.parametrize("name, wide", [("sac", 1), ("ppo", 1.5)])
def test_the_networks_get_their_marks_again(name, wide):
    """A network notices the last decimal of a sensor, so on another computer it does not get exactly the same."""
    again = rl.mark(rl.frozen(RUN / name / "network.npz"), SUITES["learn"])
    assert again.saving == pytest.approx(NUMBERS["agents"][name]["learn"]["saving"], abs=wide)


@pytest.mark.parametrize("page", ["CASE_STUDY.md", "CASE_STUDY.es.md", "PROJECT.md", "PROJECT.en.md"])
def test_the_documents_show_the_winner(page):
    text = (ENGINE.parent / "docs" / page).read_text(encoding="utf-8")
    blocks = re.findall(r"```python\n(.*?)```", text, re.DOTALL)
    assert any("def controller" in block and bare(block) == bare(WINNER) for block in blocks)


def test_the_winner_gets_its_mark_again():
    again = score(WINNER, "learn")
    assert again.safe and again.saving == pytest.approx(NUMBERS["learn"]["climb"]["claude"][-1][1], abs=0.1)


def script(name: str):
    spec = importlib.util.spec_from_file_location(name, ENGINE / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_diary_is_up_to_date():
    diary = script("diary")
    written = dict(diary.files())
    for file, text in written.items():
        assert file.read_text(encoding="utf-8") == text, f"run python scripts/diary.py: {file.name} is old"
    assert set((RUN / "claude").glob("*.py")) == {file for file in written if file.suffix == ".py"}
    assert written[RUN / "claude" / f"{diary.WINNER:02d}.py"] == WINNER


def test_the_charts_are_up_to_date():
    charts = script("charts")
    for file, svg in charts.charts(NUMBERS):
        assert (charts.OUT / file).read_text(encoding="utf-8") == svg, f"run python scripts/charts.py: {file} is old"
