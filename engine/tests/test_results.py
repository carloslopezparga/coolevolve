"""What the README says is what the run gave: the figures, the charts and the winner."""
import ast
import importlib.util
import json
import re
from pathlib import Path

import pytest

from coolevolve.controller import size
from coolevolve.evaluate import score
from coolevolve.evolve import Archive

ENGINE = Path(__file__).resolve().parents[1]
RUN = ENGINE / "results" / "first-run"
NUMBERS = json.loads((RUN / "numbers.json").read_text(encoding="utf-8"))
WINNER = (RUN / "winner.py").read_text(encoding="utf-8")
PAGES = {lang: (ENGINE / page).read_text(encoding="utf-8") for lang, page in (("en", "README.md"), ("es", "README.es.md"))}


def share(value: float, lang: str, digits: int = 1, sign: str = "") -> str:
    """35.0% in English, 35,0 % in Spanish."""
    text = f"{value:{sign}.{digits}f}".replace("-", "−")
    return f"{text}%" if lang == "en" else f"{text.replace('.', ',')} %"


def megawatts(kwh: float, lang: str) -> str:
    text = f"{kwh / 1000:,.1f}"
    return f"{text if lang == 'en' else text.translate(str.maketrans(',.', '.,'))} MWh"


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
        assert [share(best, lang), share(exam[sat]["saving"], lang), str(tried)] in [row[1:] for row in table]


@pytest.mark.parametrize("lang", PAGES)
def test_the_seven_years_together(lang):
    exam = NUMBERS["exam"]

    def spent(who: str) -> float:
        """kWh of cooling, plus what the servers spend more."""
        return sum(b["cooling_kwh"] * (1 - r["saving"] / 100) for b, r in zip(exam["building"], exam[who]["results"]))

    together = 1 - spent("winner") / sum(b["cooling_kwh"] for b in exam["building"]), 1 - spent("winner") / spent("fixed")
    said = [share(100 * part, lang, 0) for part in together]
    line = next(line for line in PAGES[lang].splitlines() if line.startswith(("With the seven years", "Con los siete años")))
    assert all(part in line for part in said), said


@pytest.mark.parametrize("lang", PAGES)
def test_what_each_rule_is_worth(lang):
    worth = [share(part["saving"], lang) for part in NUMBERS["parts"].values()]
    table = [row[1] for row in rows(PAGES[lang])]
    start = table.index(worth[0])
    assert table[start:start + len(worth) + 1] == [*worth, share(NUMBERS["learn"]["climb"]["claude"][-1][1], lang)]
    assert all(part["safe"] for part in NUMBERS["parts"].values())


@pytest.mark.parametrize("lang", PAGES)
def test_the_table_of_the_servers(lang):
    cool, warm = (NUMBERS["trap"]["published"][at] for at in ("at 23", "at 27"))
    spent = [(r["cooling_kwh"], r["servers_kwh"], r["cooling_kwh"] + r["servers_kwh"]) for r in (cool, warm)]
    table = [row[1:] for row in rows(PAGES[lang])]
    assert [megawatts(kwh, lang) for kwh in spent[0]] in table
    assert [share(100 * (b / a - 1), lang, 0, "+") for a, b in zip(*spent)] in table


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
def test_the_air_that_the_servers_take_in(lang):
    inlet = json.loads((RUN / "inlet.json").read_text(encoding="utf-8"))
    out = {who: [year["hours_outside"] for year in inlet[who]] for who in ("winner", "building")}
    assert all(mine < before for mine, before in zip(out["winner"], out["building"]))
    for hours in out.values():
        for n in (min(hours), max(hours)):
            assert (f"{n:,}" if lang == "en" else f"{n:,}".replace(",", ".")) in PAGES[lang]
    # of temperature it is always inside what the class admits, from 5 to 40 °C: what is outside is the humidity
    assert all(5 < low and high < 40 for who in out for low, high in (year["temp"] for year in inlet[who]))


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


def test_the_winner_gets_its_mark_again():
    again = score(WINNER, "learn")
    assert again.safe and again.saving == pytest.approx(NUMBERS["learn"]["climb"]["claude"][-1][1], abs=0.1)


def test_the_charts_are_up_to_date():
    spec = importlib.util.spec_from_file_location("charts", ENGINE / "scripts" / "charts.py")
    charts = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(charts)
    for file, svg in charts.charts(NUMBERS):
        assert (charts.OUT / file).read_text(encoding="utf-8") == svg, f"run python scripts/charts.py: {file} is old"
