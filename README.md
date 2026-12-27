<picture>
  <source media="(prefers-color-scheme: dark) and (prefers-reduced-motion: reduce)" srcset="docs/readme/banner-dark.webp">
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/readme/banner-light.webp">
  <source type="image/avif" media="(prefers-color-scheme: dark)" srcset="docs/readme/banner-dark.avif">
  <source type="image/avif" srcset="docs/readme/banner-light.avif">
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/banner-dark.webp">
  <img src="docs/readme/banner-light.webp" width="100%" alt="A small data hall: cyan beads of cold air run along the floor into the server racks and come out orange, up to the fans of the cooling unit; in front, a page of controller code.">
</picture>

# CoolEvolve

**An AI agent that writes, tests and evolves control code you can read. First mission: cooling data centres.**

[Project document](docs/PROJECT.md) (Spanish) &nbsp;·&nbsp; [Versión en español](README.es.md)

> [!NOTE]
> **In development, phase F0.** The project document and its website are written. The evolution engine is not, so there are no results yet: everything below describes the design. The picture is an illustration of the idea, not a simulation.

## The idea

Cooling takes 7 to 30 % of a data centre's energy according to the IEA, and up to 55 % according to the IIR ([sources](docs/PROJECT.md#14-fuentes)). It is usually run by fixed rules; research has tried reinforcement learning, which saves energy but leaves a network that nobody can read.

CoolEvolve looks for a third way: an LLM proposes controllers as plain Python, a simulator scores them, and the best ones breed the next generation. What comes out is a short program that an engineer can read, audit and deploy.

```mermaid
flowchart LR
    P["<b>Propose</b><br/>an LLM mutates the<br/>best controllers"] --> S["<b>Simulate</b><br/>Sinergym + EnergyPlus<br/>run the data centre"]
    S --> E["<b>Score</b><br/>cooling energy +<br/>temperature penalty"]
    E --> K["<b>Select</b><br/>the best survive,<br/>with some diversity"]
    K --> P
    K --> C["A controller<br/>in readable code"]
```

| | Standard control | Reinforcement learning | CoolEvolve (goal) |
| --- | --- | --- | --- |
| Energy | Reference | High savings in simulation | As good as RL, or better |
| Can you read it? | Yes | No, it is a black box | Yes, it is code |
| Simulations needed | Few | Thousands of episodes | Fewer (to be measured) |

The evaluator is the critical piece, because the agent will exploit whatever it measures. The design has hard temperature limits, hidden test episodes, unseen climates and loads, sandboxed execution and a manual review of the winner.

## Roadmap

| Phase | Dates | What |
| --- | --- | --- |
| **F0 · Groundwork** (current) | Oct–Nov 2026 | Reproduce a ShinkaEvolve example, run Sinergym |
| F1 · MVP | Dec 2026–Feb 2027 | Baselines (default control, PPO, SAC) and the first evolved controller |
| F2 · Rigour | Mar–Jun 2027 | Several climates and loads |
| F3 · Paper | Jun–Aug 2027 | Workshop submission |
| F4 · Pilot | Sep–Dec 2027 | Pilot with a real digital twin |
| F5 · Thesis | Jan–Jun 2028 | Write-up and defence |

## What is in this repository

| Piece | Where | State |
| --- | --- | --- |
| Project document: problem, loop, metrics, risks, sources | [`docs/PROJECT.md`](docs/PROJECT.md) | Written (Spanish) |
| Project website, in Spanish and English | [`web/`](web/) | Runs locally, not published yet |
| Evolution engine | [`engine/`](engine/) | Empty: planned for F1 |

## Run the website

<img src="docs/readme/web.webp" alt="Home page of the CoolEvolve website: the headline AI is running hot next to a wall of server racks coloured from cold to hot, labelled as an illustration and not real data" width="100%">

```bash
cd web
npm ci
npm run dev      # http://localhost:3000 (Spanish) · /en (English)
```

`npm run lint` and `npm run build` are the checks. Its charts are labelled as illustrative.

<details>
<summary>Deploying it</summary>

On Vercel: **Add New → Project**, import `coolevolve`, set **Root Directory** to `web` and deploy. The site works out its public URL from the deployment; with your own domain, set `NEXT_PUBLIC_SITE_URL`.

</details>

## License

There is no licence file yet, so all rights are reserved for now. The fonts in `web/assets/fonts/` keep their own (SIL OFL 1.1).

---

<sub>Final-year project of <a href="https://github.com/carloslopezparga">Carlos López Parga</a> at ETSII-UPM, Madrid · <a href="https://www.linkedin.com/in/carloslopezparga">LinkedIn</a> · the picture is a <a href="https://github.com/carloslopezparga/carloslopezparga/tree/main/scripts/blender">Blender scene written in Python</a></sub>
