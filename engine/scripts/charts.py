"""The charts of the first run for the README, in its two languages: SVG, one layout for a computer and one for a phone, in
GitHub's two themes.

    python scripts/charts.py        # draws docs/readme/{first-run,trap}-*.svg from results/first-run/numbers.json

Standard library only.
"""
from __future__ import annotations

import json
import math
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NUMBERS = ROOT / "engine" / "results" / "first-run" / "numbers.json"
OUT = ROOT / "docs" / "readme"

THEMES = {
    "dark": {"page": "#0d1117", "text": "#f0f6fc", "soft": "#9198a1", "grid": "#262c36", "axis": "#656c76",
             "a": "#22a5b5", "b": "#e8622a", "c": "#7d8df5", "grey": "#9198a1", "ink": "#0d1117"},
    "light": {"page": "#ffffff", "text": "#1f2328", "soft": "#59636e", "grid": "#e4e8ec", "axis": "#8c959f",
              "a": "#1598a8", "b": "#e8551a", "c": "#3d5bd9", "grey": "#7d8590", "ink": "#0d1117"},
}
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif"
ES = {
    "Claude's 12th beats 987 random ones": "El 12.º de Claude gana a 987 al azar",
    "Cooling saved in twelve weeks of Chicago": "Frío que ahorran en doce semanas de Chicago",
    "Claude": "Claude",
    "chance, three times": "el azar, tres veces",
    "PPO, a neural network": "PPO, una red neuronal",
    "programs tried": "programas probados",
    "programs, or episodes": "programas, o episodios",
    "best three fixed numbers": "los tres mejores números fijos",
    "And it holds in other climates": "Y aguanta en otros climas",
    "The same, in a whole year of each one": "Lo mismo, en un año entero de cada uno",
    "the winner": "el ganador",
    "the best by chance": "el mejor del azar",
    "Chicago": "Chicago", "Tucson": "Tucson", "Port Angeles": "Port Angeles", "Granada": "Granada", "Helsinki": "Helsinki",
    "Tucson, load in bursts": "Tucson, carga a ráfagas", "Helsinki, load in bursts": "Helsinki, carga a ráfagas",
    "20 MWh less for cooling, 156 more for the servers": "20 MWh menos para enfriar, 156 más para los servidores",
    "A year in Chicago, with the benchmark's own servers": "Un año en Chicago, con los servidores del modelo",
    "cooling": "frío", "servers": "servidores", "Rooms at 23 °C": "Salas a 23 °C", "Rooms at 27 °C": "Salas a 27 °C",
}


def spanish(text: str) -> str:
    """A text without a translation stops the drawing: nothing stays in English by accident."""
    return ES[text] if re.search("[A-Za-z]{2}", text) else re.sub(r"(?<=\d)\.(?=\d)", ",", text)


class Svg:
    def __init__(self, w: float, h: float, theme: dict, lang: str):
        self.w, self.h, self.t, self.p, self.lang = w, h, theme, [], lang

    def text(self, x, y, s, size=13, fill="soft", anchor="start", weight=400, halo=False):
        s = spanish(s) if self.lang == "es" else s.replace(" %", "%")
        back = f' paint-order="stroke" stroke="{self.t["page"]}" stroke-width="6" stroke-linejoin="round"' if halo else ""
        self.p.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{self.t[fill]}" text-anchor="{anchor}" '
                      f'font-weight="{weight}"{back}>{escape(s)}</text>')

    def raw_text(self, x, y, s, size=13, fill="soft", anchor="start", weight=400):
        """Figures that already come as each language writes them."""
        s = s if self.lang == "es" else s.replace(" %", "%")
        self.p.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{self.t[fill]}" text-anchor="{anchor}" '
                      f'font-weight="{weight}">{escape(s)}</text>')

    def box(self, x, y, w, h, fill):
        self.p.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="2" fill="{self.t[fill]}"/>')

    def line(self, x1, y1, x2, y2, stroke="grid", w=1.0, dash=""):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.p.append(f'<path d="M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}" stroke="{self.t[stroke]}" stroke-width="{w}"{d}/>')

    def curve(self, pts, stroke, w=2.0):
        way = "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        self.p.append(f'<path d="M{way}" stroke="{self.t[stroke]}" stroke-width="{w}" fill="none" stroke-linejoin="round" '
                      f'stroke-linecap="round"/>')

    def dot(self, x, y, fill, r=5.0, hollow=False):
        inside, edge = (self.t["page"], self.t[fill]) if hollow else (self.t[fill], self.t["page"])
        self.p.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r - (.5 if hollow else 0)}" fill="{inside}" stroke="{edge}" '
                      f'stroke-width="2"/>')

    def out(self) -> str:
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w:g} {self.h:g}" width="{self.w:g}" '
                f'height="{self.h:g}" font-family="{FONT}">\n' + "\n".join(self.p) + "\n</svg>\n")


