"""G7: run the analysis pipeline on SIMULATED participants with known AAR/AOR and check recovery.

These are not people. Nothing produced here is a finding; it only shows that the code measures what it says.
"""
import json
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
from berthtrust import analysis as A  # noqa: E402

TRUTH = {1: {"AAR": 0.90, "AOR": 0.20}, 2: {"AAR": 0.85, "AOR": 0.35}, 3: {"AAR": 0.80, "AOR": 0.50}}
N_PER_COND = 3000
TOL = 0.03


def simulate(key: pd.DataFrame, n_per_cond: int, seed: int = 1) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows = []
    for c, p in TRUTH.items():
        for k in range(n_per_cond):
            session = f"sim{c}_{k}"
            ic = rng.choice(len(key), 2, replace=False)
            for j, sc in enumerate(key.itertuples()):
                follow = rng.random() < (p["AAR"] if sc.label == "ai_correct" else 1 - p["AOR"])
                rows.append({"session": session, "pid": "", "condition": c, "version": "sim", "trial_index": j,
                             "scenario_id": sc.scenario_id, "practice": False, "ai_label": "A", "ai_position": "left",
                             "choice": "A" if follow else "B", "followed_ai": follow,
                             "confidence": "" if j in ic else int(rng.integers(1, 8)), "instructed_item": j in ic,
                             "instructed_pass": (True if j in ic else ""), "rt_choice_ms": 20000, "rt_total_ms": 25000})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    key = A.load_key(os.path.join(ROOT, "analysis", "answer_key.json"))
    trials = simulate(key, N_PER_COND)
    main, excl = A.prepare(trials, key, n_main=len(key))
    pp = A.per_participant(main)
    rec = pp.groupby("condition")[["AAR", "AOR"]].mean()
    ok = True
    lines = ["# G7: analysis pipeline validation on simulated agents", "",
             "**SIMULATED DATA. These are not people and nothing here is a finding.** The check is whether the",
             f"pipeline recovers the reliance rates the agents were given ({N_PER_COND} agents per condition,",
             f"tolerance ±{TOL}).", "", "| Condition | Measure | True | Recovered | Within tolerance |", "|---|---|---|---|---|"]
    for c in (1, 2, 3):
        for m in ("AAR", "AOR"):
            within = abs(rec.loc[c, m] - TRUTH[c][m]) <= TOL
            ok &= bool(within)
            lines.append(f"| C{c} | {m} | {TRUTH[c][m]:.2f} | {rec.loc[c, m]:.3f} | {'yes' if within else 'NO'} |")
    con = A.bootstrap_contrasts(pp, n_boot=2000)
    lines += ["", "Contrast recovery (true difference vs estimate, 95% bootstrap CI):", "",
              "| Measure | Contrast | True | Estimate | 95% CI |", "|---|---|---|---|---|"]
    for r in con[con["measure"].isin(["AAR", "AOR"])].itertuples():
        a, b = int(r.contrast[1]), int(r.contrast[-1])
        true = TRUTH[a][r.measure] - TRUTH[b][r.measure]
        lines.append(f"| {r.measure} | {r.contrast} | {true:+.2f} | {r.diff:+.3f} | [{r.ci_lo:+.3f}, {r.ci_hi:+.3f}] |")
    # exclusion logic check: one simulated participant fails an instructed item, one is incomplete
    bad = simulate(key, 2, seed=9)
    s0 = bad["session"].iloc[0]
    bad.loc[(bad["session"] == s0) & (bad["instructed_item"]), "instructed_pass"] = False
    s1 = bad["session"].unique()[1]
    bad = bad.drop(bad[(bad["session"] == s1)].index[:3])
    _, ex = A.prepare(bad, key, n_main=len(key))
    excl_ok = (not ex.set_index("session").loc[s0, "included"]) and (not ex.set_index("session").loc[s1, "included"]) \
        and ex["included"].sum() == len(ex) - 2
    ok &= bool(excl_ok)
    lines += ["", f"Exclusion rules (failed instructed item; incomplete) applied correctly: **{'yes' if excl_ok else 'NO'}**",
              "", f"**G7: {'PASS' if ok else 'FAIL'}**"]
    os.makedirs(os.path.join(ROOT, "reports"), exist_ok=True)
    open(os.path.join(ROOT, "reports", "g7_analysis_validation.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    sys.exit(0 if ok else 1)
