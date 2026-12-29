# CoolEvolve

**An AI agent that discovers industrial control algorithms. First mission: cooling the infrastructure of AI.**

[Versión en español](PROJECT.md) &nbsp;·&nbsp; [← README](../README.md)

> **Status:** in development (phase F1, December 2026). Final-year project of the degree in Industrial Technologies Engineering (ETSII-UPM), with the ambition of becoming a startup. The engine works and has had [its first run](../engine/README.md#the-first-run), in simulation. Its figures are marked as such in this document; the others describe the problem and the goals.

---

## 1. The idea in one sentence

CoolEvolve is an agent that **writes, tests and evolves controllers as code**, scored by a simulator, until they beat the industry standard.

- **First application:** cooling data centres.
- **After that:** any industrial system that has a simulator.

---

## 2. The problem: AI has an energy problem

| What | Figure |
| --- | --- |
| Electricity used by data centres in 2024 | ~415 TWh, about 1.5% of the world's electricity<br><sub>IEA, *Energy and AI* (2025)</sub> |
| Forecast for 2030 | ~945 TWh, slightly more than all of Japan today<br><sub>IEA, *Energy and AI* (2025)</sub> |
| Data centres built for AI | Their consumption will be more than 4 times today's by 2030<br><sub>IEA, *Energy and AI* (2025)</sub> |
| Cooling's share | 30–55% of a data centre's energy (IIR); 7–30% according to the IEA, depending on how efficient it is<br><sub>IIR · IEA</sub> |
| Precedent | Google cut the cooling energy of its data centres by 40% with AI<br><sub>Technology Magazine (2025)</sub> |
| Next market | Heating, ventilation and air conditioning (HVAC) is more than half of the energy demand of buildings in developed countries<br><sub>arXiv 2601.23225</sub> |

**The message:** every point saved in cooling is recurring money for the operator and fewer emissions.

---

## 3. How it works: an evolutionary loop

1. **Propose.** An LLM writes a variant of the controller in Python by mutating the best programs so far.
2. **Simulate.** EnergyPlus simulates the operation of Sinergym's data centre with that controller.
3. **Score.** An evaluator measures the electricity that the whole site stops paying. Temperature is a limit: whoever breaks it is out.
4. **Select.** Every program stays in an archive, and the best ones feed the next generation.

**Result:** after many generations, a final controller in **code that can be read, audited and deployed** in the building management system.

### The loop in pseudocode

```python
population = [base_controller]

for generation in range(N):
    # the best ones, plus diversity
    parents = select(population, k=4)
    child = llm.mutate(parents, context=error_report)
    result = simulator.run(child, episode="twelve_weeks")
    # what the servers spend more is charged to it
    score = electricity_saved_by_the_site(result)
    if meets_constraints(result):
        population.add(child, score)

best = choose_in_episodes_nobody_learnt_from(top(population))
exam(best)
```

### From the first program to the winner of the first run

They all start from three fixed numbers, those of the building:

```python
def controller(obs, memory):
    room = 23.0
    water = 7.0
    air = 18.0
    return {"room": room, "water": water, "air": air}
```

This is the winner of 29 December 2026, the 27th that Claude wrote:

```python
DAY = 144


def controller(obs, memory):
    """Warm air whenever the load allows it. The load that counts is the one that is about to come."""
    seen = memory.setdefault("load", [])
    seen.append(obs["it_load"])
    # If the last day went like the one before, the next half hour will be like yesterday's. If not, expect the worst.
    coming = 1.0
    if len(seen) > 2 * DAY and max(abs(a - b) for a, b in zip(seen[-DAY:], seen[-2 * DAY:-DAY])) < 0.02:
        coming = max(seen[-DAY - 1:-DAY + 3])
    warmest = 27.0 - 8.8 * coming
    # Outdoor air does the work alone while it is cool and dry: then, as cold as it comes.
    air = max(obs["outdoor_temp"] + 1.5, 12.0)
    if obs["outdoor_dewpoint"] > 12.5:
        air = warmest
    water = 10.0 if obs["outdoor_temp"] < 18.0 else 5.0
    return {"room": 27.0, "water": water, "air": min(air, warmest)}
```

It saves 32.8% of the cooling electricity on average, in seven simulated years. [What each rule is worth, and what the run does not show](../engine/README.md#the-first-run).

You can [evolve a toy controller](https://motionforge-gamma.vercel.app/workshop/coolevolve#evoluciona) in the browser. There, chance proposes the changes instead of an LLM, and the hall is a heat balance instead of EnergyPlus.

---

## 4. The difference: readable code, not a black box

| Criterion | How each one does |
| --- | --- |
| Energy savings | *Standard control:* the reference<br>*RL:* high in simulation<br>**CoolEvolve:** as good as RL, or better (the goal). First run: 32.8% in simulation |
| Interpretability | *Standard control:* full<br>*RL:* black box<br>**CoolEvolve:** readable code |
| Trials needed | *Standard control:* few<br>*RL:* more. In the first run, 100 episodes of SAC and 330 of PPO<br>**CoolEvolve:** fewer (the goal). First run: 29 programs |
| Deployment in existing systems | *Standard control:* direct<br>*RL:* hard<br>**CoolEvolve:** direct, because it is code |
| Trust of the operator | *Standard control:* high<br>*RL:* low<br>**CoolEvolve:** high, because it can be audited |

**Goal of the thesis:** to match or beat RL in savings, with fewer simulations and a result that an engineer can read.

---

## 5. Why now

- **AlphaEvolve opened the way.** DeepMind's evolutionary coding agent discovered new algorithms in mathematics and improved Google's infrastructure.
- **Open source already competes.** CodeEvolve matches or beats AlphaEvolve in 5 of the 9 problems of its benchmark. ShinkaEvolve was accepted at ICLR 2026.
- **It is moving into engineering.** It is already applied to the physical design of chips (GoalEvolve) and to computer architecture (data prefetchers).
- **The gap:** industrial control and energy, almost unexplored.

---

## 6. Technical architecture

| Part | Tool |
|---|---|
| Evolutionary engine | Its own, in [`engine/`](../engine/). ShinkaEvolve, OpenEvolve or CodeEvolve (open source), to compare with |
| Simulator | EnergyPlus 25.2, with the two-zone data centre and the weather of Sinergym |
| Evaluator | Its own: the electricity of the whole site, with hard limits of temperature, water and humidity |
| Baselines | The default control, the best fixed numbers and chance. PPO and SAC (Stable-Baselines3) |
| LLMs | Claude, through its API or through Claude Code; Gemini or an open model as an option |
| Tracking | Git and GitHub: every program of a run stays in an archive, with its marks |

### Principles of the evaluator (the critical piece)

The agent optimises whatever the evaluator measures, so it has to be impossible to cheat:

- Hard temperature limits: a controller that breaks them is discarded.
- What nobody pays for is a limit too: neither the water nor the humidity of the servers' air may get worse than in the building by itself.
- Hidden test episodes that the agent never sees while it evolves.
- Validation in climates and loads it has not seen.
- The text is checked before it runs, and there is a limit on how complex it can be.
- Review of the winning controller by hand, by somebody else. Still to be done for the first one.

The first run already showed why. In the model of the benchmark, the servers spend twice as much at 30 °C as at 15 °C, so a controller that only warms the rooms spends 16% less on cooling and makes the whole site pay 13% more. An evaluator that looked at the cooling alone would have called it the best.

---

## 7. Measures of success

| Measure | What it tells |
| --- | --- |
| Cooling energy saved | Against Sinergym's default control<br>*Goal:* [to be defined]<br>*First run:* 32.8% on average |
| Thermal violations | Time with the temperature out of range<br>*Goal:* no worse than the baseline<br>*First run:* none in the rooms, 27.02 °C at most. The humidity is not watched yet |
| Sample efficiency | Simulations needed, against PPO and SAC<br>*Goal:* fewer<br>*First run:* 29 programs. SAC had 100 and PPO 330, and neither got as far |
| Generalisation | Performance in climates and loads it has not seen<br>*Goal:* no serious drop<br>*First run:* 35.0% where it learnt, and from 21.5 to 46.2% in the exam |
| Interpretability | Size and clarity of the final controller<br>*Goal:* an engineer can read it without help<br>*First run:* 18 lines |

---

## 8. Roadmap

| Phase | What |
| --- | --- |
| **F0 · Groundwork**<br>Oct–Nov 2026 | Python in depth and run Sinergym. Reproducing a ShinkaEvolve example is still to be done |
| **F1 · MVP** *(now)*<br>Dec 2026–Feb 2027 | Baselines (default and PPO/SAC), first evolved controller and public repository. Repeating the run through the API is still to be done |
| **F2 · Rigour**<br>Mar–Jun 2027 | Supervisor and co-supervisor, several climates and loads, the actúaupm competition and a technical post |
| **F3 · Paper**<br>Jun–Aug 2027 | Submission to a NeurIPS or ICLR workshop and first talks with operators |
| **F4 · Pilot**<br>Sep–Dec 2027 | Pilot with a real digital twin |
| **F5 · Thesis and launch**<br>Jan–Jun 2028 | Write-up, defence and application to Y Combinator |

---

## 9. Vision: CoolEvolve Sites (phase 2, a concept)

**From cooling data centres to creating them.** AI needs computing capacity faster than new data centres can be built. Meanwhile, many existing buildings are underused.

**The idea:**

- Companies, property owners or private individuals register their building.
- The platform combines AI and structural analysis to find out whether it can host computing:
  - load capacity of the floors, for the racks;
  - electrical power available;
  - cooling options;
  - vibration.
- With that, it generates the retrofit plan.
- The owner earns money by providing space and energy.
- Once it is running, CoolEvolve controls the cooling.

**Status:** an idea, for after the thesis.

---

## 10. One engine, many markets

Change the evaluator and you change the industry:

- **Factory planning:** heuristics to sequence orders and machines.
- **Process control:** control loops and setpoints in chemical or food plants.
- **Batteries and grid:** when to charge, discharge and sell energy.
- **Buildings:** hospitals and offices, with benchmarks such as BOPTEST or Sinergym.
- **Robotics:** motion policies evaluated in MuJoCo.
- **Trading:** strategies with the backtest as the evaluator.

---

## 11. Business model

1. **The client provides** the digital twin (an EnergyPlus model) of its data centre, and operating data.
2. **CoolEvolve delivers** a controller as code, validated in simulation, with a report of the savings expected.
3. **Payment:** a percentage of the verified savings, or a yearly licence.

**First clients:** colocation operators, maintenance engineering firms and makers of building management systems.

**Expansion:** data centres → hospitals and offices → process control → factory planning.

---

## 12. Risks, and how they are managed

| Risk | What reduces it |
|---|---|
| The jump from simulation to reality | The thesis lives in simulation; the real pilot is a startup phase. Validation in several climates and loads |
| Cheating the evaluator | Hard limits, hidden test episodes and a manual review of the winning code |
| API cost | Cheap models to mutate and expensive ones only to refine; short episodes to filter |
| Slow simulation | Run in parallel, and start with episodes of weeks, not of whole years |
| Somebody publishes it first | Speed, a public repository early, and standing out in experimental rigour and deployment |

---

## 13. About the author

**Carlos López Parga**, student of Industrial Technologies Engineering at ETSII-UPM (Madrid). He is building CoolEvolve as his final-year project, with the ambition of becoming a startup.

- GitHub: [github.com/carloslopezparga](https://github.com/carloslopezparga)
- LinkedIn: [linkedin.com/in/carloslopezparga](https://linkedin.com/in/carloslopezparga)

---

## 14. Sources

- IEA, *Energy and AI* (2025): consumption of data centres in 2024 and forecast for 2030.
- IIR (International Institute of Refrigeration): cooling's share of a data centre's consumption.
- Technology Magazine (September 2025): Google's 40% cut in cooling with AI.
- Sinergym (Jiménez-Raboso et al., 2021): simulator and data centre environment on top of EnergyPlus.
- *Agile RL through Separable Neural Architecture* (arXiv 2601.23225): cost of the training episodes, the IEA's range and HVAC's share.
- AlphaEvolve (DeepMind, 2025) · CodeEvolve (arXiv 2510.14150) · ShinkaEvolve (ICLR 2026).
- GoalEvolve (arXiv 2608.16733) · ArchAgent v2 (arXiv 2608.09874).
