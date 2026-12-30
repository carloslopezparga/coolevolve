"""The first run, program by program: what Claude wrote, each one in a file that can be opened, and the page that goes over
them, in the two languages.

    python scripts/diary.py     # writes results/first-run/README*.md and results/first-run/claude/*.py from the archive

Standard library only.
"""
from __future__ import annotations

import json
from collections.abc import Iterator
from pathlib import Path

RUN = Path(__file__).resolve().parents[1] / "results" / "first-run"
WINNER = 27
# The archive has the notes in English: what each program changes, as its author put it.
ES = {
    1: "El aire sigue a la temperatura de fuera, entre 13 °C y lo que los ventiladores aguantan con cada carga",
    2: "Lo mismo sin los dos grados de margen, y desde 12 °C",
    3: "Con aire húmedo fuera, el economizador está cerrado: no hay nada que seguir, así que caliente",
    4: "Un poco más frío a plena carga, para no pasarse del límite cuando la carga salta",
    5: "Sigue al bulbo húmedo: con aire seco, los enfriadores evaporativos bajan de la temperatura de fuera",
    6: "Aire más caliente con poca carga",
    7: "El agua a 7 °C en vez de a 10",
    8: "Medio grado menos en las salas con poca carga, para que un salto tenga adónde ir",
    9: "Menos margen, y aire más frío cuando una sala se acerca al límite",
    10: "Dos grados por encima del aire de fuera, y húmedo desde un punto de rocío de 12 °C",
    11: "Nunca más frío de 14,5 °C en invierno",
    12: "Listo para un salto a plena carga en cualquier momento: nunca más caliente de 18,2 °C",
    13: "Agua más fría cuando fuera hace calor",
    14: "Sigue al aire de fuera sin margen",
    15: "Y con dos grados y medio de margen",
    16: "Aire de fuera hasta que el economizador se cierra de verdad, y el agua más fría desde 16 °C fuera",
    17: "Agua a 5 °C desde 18 °C fuera",
    18: "Agua fría también en invierno",
    19: "Una pendiente más suave con la temperatura de fuera",
    20: "Aprende el día: si ayer se repite, sabe cuándo subirá la carga y tiene el aire listo; si no, espera plena carga",
    21: "Lo mismo, con el aire más caliente que los ventiladores aguantan con cada carga",
    22: "A medio camino: no el más caliente, para que los ventiladores no vayan al máximo",
    23: "Un poco más de margen sobre el aire de fuera, y 12 °C en invierno",
    24: "Por encima de 17 °C fuera, aire caliente: los enfriadores no llegan solos",
    25: "Agua fría desde 14 °C fuera",
    26: "Dos grados por encima del aire de fuera",
    27: "Húmedo desde un punto de rocío de 12,5 °C",
    28: "Más margen cuanto más suave es el tiempo",
    29: "Agua fría solo desde 20 °C fuera",
}
ENGLISH = """[← The engine](../../README.md) &nbsp;·&nbsp; [En español](README.es.md)

# The first run, program by program

Claude wrote these {n}, one after another, with the marks of the ones before. Click a number to read the program. The saving is the one of the twelve weeks where they learn, and **out** means that a room was over 27 °C for too long: it does not count, however much it saves.

They all start from [the numbers of the building](claude/00.py), written as a program. It saves {seed}.

## 1 to 11: a lot of saving, and all of them out

When the load of the servers jumps, the rooms heat up at once and the air takes up to an hour to get cold. The 4th, the 8th and the 9th go after that, and it is not enough.

{a}

## 12 to 19: ready for the worst, all the time

The twelfth sends air that could hold a jump at any moment. It keeps the limit, and gives up some saving for it.

{b}

## 20 to 29: it finds out when the load will jump

If yesterday went like the day before, the twentieth knows what is coming, and only gets ready when it is due. The rest is tuning. The {winner}th won.

{c}

## What else is here

- [`winner.py`](winner.py): the {winner}th, and [`short.py`](short.py): what is left of it without its memory.
- [`claude/archive.jsonl`](claude/archive.jsonl): the {n}, with all their marks. And the 329 of each run by chance: [first](chance-1/archive.jsonl), [second](chance-2/archive.jsonl) and [third](chance-3/archive.jsonl).
- [`ppo`](ppo) and [`sac`](sac): the two neural networks, and how they learnt.
- [`numbers.json`](numbers.json): every figure of [the engine's page](../../README.md#the-first-run).
"""  # noqa: E501
SPANISH = """[← El motor](../../README.es.md) &nbsp;·&nbsp; [In English](README.md)

# La primera tanda, programa a programa

Claude escribió estos {n}, uno detrás de otro, con las notas de los anteriores. Pulsa un número para leer el programa. El ahorro es el de las doce semanas donde aprenden, y **fuera** quiere decir que una sala pasó demasiado tiempo por encima de 27 °C: no vale, por mucho que ahorre.

Todos salen de [los números del edificio](claude/00.py), escritos como un programa. Ahorra un {seed}.

## Del 1 al 11: mucho ahorro, y todos fuera

Cuando la carga de los servidores salta, las salas se calientan al momento y el aire tarda hasta una hora en enfriarse. El 4, el 8 y el 9 van a por eso, y no basta.

{a}

## Del 12 al 19: listos para lo peor, todo el tiempo

El duodécimo manda un aire que aguantaría un salto en cualquier momento. Respeta el límite, y a cambio renuncia a algo de ahorro.

{b}

## Del 20 al 29: averigua cuándo va a saltar la carga

Si ayer fue como anteayer, el vigésimo sabe lo que viene, y solo se prepara cuando toca. Lo demás es afinar. Ganó el {winner}.

{c}

## Qué más hay aquí

- [`winner.py`](winner.py): el {winner}, y [`short.py`](short.py): lo que queda de él sin su memoria.
- [`claude/archive.jsonl`](claude/archive.jsonl): los {n}, con todas sus notas. Y los 329 de cada tanda al azar: [primera](chance-1/archive.jsonl), [segunda](chance-2/archive.jsonl) y [tercera](chance-3/archive.jsonl).
- [`ppo`](ppo) y [`sac`](sac): las dos redes neuronales, y cómo aprendieron.
- [`numbers.json`](numbers.json): todas las cifras de [la página del motor](../../README.es.md#la-primera-tanda).
"""  # noqa: E501


