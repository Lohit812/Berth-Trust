"""DEVELOPMENT-ONLY probe (May-Jun, models fit Jan-Mar, M3 calibrated on Apr). Not a gate; informs a design choice.
Question: if the alternative plan were the expected-waiting-optimal (uncertainty-aware) plan instead of the point
runner-up, would the uncertainty display carry decision-relevant information? Reads no Jul-Aug data."""
import os, sys
import numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
from berthtrust import model as M, planner as P, scenarios as SC  # noqa: E402

snaps = pd.read_parquet(os.path.join(ROOT, "data/processed/snapshots.parquet"))
visits = pd.read_parquet(os.path.join(ROOT, "data/processed/visits.parquet"))
snaps = snaps[snaps["arrival_ts"].dt.month <= 6].copy(); visits = visits[visits["arrival_ts"].dt.month <= 6]
tv = visits[(visits["arrival_ts"].dt.month <= 3)]
snaps = M.add_physics_eta(snaps, float(((tv["arrival_ts"] - tv["harbor_entry_ts"]).dt.total_seconds() / 3600).median()))
snaps["arrival_month"] = snaps["arrival_ts"].dt.month
tr, ca, ev = (snaps[snaps["arrival_month"].isin(ms)].copy() for ms in ([1, 2, 3], [4], [5, 6]))
model, best, _ = M.select_and_fit(tr); ql, qh = M.fit_spread(tr, best)
cal = M.calibrate("M3", model, ql, qh, ca)
iv = M.intervals(model, ql, qh, cal, ev).merge(ev[["visit_id", "t", "length_m"]], on=["visit_id", "t"])
rows = []
for t, g in iv.groupby("t"):
    el = g[g["yhat"] <= 24].sort_values(["yhat", "visit_id"])
    if len(el) < 5: continue
    sh = el.head(5).reset_index(drop=True)
    rng = np.random.default_rng([SC.SEED, int(t.value // 3_600_000_000_000)])
    free = rng.integers(0, 13, 3).astype(float); h = [P.handling_hours(L) for L in sh["length_m"]]
    yhat, act = sh["yhat"].to_numpy(), sh["y_hours"].to_numpy()
    ai, _ = P.cp_sat_plan(yhat, h, free)
    pools = SC.residual_pools(sh, cal)
    r2 = np.random.default_rng(SC.SEED)
    samp = np.column_stack([np.maximum(yhat[i] + r2.choice(pools[i], 1000), 0) for i in range(5)])
    plans = P.all_plans(5)
    exp = np.array([P.total_wait(p, samp, h, free).mean() for p in plans])
    rb = plans[int(np.argmin(exp))]
    if np.abs(P.schedule(rb, yhat, h, free) - P.schedule(ai, yhat, h, free)).max() < 1: continue   # same plan
    ai_r, rb_r = P.total_wait(ai, act, h, free), P.total_wait(rb, act, h, free)
    if abs(ai_r - rb_r) < 1: continue
    rows.append({"t": t, "robust_better": rb_r < ai_r, "gain_h": ai_r - rb_r,
                 "exp_gap": P.total_wait(ai, samp, h, free).mean() - exp.min()})
d = pd.DataFrame(rows)
print(f"dev planning hours where the robust plan differs and the outcome is decisive: {len(d)}")
print(f"robust plan realised better: {d['robust_better'].mean():.1%}; mean realised gain {d['gain_h'].mean():+.2f} h "
      f"(median {d['gain_h'].median():+.2f}); following the display (always robust) scores {d['robust_better'].mean():.1%} "
      f"vs always-accept {1 - d['robust_better'].mean():.1%}")