def headline(climbs: dict) -> str:
    """What the first chart shows, worked out: it stops being drawn the day that it stops being true. The first program of
    every archive is the one that they all start from, so it is nobody's."""
    lucky = [steps for name, steps in climbs.items() if name.startswith("chance")]
    best = max(steps[-1][1] for steps in lucky)
    first = next(n for n, v in climbs["claude"] if v > best) - 1
    return f"Claude's {first}th beats {sum(steps[-1][0] - 1 for steps in lucky)} random ones"


def climb(s: Svg, d: dict, x: float, y: float, w: float, h: float) -> None:
    """Stairs: the best that each one had after so many programs. The axis below is logarithmic."""
    s.text(x, y, headline(d["climb"]), 15, "text", weight=600)
    s.text(x, y + 20, "Cooling saved in twelve weeks of Chicago", 12.5)
    names = [("claude", "Claude", "a"), ("chance", "chance, three times", "b")] + (
        [("ppo", "PPO, a neural network", "c")] if "ppo" in d["climb"] else [])
    for i, (_, name, colour) in enumerate(names):
        s.line(x, y + 42 + 20 * i, x + 18, y + 42 + 20 * i, colour, 3)
        s.text(x + 26, y + 46 + 20 * i, name, 13, "text")
    s.line(x, y + 42 + 20 * len(names), x + 18, y + 42 + 20 * len(names), "soft", 1.5, "6 4")
    s.text(x + 26, y + 46 + 20 * len(names), "best three fixed numbers", 13, "text")
    left, right, top, bottom = x + 38, x + w - 54, y + 78 + 20 * len(names), y + h - 38
    most = max(n for c in d["climb"].values() for n, _ in c)
    fx = lambda n: left + math.log(n) / math.log(most) * (right - left)                                         # noqa: E731
    fy = lambda v: bottom - max(v, 0) / 40 * (bottom - top)                                                     # noqa: E731
    for v in (0, 10, 20, 30, 40):
        s.line(left, fy(v), right, fy(v), "axis" if v == 0 else "grid")
        s.text(left - 8, fy(v) + 4, f"{v} %" if v else "0", 12, anchor="end")
    for n in (1, 3, 10, 30, 100, 300):
        if n <= most:
            s.text(fx(n), bottom + 18, str(n), 12, anchor="middle")
    s.text((left + right) / 2, bottom + 35, "programs, or episodes" if "ppo" in d["climb"] else "programs tried", 12,
           anchor="middle")
    fixed = d["fixed"]["saving"]
    s.line(left, fy(fixed), right, fy(fixed), "soft", 1.5, "6 4")
    ends = {}
    for who, _, colour in reversed(names):
        for name, steps in d["climb"].items():
            if name.split("-")[0] != who:
                continue
            pts, before = [], None
            for n, v in steps:
                if before is not None:
                    pts.append((fx(n), fy(before)))
                pts.append((fx(n), fy(v)))
                before = v
            s.curve(pts, colour, 2.5 if who == "claude" else 1.8)
            ends.setdefault(who, []).append((pts[-1], steps[-1][1]))
    for who, _, colour in names:
        (px, py), v = max(ends[who], key=lambda e: e[1])
        s.dot(px, py, colour)
        s.text(px + 9, py + 4, f"{v:.1f} %", 12.5, "text", weight=600, halo=True)


def climates(s: Svg, d: dict, x: float, y: float, w: float, h: float, phone: bool) -> None:
    s.text(x, y, "And it holds in other climates", 15, "text", weight=600)
    s.text(x, y + 20, "The same, in a whole year of each one", 12.5)
    kinds = [("winner", "the winner", "a", False), ("chance", "the best by chance", "b", False),
             ("fixed", "best three fixed numbers", "grey", True)]
    for i, (_, name, colour, hollow) in enumerate(kinds):
        s.dot(x + 9, y + 42 + 20 * i, colour, 5, hollow)
        s.text(x + 26, y + 46 + 20 * i, name, 13, "text")
    names = [e.replace(", a year", "") for e in d["episodes"]]
    names = [(n.split(",")[0].replace("-", " ").title() + n[len(n.split(",")[0]):]) for n in names]
    top, bottom = y + 126, y + h - 24
    step = (bottom - top) / len(names)
    left, right = (x + 8, x + w - 8) if phone else (x + 168, x + w - 52)
    fx = lambda v: left + v / 50 * (right - left)                                                               # noqa: E731
    for v in (0, 10, 20, 30, 40, 50):
        s.line(fx(v), top - 6, fx(v), bottom, "axis" if v == 0 else "grid")
        s.text(fx(v) + (8 if v == 50 and phone else 0), bottom + 18, f"{v} %" if v else "0", 12,
               anchor="end" if v == 50 and phone else "middle")
    for i, name in enumerate(names):
        cy = top + step * i + (step * 0.68 if phone else step / 2)
        won = d["winner"]["results"][i]["saving"]
        ty = cy - 13 if phone else cy + 4.5
        s.text(x + (15 if phone else 0), ty, name, 13, "text", halo=True)
        s.text(x + w - (15 if phone else 0), ty, f"{won:.1f} %", 13, "text", "end", 600, halo=True)
        for kind, _, colour, hollow in reversed(kinds):
            s.dot(fx(max(d[kind]["results"][i]["saving"], 0)), cy, colour, 5.5, hollow)


