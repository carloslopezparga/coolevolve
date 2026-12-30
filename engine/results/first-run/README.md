[← The engine](../../README.md) &nbsp;·&nbsp; [En español](README.es.md)

# The first run, program by program

Claude wrote these 29, one after another, with the marks of the ones before. Click a number to read the program. The saving is the one of the twelve weeks where they learn, and **out** means that a room was over 27 °C for too long: it does not count, however much it saves.

They all start from [the numbers of the building](claude/00.py), written as a program. It saves 8.3%.

## 1 to 11: a lot of saving, and all of them out

When the load of the servers jumps, the rooms heat up at once and the air takes up to an hour to get cold. The 4th, the 8th and the 9th go after that, and it is not enough.

| | What it changes | Saves |
| --- | --- | --- |
| [1](claude/01.py) | The air follows the outdoor temperature between 13 °C and what the fans can hold at each load | 29.6%, out |
| [2](claude/02.py) | The same without the two degrees of margin, and from 12 °C | 22.3%, out |
| [3](claude/03.py) | With humid air outside the economiser is shut: nothing to follow, so warm | 33.3%, out |
| [4](claude/04.py) | A little colder at full load, to keep within the limit when the load jumps | 33.7%, out |
| [5](claude/05.py) | Follows the wet bulb: evaporative coolers go below the outdoor temperature when the air is dry | 29.1%, out |
| [6](claude/06.py) | Warmer air at low load | 36.1%, out |
| [7](claude/07.py) | Water at 7 °C instead of 10 | 33.7%, out |
| [8](claude/08.py) | Half a degree less in the rooms at low load, so that a jump has somewhere to go | 35.5%, out |
| [9](claude/09.py) | Less room to spare, and colder air when a room gets near the limit | 26.8%, out |
| [10](claude/10.py) | Two degrees over the outdoor air, and humid from a dew point of 12 °C | 34.5%, out |
| [11](claude/11.py) | Not colder than 14.5 °C in winter | 34.0%, out |

## 12 to 19: ready for the worst, all the time

The twelfth sends air that could hold a jump at any moment. It keeps the limit, and gives up some saving for it.

| | What it changes | Saves |
| --- | --- | --- |
| [12](claude/12.py) | Ready for a jump to full load at any time: never warmer than 18.2 °C | 29.9% |
| [13](claude/13.py) | Colder water when it is warm outside | 30.6% |
| [14](claude/14.py) | Follows the outdoor air with no margin | 26.0% |
| [15](claude/15.py) | And with two and a half degrees of margin | 29.4% |
| [16](claude/16.py) | Outdoor air until the economiser really shuts, and the coldest water from 16 °C outside | 30.3% |
| [17](claude/17.py) | Water at 5 °C from 18 °C outside | 30.7% |
| [18](claude/18.py) | Cold water in winter too | 30.2% |
| [19](claude/19.py) | A gentler slope with the outdoor temperature | 29.9% |

## 20 to 29: it finds out when the load will jump

If yesterday went like the day before, the twentieth knows what is coming, and only gets ready when it is due. The rest is tuning. The 27th won.

| | What it changes | Saves |
| --- | --- | --- |
| [20](claude/20.py) | It learns the day: if yesterday repeats, it knows when the load will rise and has the air ready before; if not, it expects full load | 33.1% |
| [21](claude/21.py) | The same, with the warmest air that the fans can hold at each load | 34.4% |
| [22](claude/22.py) | Halfway: not the warmest, so that the fans do not go to their most | 33.7% |
| [23](claude/23.py) | A little more margin over the outdoor air, and 12 °C in winter | 34.8% |
| [24](claude/24.py) | Past 17 °C outside, warm air: the coolers cannot get there alone | 34.4% |
| [25](claude/25.py) | Cold water from 14 °C outside | 34.1% |
| [26](claude/26.py) | Two degrees over the outdoor air | 34.5% |
| [27](claude/27.py) | **Humid from a dew point of 12.5 °C** | **35.0%** |
| [28](claude/28.py) | More margin the milder it is | 34.7% |
| [29](claude/29.py) | Cold water only from 20 °C outside | 34.5% |

## What else is here

- [`winner.py`](winner.py): the 27th, and [`short.py`](short.py): what is left of it without its memory.
- [`claude/archive.jsonl`](claude/archive.jsonl): the 29, with all their marks. And the 329 of each run by chance: [first](chance-1/archive.jsonl), [second](chance-2/archive.jsonl) and [third](chance-3/archive.jsonl).
- [`ppo`](ppo) and [`sac`](sac): the two neural networks, and how they learnt.
- [`numbers.json`](numbers.json): every figure of [the engine's page](../../README.md#the-first-run).
