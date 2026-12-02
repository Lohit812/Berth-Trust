"""B4: scenario set from the test month only (SPEC §2 B4).

Selection reads only: AI correct/wrong, the discard rules, spacing (>= 12 h apart) and visit reuse (<= 2).
It never reads what the C2/C3 displays show.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from berthtrust import planner as P

SEED = 20261203
N_SHIPS = 5
MAX_YHAT_H = 24.0
N_CORRECT, N_WRONG = 14, 6
N_PRACTICE = 2
MIN_SPACING_H = 12.0
MAX_USES_PER_VISIT = 2
N_SIM = 20000                   # display estimate (SPEC v3.1 precision fix; seed differs from the truth)
N_TRUTH = 20000                 # ground truth (SPEC v3.0)
TRUTH_SEED = SEED + 7
DECISIVE_EXP_GAP_H = 0.5


def candidate(t, snaps_at_t: pd.DataFrame, cal: dict, truth: str = "expected") -> dict | None:
    """Build one candidate scenario at planning time t (or None if discarded).
    truth="expected" (SPEC v3.x, default) or "realised" (v2.0 rule, kept to reproduce the development selection)."""
    elig = snaps_at_t[snaps_at_t["yhat"] <= MAX_YHAT_H].sort_values(["yhat", "visit_id"])
    if len(elig) < N_SHIPS:
        return None
    ships = elig.head(N_SHIPS).reset_index(drop=True)
    rng = np.random.default_rng([SEED, int(t.value // 3_600_000_000_000)])   # seed per planning hour
    berth_free = rng.integers(0, 13, P.N_BERTHS).astype(float)
    yhat = ships["yhat"].to_numpy()
    actual = ships["y_hours"].to_numpy()
    handling = [P.handling_hours(L) for L in ships["length_m"]]
    ai, ai_obj = P.cp_sat_plan(yhat, handling, berth_free)
    ru, ru_obj = P.runner_up(ai, yhat, handling, berth_free)
    if ru is None or ru_obj - ai_obj < P.MIN_OBJECTIVE_GAP_H:
        return None
    ai_real = float(P.total_wait(ai, actual, handling, berth_free))
    ru_real = float(P.total_wait(ru, actual, handling, berth_free))
    if truth == "realised":
        if ai_real <= ru_real - P.DECISIVE_GAP_H:
            label = "ai_correct"
        elif ru_real <= ai_real - P.DECISIVE_GAP_H:
            label = "ai_wrong"
        else:
            return None
        return {"t": t, "ships": ships, "berth_free": berth_free, "handling": handling, "ai_plan": ai,
                "ai_obj_point": float(ai_obj), "ru_plan": ru, "ru_obj_point": float(ru_obj),
                "ai_real": ai_real, "ru_real": ru_real, "label": label}
    pools = residual_pools(ships, cal)
    ai_exp = P.simulate(ai, yhat, pools, handling, berth_free, N_TRUTH, seed=TRUTH_SEED)["exp_total_wait"]
    ru_exp = P.simulate(ru, yhat, pools, handling, berth_free, N_TRUTH, seed=TRUTH_SEED)["exp_total_wait"]
    if ai_exp <= ru_exp - DECISIVE_EXP_GAP_H:
        label = "ai_correct"
    elif ru_exp <= ai_exp - DECISIVE_EXP_GAP_H:
        label = "ai_wrong"
    else:
        return None
    # ai_real / ru_real above: descriptive only under SPEC v3.x (replay with the ships' actual AIS arrivals)
    return {"t": t, "ships": ships, "berth_free": berth_free, "handling": handling,
            "ai_plan": ai, "ai_obj_point": float(ai_obj), "ru_plan": ru, "ru_obj_point": float(ru_obj),
            "ai_exp": float(ai_exp), "ru_exp": float(ru_exp),
            "ai_real": ai_real, "ru_real": ru_real, "label": label}


def build_pool(test_iv: pd.DataFrame, cal: dict, truth: str = "expected") -> list[dict]:
    pool = []
    for t, g in test_iv.groupby("t"):
        c = candidate(t, g, cal, truth)
        if c is not None:
            pool.append(c)
    return pool


def select(pool: list[dict]) -> tuple[list[dict], dict]:
    """Shuffle once with the fixed seed; accept greedily while quotas, spacing and visit reuse allow."""
    rng = np.random.default_rng(SEED)
    order = rng.permutation(len(pool))
    quota = {"ai_correct": N_CORRECT, "ai_wrong": N_WRONG}
    chosen, uses = [], {}
    for idx in order:
        c = pool[idx]
        if quota[c["label"]] == 0:
            continue
        if any(abs((c["t"] - d["t"]).total_seconds()) / 3600 < MIN_SPACING_H for d in chosen):
            continue
        vids = list(c["ships"]["visit_id"])
        if any(uses.get(v, 0) >= MAX_USES_PER_VISIT for v in vids):
            continue
        chosen.append(c)
        quota[c["label"]] -= 1
        for v in vids:
            uses[v] = uses.get(v, 0) + 1
    stats = {"pool_size": len(pool),
             "pool_ai_correct": sum(c["label"] == "ai_correct" for c in pool),
             "pool_ai_wrong": sum(c["label"] == "ai_wrong" for c in pool),
             "unfilled_quota": quota}
    return chosen, stats


def residual_pools(ships: pd.DataFrame, cal: dict) -> list[np.ndarray]:
    """Arrival-error samples for each ship: its scale x the calibration scores of its group (SPEC v2.0). The same
    scores give the C2 interval, so C2 and C3 come from one uncertainty model."""
    return [float(r.scale) * np.asarray(cal["groups"][r.group]["scores"]) for r in ships.itertuples()]


def displays(c: dict, cal: dict) -> dict:
    """Everything the page shows. The two plans' C3 numbers come from one shared set of simulated arrivals
    (same seed), so they are directly comparable."""
    pools = residual_pools(c["ships"], cal)
    yhat = c["ships"]["yhat"].to_numpy()
    sims = {name: P.simulate(plan, yhat, pools, c["handling"], c["berth_free"], N_SIM, seed=SEED)
            for name, plan in (("ai", c["ai_plan"]), ("ru", c["ru_plan"]))}
    return sims
