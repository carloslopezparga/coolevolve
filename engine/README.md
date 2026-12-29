[← CoolEvolve](../README.md) &nbsp;·&nbsp; [En español](README.es.md)

# The engine

Controllers are text. EnergyPlus runs a data centre with each one, an evaluator marks it, and the best ones are where the next one starts from.

```bash
cd engine
pip install -e .

# the best that three fixed
# numbers can do
python -m coolevolve fixed

# a hundred by chance: no key
python -m coolevolve \
  evolve mine --budget 100

# where the electricity goes
python -m coolevolve look \
  results/first-run/winner.py
```

Python 3.12 or later, on Linux, Windows or a Mac with Apple silicon. EnergyPlus comes with the install. A whole year of the data centre takes about ten seconds.

## A controller

A Python function that runs every ten minutes of the simulation. This one follows the outdoor air while it is cool and dry, and it is [half of the winner](#the-first-run):

```python
def controller(obs, memory):
    out = obs["outdoor_temp"]
    dp = obs["outdoor_dewpoint"]
    air = max(out + 1.5, 12.0)
    if dp > 12.5 or air > 18.2:
        air = 18.2
    water = 5.0
    if out < 18:
        water = 10.0
    return {
        "room": 27.0,
        "water": water,
        "air": air,
    }
```

- **It moves three things,** in °C: what the thermostats of the rooms ask for (20 to 27), the water that leaves the chiller (5 to 10) and the air that goes to the servers (12 to 24). None of them moves more than one degree at a time.
- **It reads what a real building knows:** the weather outside, the load of the servers, the temperature of the two rooms, the power of the cooling, the hour and its own levers. `memory` keeps what it wants to remember.
- **It can only do arithmetic.** The text may have been written by a language model, so [`controller.py`](coolevolve/controller.py) checks it before it runs. No imports, no `while`, no recursion: it always ends. And 300 nodes of syntax at most, some thirty lines, because one that nobody reads is not a result of this project.

The data centre is the two-zone one of [Sinergym](https://github.com/ugr-sail/sinergym)'s benchmark, with its weather files. Its two levers are there, and one more: the temperature of the supply air, which the benchmark leaves fixed and is the first thing that a real plant moves. [A test](tests/test_plant.py) checks that the building spends here what Sinergym says.

## What counts as better

An agent optimises whatever it is measured by, so [`evaluate.py`](coolevolve/evaluate.py) is where the care goes.

**The whole site pays.** This is why. In the model that the benchmark brings, the power of the processors follows the example curve of EnergyPlus's manual, and doubles between 15 and 30 °C. A year in Chicago with it:

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="../docs/readme/trap-tall-dark.svg">
  <source media="(max-width: 600px)" srcset="../docs/readme/trap-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="../docs/readme/trap-wide-dark.svg">
  <img src="../docs/readme/trap-wide-light.svg" width="100%" alt="Two bars with the electricity of a year in Chicago. With the rooms at 23 °C, as built, 128.7 MWh for cooling and 906.6 for the servers: 1,035.3. With the rooms at 27 °C, 108.5 and 1,062.9: 1,171.4, 13% more.">
</picture>

Warming the rooms saves 16% of the cooling, and whoever looks only at that picks the controller that raises the bill. ASHRAE puts that growth of the servers at [3 to 7%](https://www.ashrae.org/File%20Library/Technical%20Resources/Publication%20Errata%20and%20Updates/Errata_DataProcessing3rdEd.pdf) and not at 100%, so here they are set to 5%. And what a controller makes them spend is charged to it, with any curve.

**Heat is a limit and not a cost.** Neither room above 27 °C, except for one step in a thousand, and never above 28. No saving makes up for it.

**What nobody pays for is a limit too.** Evaporative coolers swap electricity for water, and the air that they send can be too humid for the servers. No controller may spend more water than the building does by itself, nor give the servers air that they do not admit for longer.

**There are three groups of episodes.** Twelve weeks of Chicago to learn from. Others to choose the winner with: the same weeks with a load that comes in bursts, and a year in New York. And an exam that is only looked at when all is decided: seven whole years in five climates.

## Who writes them

- **Chance** changes a program at random: a number, a rule, a piece of another. No network and no key. It is the rival that a language model has to beat to earn its cost.
- **Claude,** through Anthropic's API, with the task, the best programs and [a report](coolevolve/report.py) of where the electricity goes: `pip install -e .[llm]`, `ANTHROPIC_API_KEY` in the environment, and `evolve mine --with claude`. With `--most 600000` it stops before it writes more than those tokens, which are nearly all of what it costs. [A workflow](../.github/workflows/api-run.yml) does three runs on GitHub's machines.
- **Anyone else.** `ask` prints what the next author needs to know and `tell` marks what comes back, from a person or from an agent that is not an API.

Every program that is tried stays in an archive, with who wrote it and its marks. A run can stop and go on from there.

## The first run

Claude wrote [29 programs](results/first-run/README.md), which can be opened one by one. Chance wrote 987, in three separate runs. The four best of each one went through the second group, and only then did the winner sit the exam, next to the best that chance found and to the best fixed numbers.

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="../docs/readme/first-run-tall-dark.svg">
  <source media="(max-width: 600px)" srcset="../docs/readme/first-run-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="../docs/readme/first-run-wide-dark.svg">
  <img src="../docs/readme/first-run-wide-light.svg" width="100%" alt="Two charts. On the left, the best saving by programs tried in twelve weeks of Chicago: Claude reaches 35.0% with its 27th; chance, 29.8% in the best of its three runs of 329; three fixed numbers, 22.2%. On the right, the seven years of the exam: the winner saves between 21.5% in Tucson and 46.2% in Port Angeles, and in all of them more than the other two.">
</picture>

| | Learning | Exam |
| --- | --- | --- |
| Claude, 29 programs | 35.0% | **32.8%** |
| Chance, 987 programs | 29.8% | 21.5% |
| Three fixed numbers, 72 tries | 22.2% | 20.5% |

The percentage is how much of the building's own cooling electricity the whole site stops paying, on average over the years. In the exam, no room went above 27.02 °C with any of the three.

With the seven years put together, the winner saves 30% next to the building as it comes. Next to the three fixed numbers, which anybody could set by hand, 12%. And it spends 17 to 65% less water than the building.

The limits of water and humidity came after this run. All its programs have been marked again with them. Of the random ones, 26 no longer pass, and none was among the best. The winner is the same.

[The winner](results/first-run/winner.py) is a program of 18 lines. Each of its rules can be taken out, so it is known what each one is worth:

| Without… | Learning | Exam |
| --- | --- | --- |
| …following the air outside while it is cool | 24.5% | 16.8% |
| …letting the rooms warm up to 27 °C | 28.0% | 24.2% |
| …remembering yesterday's load | 30.7% | 32.0% |
| …shutting out the humid air | 30.9% | 31.7% |
| …changing the temperature of the water | 34.1% | 32.2% |
| Nothing: the whole program | 35.0% | **32.8%** |

Remembering yesterday takes half of the lines, and is worth four points where it learnt. In the exam it is worth less than one: it wins six in Chicago and loses two in Granada. Without it, half of the program is left: [`short.py`](results/first-run/short.py), the one at the top of this page. It saves 32.0% in the exam. As it was cut after looking at the exam, another one has to confirm it.

There was little left in its numbers. Trying 192 combinations of them by brute force takes it to 32.4%, still under the whole program.

What the run taught:

- **Chance learns its weeks by heart.** Of its twelve finalists, ten got too hot in the second group: eight as soon as the load came in bursts, and the other two in New York.
- **The limit is the hard part.** Claude's first eleven programs saved up to 36% and all of them broke it, for one to three steps in every thousand. The twelfth is always ready for the load to jump. The twentieth learns when it does.

## Against the networks

What researchers usually try for this is a neural network that learns by trial. [`rl.py`](coolevolve/rl.py) gives two of them, PPO and SAC, the same plant, levers, readings and weeks. One of their episodes costs what trying a program costs: a simulation.

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="../docs/readme/networks-tall-dark.svg">
  <source media="(max-width: 600px)" srcset="../docs/readme/networks-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="../docs/readme/networks-wide-dark.svg">
  <img src="../docs/readme/networks-wide-light.svg" width="100%" alt="Two charts. On the left, the best saving by tries in twelve weeks of Chicago: Claude reaches 35.0% with 29 programs; SAC, 33.7% with 100 episodes; PPO, 27.6% with 330. On the right, the seven years of the exam: the winner saves more than both in all of them, and never breaks the limit. SAC breaks it in three, the two of Tucson and the one of Helsinki with the load in bursts, and PPO in five.">
</picture>

| | Learning | Exam |
| --- | --- | --- |
| Claude, 29 programs | 35.0% | **32.8%** |
| SAC, 100 episodes | 33.7% | 24.7%, over the limit in 3 years of 7 |
| PPO, 330 episodes | 27.6% | 24.4%, over the limit in 5 years of 7 |

- **SAC learns fast.** By its episode 40 it had passed the best of the 987 random programs. It might get further with more.
- **They never stay still.** In the exam they move their levers from 108 to 270 °C a day. The program, from 5 to 18.
- **They cannot be read.** SAC is 69,635 numbers, and PPO 5,123.
- **The fine for heat decides a lot.** With 10 or 20 kWh for each step over the limit, PPO got to save 34% in the weeks that it knew, and broke the limit in 37 of 39 marks. With 100, the one of the table, it keeps it there.

It is one setting of each and an evening of one computer: not the best that a network can do.

## With sensors that are not perfect

The same twelve weeks, with thermometers that are off by 0.2 °C and meters by 2%, five times:

| | Perfect | Not perfect |
| --- | --- | --- |
| Claude | 35.0% | 30.2 to 30.8% |
| SAC | 33.7% | 33.3 to 34.0% |
| PPO | 27.6% | over the limit, 4 times of 5 |
| Chance, its best there | 29.8% | over the limit, 5 times of 5 |
| Three fixed numbers | 22.2% | 22.2% |

Here SAC does better: it loses nothing, and the program loses four points. It can be said why. With a meter that is not perfect no day is like the one before, so the program stops recognising them and expects the worst, as it was written to do. It never breaks the limit, and in the exam it still saves 32.3%.

## What it does not show

- **It is one building, and a simulated one.** Its rooms hardly store any heat, so they warm up sooner than real ones.
- **The lever of the air is not in Sinergym's benchmark,** so these figures cannot be set next to those of the papers that use it.
- **The servers do not always get good air.** With the winner it is too humid or too dry for their class (ASHRAE's A3) during 58 to 2,179 hours of each year. The building leaves it worse in all seven, from 269 to 3,915, and has no machine to put it right. The evaluator only asks that it does not get worse.
- **None of its ideas is new.** Following the air outside, warm rooms and water that changes with the weather are what the trade already does, and an engineer could write `short.py` by hand. What the run shows is that the loop gets there by itself, and puts a figure on each rule.
- **It is one run.** There is no telling yet how much of it is luck.
- **Claude wrote from Claude Code** (Opus 5.6, with `ask` and `tell`), and it had seen what the fixed numbers do before it started. The way through the API is only tested with made-up answers.

What comes next: the same run again through the API, several times.

## In each file

- [`plant.py`](coolevolve/plant.py): the data centre in EnergyPlus, its levers and its load.
- [`controller.py`](coolevolve/controller.py): what a program can do, and how it is checked.
- [`evaluate.py`](coolevolve/evaluate.py): the marks and the three groups.
- [`propose.py`](coolevolve/propose.py) and [`evolve.py`](coolevolve/evolve.py): who writes the next one, and the loop with its archive.
- [`rl.py`](coolevolve/rl.py): the networks. `pip install -e .[rl]` to train one. The two of this page are [with the run](results/first-run), and work without PyTorch.
- [`first_run.py`](scripts/first_run.py): from the [archives](results/first-run) of the run to the figures of this page. [`diary.py`](scripts/diary.py) goes over it program by program. [`charts.py`](scripts/charts.py) draws them, and [a test](tests/test_results.py) checks that they are the ones written here.