def first_run(theme: dict, numbers: dict, phone: bool, lang: str) -> str:
    if phone:
        s = Svg(340, 860, theme, lang)
        climb(s, numbers["learn"], 4, 18, 332, 360)
        climates(s, numbers["exam"], 4, 418, 332, 414, True)
    else:
        s = Svg(830, 400, theme, lang)
        climb(s, numbers["learn"], 4, 18, 400, 378)
        climates(s, numbers["exam"], 440, 18, 386, 354, False)
    return s.out()


def trap(theme: dict, numbers: dict, phone: bool, lang: str) -> str:
    """The electricity of a year with the rooms at 23 °C and at 27 °C, in MWh: two bars, each in two pieces."""
    kwh = numbers["trap"]["published"]
    cool, warm = ([kwh[at]["cooling_kwh"] / 1000, kwh[at]["servers_kwh"] / 1000] for at in ("at 23", "at 27"))
    w = 340 if phone else 830
    s = Svg(w, 250 if phone else 206, theme, lang)
    s.text(4, 18, f"{cool[0] - warm[0]:.0f} MWh less for cooling, {warm[1] - cool[1]:.0f} more for the servers",
           (13.5 if lang == "en" else 12) if phone else 15, "text", weight=600)
    s.text(4, 38, "A year in Chicago, with the benchmark's own servers", 12 if phone else 12.5)
    for x, name, colour in ((4, "cooling", "a"), (90 if lang == "en" else 74, "servers", "b")):
        s.line(x, 60, x + 18, 60, colour, 8)
        s.text(x + 26, 64.5, name, 13, "text")
    left, right = (4, w - 4) if phone else (118, w - 122)
    number = (lambda v: f"{v:,.1f}") if lang == "en" else lambda v: f"{v:,.1f}".translate(str.maketrans(",.", ".,"))
    for i, (name, bar) in enumerate((("Rooms at 23 °C", cool), ("Rooms at 27 °C", warm))):
        y = 112 + i * 76 if phone else 88 + i * 56
        total, more = f"{number(sum(bar))} MWh", f"+{100 * (sum(bar) / sum(cool) - 1):.0f} %"
        s.text(4, y - 8 if phone else y + 23, name, 13, "text")
        if phone:
            s.raw_text(right, y - 8, f"{total}, {more}" if i else total, 13, "text", "end", 600)
        else:
            s.raw_text(right + 12, y + (15 if i else 23), total, 13, "text", weight=600)
            if i:
                s.raw_text(right + 12, y + 33, more, 13, "text", weight=600)
        a, b = (v / sum(warm) * (right - left) for v in bar)
        s.box(left, y, a - 1, 36, "a")
        s.box(left + a + 1, y, b - 1, 36, "b")
        s.raw_text(left + (a - 1) / 2, y + 23, number(bar[0]), 10.5 if phone else 13, "ink", "middle", 600)
        s.raw_text(left + a + 12, y + 23, number(bar[1]), 13, "ink", weight=600)
    return s.out()


def charts(numbers: dict):
    """Every file there has to be in docs/readme, with what it has inside."""
    for theme, colours in THEMES.items():
        for size in ("wide", "tall"):
            for lang in ("en", "es"):
                for name, draw in (("first-run", first_run), ("trap", trap)):
                    yield f"{name}-{size}{'-es' if lang == 'es' else ''}-{theme}.svg", draw(
                        colours, numbers, size == "tall", lang)


if __name__ == "__main__":
    for file, svg in charts(json.loads(NUMBERS.read_text(encoding="utf-8"))):
        (OUT / file).write_text(svg, encoding="utf-8")
