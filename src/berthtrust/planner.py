"""B3: berth planner (SPEC §2 B3).

A plan is a tuple of 3 tuples: the ordered ships served at each berth. Times are hours from the planning time.
Start of a ship = max(its arrival, the previous ship's finish on that berth, the berth's free time).
Objective = total waiting hours = sum(start - arrival).
"""
from __future__ import annotations

import itertools
from functools import lru_cache

import numpy as np
from ortools.sat.python import cp_model

N_BERTHS = 3
MINUTES = 60
MIN_START_DIFF_H = 1.0          # runner-up must move at least one ship's planned start by >= 1 h
MIN_OBJECTIVE_GAP_H = 0.25      # ... and be worse than the AI plan by >= 0.25 h, else discard
DECISIVE_GAP_H = 1.0            # AI correct/wrong only when realised waiting differs by >= 1 h


def handling_hours(length_m: float) -> float:
    """SPEC A3: fixed handling time by ship length."""
    if length_m < 250:
        return 12.0
    if length_m < 330:
        return 16.0
    return 20.0


def schedule(plan, arrivals, handling, berth_free):
    """Earliest-start schedule of a plan. Works on 1-D arrivals (one outcome) or 2-D (samples x ships).
    Returns starts with the same shape as arrivals."""
    a = np.asarray(arrivals, dtype=float)
    starts = np.zeros_like(a)
    for k, seq in enumerate(plan):
        free = np.full(a.shape[:-1], float(berth_free[k])) if a.ndim > 1 else float(berth_free[k])
        for i in seq:
            s = np.maximum(a[..., i], free)
            starts[..., i] = s
            free = s + handling[i]
    return starts


def total_wait(plan, arrivals, handling, berth_free):
    a = np.asarray(arrivals, dtype=float)
    return (schedule(plan, a, handling, berth_free) - a).sum(axis=-1)


@lru_cache(maxsize=None)
def all_plans(n_ships: int, n_berths: int = N_BERTHS):
    """Every assignment + order of n ships on labelled berths (5 ships, 3 berths -> 2,520 plans)."""
    plans = []
    for perm in itertools.permutations(range(n_ships)):
        for cuts in itertools.combinations_with_replacement(range(n_ships + 1), n_berths - 1):
            bounds = (0,) + cuts + (n_ships,)
            plans.append(tuple(tuple(perm[bounds[k]:bounds[k + 1]]) for k in range(n_berths)))
    return plans


def brute_force(arrivals, handling, berth_free):
    """Returns (plans, objectives, start matrix) for every plan. Test oracle for cp_sat_plan."""
    plans = all_plans(len(arrivals))
    starts = np.array([schedule(p, arrivals, handling, berth_free) for p in plans])
    obj = (starts - np.asarray(arrivals)).sum(axis=1)
    return plans, obj, starts


def cp_sat_plan(arrivals, handling, berth_free, time_limit_s: float = 10.0):
    """AI plan: CP-SAT optimum of total waiting under the given (point) arrivals. Integer minutes."""
    n = len(arrivals)
    a = [int(round(x * MINUTES)) for x in arrivals]
    p = [int(round(x * MINUTES)) for x in handling]
    f = [int(round(x * MINUTES)) for x in berth_free]
    horizon = max(a) + sum(p) + max(f) + 1
    m = cp_model.CpModel()
    start = [m.NewIntVar(a[i], horizon, f"s{i}") for i in range(n)]
    assign = [[m.NewBoolVar(f"x{i}_{k}") for k in range(N_BERTHS)] for i in range(n)]
    for i in range(n):
        m.AddExactlyOne(assign[i])
    for k in range(N_BERTHS):
        ivs = []
        for i in range(n):
            ivs.append(m.NewOptionalIntervalVar(start[i], p[i], start[i] + p[i], assign[i][k], f"iv{i}_{k}"))
            m.Add(start[i] >= f[k]).OnlyEnforceIf(assign[i][k])
        m.AddNoOverlap(ivs)
    m.Minimize(sum(start[i] - a[i] for i in range(n)))
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = time_limit_s
    solver.parameters.num_workers = 1
    solver.parameters.random_seed = 0
    status = solver.Solve(m)
    if status != cp_model.OPTIMAL:
        raise RuntimeError(f"CP-SAT did not prove optimality: {solver.StatusName(status)}")
    berth_of = [next(k for k in range(N_BERTHS) if solver.Value(assign[i][k])) for i in range(n)]
    s_val = [solver.Value(start[i]) for i in range(n)]
    plan = tuple(tuple(sorted((i for i in range(n) if berth_of[i] == k), key=lambda i: (s_val[i], i)))
                 for k in range(N_BERTHS))
    return plan, solver.ObjectiveValue() / MINUTES


def runner_up(ai_plan, arrivals, handling, berth_free):
    """Best plan under point arrivals whose earliest-start schedule moves >= 1 ship by >= 1 h
    relative to the AI plan. Ties broken by enumeration order (deterministic)."""
    plans, obj, starts = brute_force(arrivals, handling, berth_free)
    ai_starts = schedule(ai_plan, arrivals, handling, berth_free)
    differs = (np.abs(starts - ai_starts) >= MIN_START_DIFF_H - 1e-9).any(axis=1)
    if not differs.any():
        return None, None
    idx = np.flatnonzero(differs)[np.argmin(obj[differs])]
    return plans[idx], float(obj[idx])


def simulate(plan, yhat, residual_pools, handling, berth_free, n_samples=2000, seed=0, wait_threshold_h=1.0):
    """C3 clash risk (SPEC A5): sample each ship's arrival as yhat + a residual drawn from its horizon bin's
    calibration residuals, independently across ships; replay the plan."""
    rng = np.random.default_rng(seed)
    samp = np.column_stack([np.maximum(yhat[i] + rng.choice(residual_pools[i], n_samples), 0.0)
                            for i in range(len(yhat))])
    waits = schedule(plan, samp, handling, berth_free) - samp
    tot = waits.sum(axis=1)
    return {"p_wait_gt": (waits > wait_threshold_h).mean(axis=0).tolist(),
            "exp_total_wait": float(tot.mean()),
            "total_wait_p10": float(np.percentile(tot, 10)),
            "total_wait_p90": float(np.percentile(tot, 90))}
