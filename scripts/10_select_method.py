"""SPEC v2.0 §2 B2: choose the uncertainty method on DEVELOPMENT data only.
Fit Jan-Mar, calibrate Apr, evaluate May-Jun. Reads no Jul-Aug data (asserted)."""
import json
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
from berthtrust import model as M, scenarios as SC  # noqa: E402

if __name__ == "__main__":
    visits = pd.read_parquet(os.path.join(ROOT, "data", "processed", "visits.parquet"))
    snaps = pd.read_parquet(os.path.join(ROOT, "data", "processed", "snapshots.parquet"))
    snaps = snaps[snaps["arrival_ts"].dt.month <= 6].copy()
    visits = visits[visits["arrival_ts"].dt.month <= 6]
    assert snaps["arrival_ts"].max() < pd.Timestamp("2024-07-01") and snaps["t"].max() < pd.Timestamp("2024-07-01")

    tv = visits[(visits["arrival_ts"].dt.month <= 3) & visits["harbor_entry_ts"].notna()]
    pilot_offset = float(((tv["arrival_ts"] - tv["harbor_entry_ts"]).dt.total_seconds() / 3600).median())
    snaps = M.add_physics_eta(snaps, pilot_offset)
    snaps["arrival_month"] = snaps["arrival_ts"].dt.month
    tr, ca, ev = (snaps[snaps["arrival_month"].isin(ms)].copy() for ms in ([1, 2, 3], [4], [5, 6]))

    model, best, _ = M.select_and_fit(tr)
    q_lo, q_hi = M.fit_spread(tr, best)
    rows, pools = [], {}
    for meth in M.METHODS:
        cal = M.calibrate(meth, model, q_lo, q_hi, ca)
        iv = M.intervals(model, q_lo, q_hi, cal, ev).merge(ev[["visit_id", "t", "length_m"]], on=["visit_id", "t"])
        g2 = M.g2_check(iv)
        pool = SC.build_pool(iv, cal, truth="realised")   # the v2.0 rule this selection was frozen under
        right = []
        n_sim, SC.N_SIM = SC.N_SIM, 2000                      # v2.0 display draws
        for c in pool:
            sims = SC.displays(c, cal)
            signal = "ai_correct" if sims["ai"]["exp_total_wait"] <= sims["ru"]["exp_total_wait"] else "ai_wrong"
            right.append(signal == c["label"])
        SC.N_SIM = n_sim
        pools[meth] = [str(c["t"]) for c in pool]
        rows.append({"method": meth, "coverage": g2["overall"], **{f"cov_{k}": v for k, v in g2["per_bin"].items()},
                     "mean_width_h": g2["mean_width"], "g2_pass": g2["pass"], "pool_n": len(pool),
                     "pool_ai_wrong": sum(c["label"] == "ai_wrong" for c in pool),
                     "c3_ideal_acc": float(np.mean(right)) if right else float("nan"),
                     "always_accept_acc": float(np.mean([c["label"] == "ai_correct" for c in pool])) if pool else float("nan")})
    assert pools["M1"] == pools["M2"] == pools["M3"], "the pool must not depend on the method"
    tab = pd.DataFrame(rows)

    elig = tab[tab["g2_pass"]].copy()
    if elig.empty:
        choice, why = None, "no method passes G2 on development data: stop (SPEC v2.0 rule 4)"
    else:
        top = elig["c3_ideal_acc"].max()
        tied = elig[elig["c3_ideal_acc"] >= top - 0.02]
        choice = tied.sort_values("mean_width_h").iloc[0]["method"]
        why = (f"eligible: {', '.join(elig['method'])}; best C3 ideal-reader accuracy {top:.3f}; "
               f"within 0.02: {', '.join(tied['method'])}; narrowest of those: {choice}")
    lines = ["# Uncertainty-method selection (development data only, SPEC v2.0)", "",
             "Fit Jan–Mar, calibrate Apr, evaluate May–Jun (ŷ ≤ 24 h). No Jul–Aug data read (asserted in code).", "",
             f"Point-model hyper-parameters (CV inside Jan–Mar): {best}. Scenario pool: {tab['pool_n'].iloc[0]} planning hours "
             f"({tab['pool_ai_wrong'].iloc[0]} AI-wrong); always-accept accuracy {tab['always_accept_acc'].iloc[0]:.3f}.", "",
             tab.round(3).to_markdown(index=False), "", f"**Choice: {choice}** ({why})."]
    open(os.path.join(ROOT, "reports", "method_selection.md"), "w").write("\n".join(lines) + "\n")
    json.dump({"method": choice, "reason": why}, open(os.path.join(ROOT, "models", "method_choice.json"), "w"))
    print("\n".join(lines))
