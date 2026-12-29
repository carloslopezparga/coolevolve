"""The other way to get a controller: an agent that learns by trial, with a neural network. It is what the field uses for
this problem, and what a program that can be read has to be compared with.

It gets the same plant, the same levers, the same readings and the same twelve weeks, and it is marked by the same
evaluator. One episode of the agent is one simulation, the same that it costs to try one program.

    pip install -e engine[rl]
    python -m coolevolve.rl ppo --episodes 300 --out engine/runs/ppo
"""
from __future__ import annotations

import argparse
import json
import math
import time
from pathlib import Path
from queue import Queue
from threading import Thread

import gymnasium
import numpy as np

from .evaluate import SLACK, SUITES, WARMEST, Episode, Score, measure, reference, saving
from .plant import LEVERS, Controller

SCALE = {                               # middle and half of the usual range of each reading
    "outdoor_temp": (10, 20), "outdoor_dewpoint": (5, 15), "it_load": (0.7, 0.3), "east_temp": (25, 2), "west_temp": (25, 2),
    "cooling_w": (15000, 15000), **{name: ((low + high) / 2, (high - low) / 2) for name, (low, high) in LEVERS.items()},
}
LOW = np.array([low for low, _ in LEVERS.values()], dtype=np.float32)
SPAN = np.array([high - low for low, high in LEVERS.values()], dtype=np.float32)


def seen(obs: dict) -> np.ndarray:
    """The readings around zero, and the hour as a clock: 23:50 is next to 0:00."""
    turn = 2 * math.pi * obs["hour"] / 24
    return np.array([math.sin(turn), math.cos(turn), *((obs[k] - mid) / half for k, (mid, half) in SCALE.items())],
                    dtype=np.float32).clip(-3, 3)


def asked(action: np.ndarray) -> dict:
    return dict(zip(LEVERS, (LOW + (np.clip(action, -1, 1) + 1) / 2 * SPAN).tolist()))


class Over(Exception):
    pass


class Hall(gymnasium.Env):
    """The data centre one step at a time. EnergyPlus runs in a thread and waits for each answer."""

    def __init__(self, episode: Episode = SUITES["learn"][0], heat: float = 10.0):
        self.episode, self.heat, self.thread = episode, heat, None
        self.observation_space = gymnasium.spaces.Box(-3, 3, (2 + len(SCALE),), np.float32)
        self.action_space = gymnasium.spaces.Box(-1, 1, (len(LEVERS),), np.float32)
        self.alone = [c + s for t in episode.simulate(None) for c, s in zip(t.cooling_kwh, t.servers_kwh)]     # kWh a step

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        self.close()
        self.readings, self.answers, self.traces, self.n = Queue(1), Queue(1), [], 0

        def controller(obs: dict, memory: dict) -> dict:
            self.readings.put(obs)
            if (answer := self.answers.get()) is None:
                raise Over
            return answer

        def live() -> None:
            try:
                self.episode.simulate(controller, into=self.traces)
            except Over:
                return
            self.readings.put(None)

        self.thread = Thread(target=live, daemon=True)
        self.thread.start()
        self.last = seen(self.readings.get())
        return self.last, {}

    def step(self, action):
        self.answers.put(asked(action))
        obs = self.readings.get()
        if obs is None:
            self.thread = None
            return self.last, 0.0, True, False, {}
        self.last, self.n = seen(obs), self.n + 1
        now = next(t for t in reversed(self.traces) if t.load)
        spent = now.cooling_kwh[-1] + now.servers_kwh[-1]
        too_hot = now.hottest[-1] - WARMEST - SLACK
        # What the site stops paying in these ten minutes, about 1 kWh, and what it costs to go over the limit.
        fine = self.heat * (1 + min(too_hot, 3)) if too_hot > 0 else 0.0
        return self.last, self.alone[self.n] - spent - fine, False, False, {}

    def close(self) -> None:
        if self.thread is not None and self.thread.is_alive():
            self.answers.put(None)
            self.thread.join()
        self.thread = None


