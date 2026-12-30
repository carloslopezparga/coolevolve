[← README](../README.md) &nbsp;·&nbsp; [En español](CASE_STUDY.es.md)

# The controller that raised the bill

An agent that writes controllers gets better at whatever it is measured by. So before letting one loose on the cooling of a data centre, the question was what to measure. The first answer would have picked a controller that spends 16% less on cooling and makes the site pay 13% more.

This is the short version of [the engine's page](../engine/README.md). Everything here is simulated, in one building.

## 1. The bill that nobody was looking at

The plan was to score the electricity of the cooling. The easiest way to lower it is well known: let the rooms go from 23 to 27 °C.

In the benchmark's model it works. But the servers are in the model too, and the warmer the air, the more their processors spend: twice as much at 30 °C as at 15 °C.

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="readme/trap-tall-dark.svg">
  <source media="(max-width: 600px)" srcset="readme/trap-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="readme/trap-wide-dark.svg">
  <img src="readme/trap-wide-light.svg" width="100%" alt="Two bars with the electricity of a year in Chicago. With the rooms at 23 °C, 128.7 MWh for cooling and 906.6 for the servers: 1,035.3. With the rooms at 27 °C, 108.5 and 1,062.9: 1,171.4, 13% more.">
</picture>

Two things came out of that:

- **The whole site pays.** What a controller makes the servers spend is charged to it.
- **The servers had to be realistic.** That curve is the example in EnergyPlus's manual. ASHRAE puts it between 3 and 7% over the same range, so here it is 5%. With it, warm rooms do save.

## 2. The rehearsal that chance did not pass

The cheapest rival of a language model is chance: change a program at random, keep it if it is better. In twelve weeks of Chicago, 987 random programs got to a saving of 29.8%. It looked very good.

Then came a second group of episodes: the same weeks with a load that comes in bursts, instead of the same day over and over, and a year in New York. Of the twelve best, ten got too hot: eight with the bursts, the other two in New York. They had learnt their weeks by heart.

The best one that passed saves 21.5% in the exam. Three fixed numbers save 20.5%.

## 3. The limit is the hard part

Claude wrote the next ones: [29](../engine/results/first-run/README.md), each with a report of where the electricity goes.

- **The first eleven broke the limit.** They saved up to 36%, and left a room above 27 °C for one to three steps in every thousand. When the load jumps, the rooms notice at once and the air takes up to an hour to get cold.
- **The twelfth gave something up.** It sends air that is always ready for the worst, and never breaks the limit: 29.9%.
- **The twentieth found out when it matters.** It writes down the load. If yesterday went like the day before, it knows when the jump comes and has the air cold by then. If not, it expects the worst: 33.1%.

## 4. A winner that can be taken apart

[The winner](../engine/results/first-run/winner.py) saves 32.8% on average in seven whole years and five climates, and no room goes above 27.02 °C. This is all of it, with the comments shortened:

```python
DAY = 144

def controller(obs, memory):
    seen = memory.setdefault("load", [])
    seen.append(obs["it_load"])
    # expect the worst
    coming = 1.0
    if len(seen) > 2 * DAY and max(
            abs(a - b) for a, b in zip(
                seen[-DAY:],
                seen[-2 * DAY:-DAY])) < 0.02:
        # the day repeats: look at yesterday
        coming = max(seen[-DAY - 1:-DAY + 3])
    warmest = 27.0 - 8.8 * coming
    # cool and dry: outdoor air is enough
    air = max(obs["outdoor_temp"] + 1.5, 12.0)
    if obs["outdoor_dewpoint"] > 12.5:
        air = warmest
    water = 10.0 if \
        obs["outdoor_temp"] < 18.0 else 5.0
    return {"room": 27.0, "water": water,
            "air": min(air, warmest)}
```

As it is a program, every rule can be taken out to see [what it is worth](../engine/README.md#the-first-run). In the exam, following the air outside is worth sixteen points. Remembering yesterday takes half of the lines, was worth four points where it learnt, and is worth less than one in the exam: it wins six in Chicago and loses two in Granada. With a network, nobody would have found out.

None of its ideas is new, and an engineer of the trade could have written its short version by hand. What the loop adds is getting there by itself, with a figure for each rule.

You can [watch it decide](https://motionforge-gamma.vercel.app/workshop/coolevolve#ganador), line by line and hour by hour.

## 5. Against the networks

What researchers usually try for this is a neural network that learns by trial. Two of them got [the same weeks](../engine/README.md#against-the-networks) as Claude. SAC came close, with 33.7% in 100 episodes; PPO got to 27.6% in 330.

In the exam both break the limit: SAC in three of the seven years, PPO in five. And they never stay still. They move their levers from 108 to 270 °C a day, and the program from 5 to 18.

SAC does one thing better. With sensors that are slightly off it saves the same in the weeks that it knows, and the program loses four points: no day is like the one before any more, so it goes back to expecting the worst. That is what it was written to do, and it never breaks the limit.

## 6. What was still not being looked at

With everything decided, one more check: the air that the servers take in. The limit was on the rooms, as in the benchmark. EnergyPlus also knows the range of humidity that the servers admit, and the winner leaves it for between 58 and 2,179 hours a year. The building as it comes does it for longer in all seven, between 269 and 3,915. That is no excuse: nobody was measuring it.

Nor was anybody looking at the water, which the evaporative coolers can spend instead of electricity. That one turned out well, from 17 to 65% less than the building, but by luck and not by design.

Both are limits of the evaluator now: a controller cannot leave them worse than the building does by itself. All the programs of the run have been marked again, and the winner is the same.

## What it takes to trust a number

1. **Charge for everything.** A saving that shows up in somebody else's bill is not a saving.
2. **Limits, not fines.** With a fine there is always a price at which it pays to break the rule.
3. **Three groups of episodes:** to learn, to choose, and an exam that is looked at once.
4. **A rival that costs nothing.** Chance, and three numbers set by hand.
5. **A result that can be read.** It is how one finds out what it does, and what it does not.
6. **Ask what is not being measured,** also when it has all gone well.
