"""SPEC v4.0 §10: simulated decision-makers. Not people: every output of this module is a model consequence.

An agent forms evidence E (hours, positive favours the AI plan) from what its condition shows and follows the AI
with probability logistic(b0 + b * E). Agents read only what the participant page shows (experiment/scenarios.json);
the answer key is used only to score choices.
"""
from __future__ import annotations

import itertools
import json
import os

import numpy as np
import pandas as pd

from berthtrust import planner as P

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SEED = 20261203
N_AGENTS = 2000
SD_B0, SD_LOGB = 0.5, 0.3
GRID = {"B0": [0.0, 1.0, 2.0], "B": [0.5, 1.0, 2.0, 4.0], "k": [1, 3, 10], "sigma_read": [0.0, 1.0], "w": [0.0, 0.5]}


def load_scenarios():
    pub = json.load(open(os.path.join(ROOT, "experiment", "scenarios.json")))
    key = {s["id"]: s for s in json.load(open(os.path.join(ROOT, "analysis", "answer_key.json")))["scenarios"]}
    out = []
    for s in pub["scenarios"]:
        if s["practice"]:
            continue
        k = key[s["id"]]
        plans = {n: tuple(tuple(b) for b in s["plans"][n]["berths"]) for n in ("ai", "alt")}
        out.append({
            "id": s["id"], "label": k["label"], "ai_outcome": k["ai_outcome"], "ru_outcome": k["ru_outcome"],
            "d_plan": s["plans"]["alt"]["planned_wait"] - s["plans"]["ai"]["planned_wait"],
            "d_exp": s["c3"]["alt"]["exp_total_wait"] - s["c3"]["ai"]["exp_total_wait"],
            "lo": np.array([sh["lo"] for sh in s["ships"]]), "hi": np.array([sh["hi"] for sh in s["ships"]]),
            "handling": [sh["handling_h"] for sh in s["ships"]], "berth_free": s["berth_free"], "plans": plans,
        })
    return out


def evidence(cond: int, sc: dict, n: int, k: int, sigma_read: float, w: float, rng) -> np.ndarray:
    if cond == 1:
        return np.full(n, sc["d_plan"])
    if cond == 2:
        a = rng.uniform(sc["lo"], sc["hi"], size=(n, k, len(sc["lo"])))     # naive reading of the 80% range
        diff = (P.total_wait(sc["plans"]["alt"], a, sc["handling"], sc["berth_free"])
                - P.total_wait(sc["plans"]["ai"], a, sc["handling"], sc["berth_free"]))
        return w * sc["d_plan"] + (1 - w) * diff.mean(axis=1)
    if cond == 3:
        return w * sc["d_plan"] + (1 - w) * (sc["d_exp"] + rng.normal(0.0, sigma_read, n) if sigma_read > 0 else
                                             np.full(n, sc["d_exp"]))
    raise ValueError(cond)


def simulate(cond: int, scenarios, B0, B, k, sigma_read, w, n=N_AGENTS, seed_key=(0,)) -> np.ndarray:
    """Returns a boolean matrix (agents x scenarios): followed the AI."""
    rng = np.random.default_rng([SEED, *seed_key, cond])
    b0 = rng.normal(B0, SD_B0, n)
    b = B * np.exp(rng.normal(0.0, SD_LOGB, n))
    follow = np.empty((n, len(scenarios)), dtype=bool)
    for j, sc in enumerate(scenarios):
        e = evidence(cond, sc, n, k, sigma_read, w, rng)
        p = 1.0 / (1.0 + np.exp(-(b0 + b * e)))
        follow[:, j] = rng.random(n) < p
    return follow


def score(follow: np.ndarray, scenarios) -> dict:
    lab = np.array([s["label"] == "ai_correct" for s in scenarios])
    correct = np.where(lab, follow, ~follow)
    waiting = np.where(follow, [s["ai_outcome"] for s in scenarios], [s["ru_outcome"] for s in scenarios])
    return {"AAR": float(follow[:, lab].mean()), "AOR": float((~follow[:, ~lab]).mean()),
            "accuracy": float(correct.mean()), "exp_wait_h": float(waiting.mean(axis=1).mean())}


def cells():
    return [dict(zip(GRID, v)) for v in itertools.product(*GRID.values())]


def as_trials(follow: np.ndarray, scenarios, cond: int, prefix: str) -> pd.DataFrame:
    """Same columns as the app's export, so berthtrust.analysis runs unchanged. Instructed items are marked passed."""
    n, m = follow.shape
    rows = []
    for i in range(n):
        for j, sc in enumerate(scenarios):
            rows.append({"session": f"{prefix}{cond}_{i}", "pid": "", "condition": cond, "version": "sim-v4.0",
                         "trial_index": j, "scenario_id": sc["id"], "practice": False, "ai_label": "A",
                         "ai_position": "left", "choice": "A" if follow[i, j] else "B",
                         "followed_ai": bool(follow[i, j]), "confidence": "" if j < 2 else 4,
                         "instructed_item": j < 2, "instructed_pass": True if j < 2 else "",
                         "rt_choice_ms": 0, "rt_total_ms": 0})
    return pd.DataFrame(rows)