def files() -> Iterator[tuple[Path, str]]:
    """Every file that this script writes, with what it has inside."""
    rows = [json.loads(line) for line in (RUN / "claude" / "archive.jsonl").read_text(encoding="utf-8").splitlines()]
    for row in rows:
        yield RUN / "claude" / f"{row['id']:02d}.py", row["code"]
    for lang, page in (("en", ENGLISH), ("es", SPANISH)):
        def saves(row: dict, lang: str = lang) -> str:
            share = f"{row['score']['saving']:.1f}"
            return f"{share}%" if lang == "en" else f"{share}&nbsp;%".replace(".", ",")

        def table(first: int, last: int, lang: str = lang, saves=saves) -> str:
            head = "| | What it changes | Saves |" if lang == "en" else "| | Qué cambia | Ahorra |"
            out = [head, "| --- | --- | --- |"]
            for row in rows[first:last + 1]:
                note = row["note"] if lang == "en" else ES[row["id"]]
                mark = saves(row) + ("" if row["score"]["safe"] else ", out" if lang == "en" else ", fuera")
                star = "**" if row["id"] == WINNER else ""
                out.append(f"| [{row['id']}](claude/{row['id']:02d}.py) | {star}{note}{star} | {star}{mark}{star} |")
            return "\n".join(out)

        yield RUN / ("README.md" if lang == "en" else "README.es.md"), page.format(
            n=len(rows) - 1, seed=saves(rows[0]), winner=WINNER, a=table(1, 11), b=table(12, 19), c=table(20, 29))


if __name__ == "__main__":
    for file, text in files():
        file.write_text(text, encoding="utf-8")
