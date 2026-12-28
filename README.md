<a href="https://motionforge-gamma.vercel.app/workshop/coolevolve">
<picture>
  <source media="(prefers-color-scheme: dark) and (prefers-reduced-motion: reduce)" srcset="docs/readme/banner-dark.webp">
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/readme/banner-light.webp">
  <source type="image/avif" media="(prefers-color-scheme: dark)" srcset="docs/readme/banner-dark.avif">
  <source type="image/avif" srcset="docs/readme/banner-light.avif">
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/banner-dark.webp">
  <img src="docs/readme/banner-light.webp" width="100%" alt="A small data hall: cyan beads of cold air run along the floor into the server racks and come out orange, up to the fans of the cooling unit; in front, a page of controller code.">
</picture>
</a>

# CoolEvolve

**An AI agent that writes, tests and evolves control code you can read. First mission: cooling data centres.**

[Project document](docs/PROJECT.en.md) &nbsp;·&nbsp; [Versión en español](README.es.md)

[Open the machine in 3D](https://motionforge-gamma.vercel.app/workshop/coolevolve): turn it, stop it and look into [the controller](https://motionforge-gamma.vercel.app/workshop/coolevolve#1), [the simulator](https://motionforge-gamma.vercel.app/workshop/coolevolve#2), [what cooling costs](https://motionforge-gamma.vercel.app/workshop/coolevolve#3), [what is controlled](https://motionforge-gamma.vercel.app/workshop/coolevolve#4) and [the score](https://motionforge-gamma.vercel.app/workshop/coolevolve#5).

> [!NOTE]
> **In development, phase F0.** The project document and its website are written. The evolution engine is not, so there are no results yet: everything below describes the design. The picture is an illustration of the idea, not a simulation.

## The idea

Cooling takes 7 to 30% of a data centre's energy according to the IEA, and up to 55% according to the IIR ([sources](docs/PROJECT.en.md#14-sources)). It is usually run by fixed rules; research has tried reinforcement learning, which saves energy but leaves a network that nobody can read.

CoolEvolve looks for a third way: an LLM proposes controllers as plain Python, a simulator scores them, and the best ones breed the next generation. What comes out is a short program that an engineer can read, audit and deploy.

1. **Propose.** An LLM mutates the best controllers.
2. **Simulate.** Sinergym and EnergyPlus run the data centre with each one.
3. **Score.** Cooling energy, plus a penalty for temperature.
4. **Select.** The best survive, with some diversity, and the loop starts again.

How it compares with what exists:

- **Standard control** is the reference for energy. It can be read, and it needs few simulations.
- **Reinforcement learning** saves a lot in simulation, but it takes thousands of episodes and ends up as a black box.
- **CoolEvolve** aims at the same savings or better, in code that can be read and with fewer simulations. That is still to be measured.

The evaluator is the critical piece, because the agent will exploit whatever it measures. The design has hard temperature limits, hidden test episodes, unseen climates and loads, sandboxed execution and a manual review of the winner.

## Try the loop

A toy version runs in the browser: **[evolve one yourself](https://motionforge-gamma.vercel.app/workshop/coolevolve#evoluciona)**. Chance proposes the changes instead of an LLM, and the hall is a heat balance instead of EnergyPlus, so its savings say nothing about the real one.

<p>
<a href="https://motionforge-gamma.vercel.app/workshop/coolevolve#evoluciona">
<picture>
  <source media="(prefers-reduced-motion: reduce) and (max-width: 600px)" srcset="docs/readme/evolve-tall-en.webp">
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/readme/evolve-wide-en.webp">
  <source type="image/avif" media="(max-width: 600px)" srcset="docs/readme/evolve-tall-en.avif">
  <source type="image/avif" srcset="docs/readme/evolve-wide-en.avif">
  <source media="(max-width: 600px)" srcset="docs/readme/evolve-tall-en.webp">
  <img src="docs/readme/evolve-wide-en.webp" width="100%" alt="A run of the toy: 40 generations of dots, one per program. The best one uses less energy each time, the orange ones that get too hot are thrown away, and next to it the code of the winner grows into three readable rules.">
</picture>
</a>
</p>

What it does show is why the evaluator is the critical piece:

- **Without the temperature limit,** the winner leaves the servers at 35 °C.
- **Without hidden days,** nobody would notice that almost half of the winners fail in a heatwave they had never seen.

## Roadmap

| Phase | What |
| --- | --- |
| **F0 · Groundwork** (current)<br>Oct–Nov 2026 | Reproduce a ShinkaEvolve example, run Sinergym |
| F1 · MVP<br>Dec 2026–Feb 2027 | Baselines (default control, PPO, SAC) and the first evolved controller |
| F2 · Rigour<br>Mar–Jun 2027 | Several climates and loads |
| F3 · Paper<br>Jun–Aug 2027 | Workshop submission |
| F4 · Pilot<br>Sep–Dec 2027 | Pilot with a real digital twin |
| F5 · Thesis<br>Jan–Jun 2028 | Write-up and defence |

## What is in this repository

- **Project document**, in [`docs/PROJECT.en.md`](docs/PROJECT.en.md) ([Spanish](docs/PROJECT.md)). Written. It holds the problem, loop, metrics, risks, sources.
- **Project website, in Spanish and English**, in [`web/`](web/). Runs locally, not published yet.
- **Evolution engine**, in [`engine/`](engine/). Empty: planned for F1.

## Run the website

<img src="docs/readme/web.webp" alt="Home page of the CoolEvolve website: the headline AI is running hot next to a wall of server racks coloured from cold to hot, labelled as an illustration and not real data" width="100%">

```bash
cd web
npm ci
npm run dev
```

It opens at `http://localhost:3000`, in Spanish; the English version is at `/en`. `npm run lint` and `npm run build` are the checks. Its charts are labelled as illustrative.

<details>
<summary>Deploying it</summary>

On Vercel: **Add New → Project**, import `coolevolve`, set **Root Directory** to `web` and deploy. The site works out its public URL from the deployment; with your own domain, set `NEXT_PUBLIC_SITE_URL`.

</details>

## License

There is no licence file yet, so all rights are reserved for now. The fonts in `web/assets/fonts/` keep their own (SIL OFL 1.1).

---

<sub>Final-year project of <a href="https://github.com/carloslopezparga">Carlos López Parga</a> at ETSII-UPM, Madrid · <a href="https://www.linkedin.com/in/carloslopezparga">LinkedIn</a> · the picture is a <a href="https://github.com/carloslopezparga/carloslopezparga/tree/main/scripts/blender">Blender scene written in Python</a></sub>