def network(model) -> Controller:
    """What the agent has learnt, as a controller like any other. This one cannot be read."""
    def controller(obs: dict, memory: dict) -> dict:
        return asked(model.predict(seen(obs), deterministic=True)[0])
    return controller


def layers(model) -> dict[str, np.ndarray]:
    """The part of the agent that decides, by itself: three layers of numbers. With them PyTorch is not needed any more."""
    if hasattr(model.policy, "actor"):          # SAC
        inside, last, kind = model.policy.actor.latent_pi, model.policy.actor.mu, "sac"
    else:
        inside, last, kind = model.policy.mlp_extractor.policy_net, model.policy.action_net, "ppo"
    linear = [layer for layer in inside if hasattr(layer, "weight")] + [last]
    return {"kind": np.array(kind), **{f"{name}{i}": getattr(layer, part).detach().numpy().astype(np.float32)
                                       for i, layer in enumerate(linear) for name, part in (("w", "weight"), ("b", "bias"))}}


def frozen(file: Path) -> Controller:
    """The controller that `layers` left in a file."""
    kept = np.load(file)
    ppo, stack = str(kept["kind"]) == "ppo", [(kept[f"w{i}"], kept[f"b{i}"]) for i in range(3)]

    def controller(obs: dict, memory: dict) -> dict:
        x = seen(obs)
        for w, b in stack[:-1]:
            x = np.tanh(w @ x + b) if ppo else np.maximum(w @ x + b, 0)
        x = stack[-1][0] @ x + stack[-1][1]
        return asked(x if ppo else np.tanh(x))
    return controller


def mark(controller: Controller, episodes: tuple[Episode, ...]) -> Score:
    """The evaluator's marks."""
    return Score(tuple(saving(measure(e.simulate(controller)), reference(e)) for e in episodes))


def main() -> None:
    from stable_baselines3 import PPO, SAC
    from stable_baselines3.common.callbacks import BaseCallback

    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("agent", choices=("ppo", "sac"))
    ap.add_argument("--episodes", type=int, default=300)
    ap.add_argument("--every", type=int, default=10, help="episodes between marks")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--heat", type=float, default=10.0, help="kWh that it is fined for each step over the limit")
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)

    import torch
    torch.set_num_threads(1)
    hall, start = Hall(heat=a.heat), time.monotonic()
    steps = len(hall.alone)
    # Every answer shows in the next reading, so it does not look far: a discount of 0.9 is an hour and a half.
    if a.agent == "ppo":
        model = PPO("MlpPolicy", hall, seed=a.seed, gamma=0.9, n_steps=2016, batch_size=252, device="cpu")
    else:
        model = SAC("MlpPolicy", hall, seed=a.seed, gamma=0.9, train_freq=8, gradient_steps=4, learning_starts=steps,
                    device="cpu")
    history: list[dict] = []

    class Marks(BaseCallback):
        best = -1000.0

        def _on_step(self) -> bool:
            if self.num_timesteps % (a.every * steps) == 0:
                score = mark(network(self.model), SUITES["learn"])
                history.append({"episodes": self.num_timesteps // steps, "seconds": round(time.monotonic() - start),
                                **score.as_dict()})
                (a.out / "history.json").write_text(json.dumps(history, indent=1), encoding="utf-8")
                r = score.results[0]
                print(f"{history[-1]['episodes']:5d} episodes {history[-1]['seconds']:6d} s   {score.saving:6.2f} %   "
                      f"{r.hottest:.2f} °C, {100 * r.over:.2f} % over{'' if score.safe else '  NOT SAFE'}", flush=True)
                if score.rank > self.best:
                    self.best = score.rank
                    np.savez_compressed(a.out / "network.npz", **layers(self.model))
            return True

    model.learn(total_timesteps=a.episodes * steps, callback=Marks())


if __name__ == "__main__":
    main()
