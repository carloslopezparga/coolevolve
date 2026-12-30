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

[The engine](engine/README.md) &nbsp;·&nbsp; [The story of its first run](docs/CASE_STUDY.md) &nbsp;·&nbsp; [Project document](docs/PROJECT.en.md) &nbsp;·&nbsp; [Versión en español](README.es.md)

[Open the machine in 3D](https://motionforge-gamma.vercel.app/workshop/coolevolve): turn it, stop it and look into [the controller](https://motionforge-gamma.vercel.app/workshop/coolevolve#1), [the simulator](https://motionforge-gamma.vercel.app/workshop/coolevolve#2), [what cooling costs](https://motionforge-gamma.vercel.app/workshop/coolevolve#3), [what is controlled](https://motionforge-gamma.vercel.app/workshop/coolevolve#4) and [the score](https://motionforge-gamma.vercel.app/workshop/coolevolve#5).

> [!NOTE]
> **In development, phase F1.** The engine works and has had [its first run](#first-results), in simulation. It is one building and one run: [this is what it does not show](engine/README.md#what-it-does-not-show). The picture above is an illustration of the idea.

## The idea

Cooling takes 7 to 30% of a data centre's energy according to the IEA, and up to 55% according to the IIR ([sources](docs/PROJECT.en.md#14-sources)). It is usually run by fixed rules; research has tried reinforcement learning, which saves energy but leaves a network that nobody can read.

CoolEvolve looks for a third way: an LLM proposes controllers as plain Python, a simulator scores them, and the best ones breed the next generation. What comes out is a short program that an engineer can read, audit and deploy.

1. **Propose.** An LLM mutates the best controllers.
2. **Simulate.** EnergyPlus runs [Sinergym](https://github.com/ugr-sail/sinergym)'s data centre with each one.
3. **Score.** The electricity that the whole site stops paying. Heat is a limit: whoever breaks it is out.
4. **Select.** The best survive, with some diversity, and the loop starts again.

How it compares with what exists:

- **Standard control** is the reference for energy. It can be read, and it needs few simulations.
- **Reinforcement learning** saves a lot in simulation, but it takes more simulations and ends up as a black box.
- **CoolEvolve** aims at the same savings or better, in code that can be read and with fewer simulations. In its first run it got there against two networks, [with these limits](engine/README.md#against-the-networks).

The evaluator is the critical piece, because the agent will exploit whatever it measures. It has hard limits of temperature, water and humidity, hidden test episodes, climates and loads that nobody learnt from, and it checks every program before running it. One part of the design is still to be done: somebody else reviewing the winner by hand.

## First results

Claude wrote [29 controllers](engine/results/first-run/README.md). The best one saves **32.8%** of the cooling electricity in an exam of seven whole simulated years, in five climates, and no room goes above 27.02 °C. The best of 987 written by chance saves 21.5%, and three fixed numbers, chosen as well as can be, 20.5%.

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="docs/readme/first-run-tall-dark.svg">
  <source media="(max-width: 600px)" srcset="docs/readme/first-run-tall-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/first-run-wide-dark.svg">
  <img src="docs/readme/first-run-wide-light.svg" width="100%" alt="Two charts. On the left, the best saving by programs tried in twelve weeks of Chicago: Claude reaches 35.0% with its 27th; chance, 29.8% in the best of its three runs of 329; three fixed numbers, 22.2%. On the right, the seven years of the exam: the winner saves between 21.5% in Tucson and 46.2% in Port Angeles, and in all of them more than the other two.">
</picture>

- **It can be read.** [The winner](engine/results/first-run/winner.py) is 18 lines long, and you can [watch it decide](https://motionforge-gamma.vercel.app/workshop/coolevolve#ganador) hour by hour. Each of its rules can be taken out to see [what it is worth](engine/README.md#the-first-run). That is how it was found out that half of its lines are worth less than a point in the exam.
- **Two neural networks fall behind.** With the same weeks to learn from, SAC comes close in 100 episodes. In the exam it breaks the limit in three years of seven, and PPO in five. [The comparison](engine/README.md#against-the-networks) also says what SAC does better.
- **Counting only the cooling picks the wrong one.** In the benchmark's own model, warmer rooms spend 16% less on cooling, and make the servers spend so much more that [the whole site pays 13% more](engine/README.md#what-counts-as-better).
- **Chance learns its weeks by heart.** Ten of its twelve finalists got too hot in episodes that they had not seen. That is why there is a group to learn from and another one to choose with.

## Try the loop

The real one takes three lines, and no key: [the engine](engine/README.md). And a toy version runs in the browser: **[evolve one yourself](https://motionforge-gamma.vercel.app/workshop/coolevolve#evoluciona)**. There, chance proposes the changes instead of an LLM, and the hall is a heat balance instead of EnergyPlus, so its savings say nothing about the real one.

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

What the toy does show is why the evaluator is the critical piece:

- **Without the temperature limit,** the winner leaves the servers at 35 °C.
- **Without hidden days,** nobody would notice that almost half of the winners fail in a heatwave they had never seen.

## Roadmap

| Phase | What |
| --- | --- |
| F0 · Groundwork<br>Oct–Nov 2026 | Run Sinergym: done. Reproduce a ShinkaEvolve example: still to do |
| **F1 · MVP** (current)<br>Dec 2026–Feb 2027 | Default control, PPO, SAC and the first evolved controller: done. The same run through the API: still to do |
| F2 · Rigour<br>Mar–Jun 2027 | Several climates and loads |
| F3 · Paper<br>Jun–Aug 2027 | Workshop submission |
| F4 · Pilot<br>Sep–Dec 2027 | Pilot with a real digital twin |
| F5 · Thesis<br>Jan–Jun 2028 | Write-up and defence |

## What is in this repository

- **Project document**, in [`docs/PROJECT.en.md`](docs/PROJECT.en.md) ([Spanish](docs/PROJECT.md)). Written. It holds the problem, loop, metrics, risks, sources.
- **Project website, in Spanish and English**, in [`web/`](web/). Runs locally, not published yet.
- **Evolution engine**, in [`engine/`](engine/). Works, and is tested on Linux, Windows and Mac. With every program of the first run.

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

[MIT](LICENSE) © 2026 Carlos López Parga. The fonts in `web/assets/fonts/` keep their own (SIL OFL 1.1).

---

<sub>Final-year project of <a href="https://github.com/carloslopezparga">Carlos López Parga</a> at ETSII-UPM, Madrid · <a href="https://www.linkedin.com/in/carloslopezparga">LinkedIn</a> · the picture is a <a href="https://github.com/carloslopezparga/carloslopezparga/tree/main/scripts/blender">Blender scene written in Python</a></sub>
