"""B2: fit on train (CV inside train), freeze, calibrate on April, score once on May. Gates G2 and G3."""
import json
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
from berthtrust import model as M  # noqa: E402

PROC = os.path.join(ROOT, "data", "processed")
MODELS = os.path.join(ROOT, "models")

if __name__ == "__main__":
    os.makedirs(MODELS, exist_ok=True)
    visits = pd.read_parquet(os.path.join(PROC, "visits.parquet"))
    snaps = pd.read_parquet(os.path.join(PROC, "snapshots.parquet"))

    tv = visits[(visits["split"] == "train") & visits["harbor_entry_ts"].notna()]   # Jan-Apr
    pilot = (tv["arrival_ts"] - tv["harbor_entry_ts"]).dt.total_seconds() / 3600.0
    pilot_offset = float(pilot.median())
    snaps = M.add_physics_eta(snaps, pilot_offset)
    snaps["arrival_month"] = snaps["arrival_ts"].dt.month
    train, calib, test, test_ext = (snaps[snaps["split"] == s].copy() for s in ("train", "calibration", "test", "test_ext"))

    model, best, cv = M.select_and_fit(train)
    q_lo_m, q_hi_m = M.fit_spread(train, best)
    model.save_model(os.path.join(MODELS, "arrival_xgb.json"))
    q_lo_m.save_model(os.path.join(MODELS, "spread_q10.json"))
    q_hi_m.save_model(os.path.join(MODELS, "spread_q90.json"))
    method = json.load(open(os.path.join(MODELS, "method_choice.json")))["method"]   # chosen on development data
    cal = M.calibrate(method, model, q_lo_m, q_hi_m, calib)   # calibration months: used once, after freezing
    cal["pilot_offset_h"] = pilot_offset
    cal["params"] = best
    M.save_calibration(cal, os.path.join(MODELS, "conformal_calibration.json"))

    iv = M.intervals(model, q_lo_m, q_hi_m, cal, test)  # test months (Jul-Aug): scored once
    iv = iv.merge(test[["visit_id", "t", "physics_eta", "length_m", "dist_nm", "sog_mean_1h"]], on=["visit_id", "t"])
    iv_ext = M.intervals(model, q_lo_m, q_hi_m, cal, test_ext).merge(
        test_ext[["visit_id", "t", "physics_eta", "length_m", "dist_nm", "sog_mean_1h"]], on=["visit_id", "t"])
    # scenario window Jul-Oct (SPEC v3.1); the G2 gate below is still computed on Jul-Aug only
    pd.concat([iv.assign(split="test"), iv_ext.assign(split="test_ext")]).to_parquet(
        os.path.join(PROC, "test_intervals.parquet"), index=False)
    median_y = float(train["y_hours"].median())

    def mae(col):
        return lambda d: float(np.mean(np.abs(d[col] - d["y_hours"]))) if col != "median" else float(np.mean(np.abs(median_y - d["y_hours"])))

    lines = ["# Arrival model report (B2, gates G2 and G3)", "",
             f"Train snapshots {len(train):,} ({train['visit_id'].nunique()} visits); calibration {len(calib):,} "
             f"({calib['visit_id'].nunique()}); test {len(test):,} ({test['visit_id'].nunique()}).", "",
             f"Pilotage offset (median harbour entry → berth arrival, train visits, n = {len(pilot)}): {pilot_offset:.2f} h.",
             f"Chosen hyper-parameters (time-ordered CV inside Jan–Apr): {best}.", "",
             "## Point accuracy on the test months (G3: reported, no pass/fail)", "",
             "Separate CIs per method are shown below; whether one method beats the other is judged by the paired comparison after the table.", "",
             "MAE in hours; 95% CIs resample whole visits.", "",
             "| Subset | Snapshots | XGBoost | Physics ETA | Train median |", "|---|---|---|---|---|"]
    for name, sub in (("All test snapshots (0–72 h)", iv), ("Scenario-relevant (ŷ ≤ 24 h)", iv[iv["yhat"] <= 24])):
        cells = []
        for col in ("yhat", "physics_eta", "median"):
            est = mae(col)(sub)
            lo, hi = M.visit_bootstrap(sub, mae(col), n_boot=1000)
            cells.append(f"{est:.2f} [{lo:.2f}, {hi:.2f}]")
        lines.append(f"| {name} | {len(sub):,} | " + " | ".join(cells) + " |")

    groups = "; ".join(f"{k}: n={g['n']:,}, [{g['z_lo']:+.3f}, {g['z_hi']:+.3f}]" for k, g in cal["groups"].items())
    # Paired comparison (same snapshots): physics MAE minus model MAE, with a visit-level bootstrap CI.
    # Overlapping separate CIs do NOT show "no difference" for paired errors; this is the correct test.
    paired = lambda d: float((d["physics_eta"] - d["y_hours"]).abs().mean() - (d["yhat"] - d["y_hours"]).abs().mean())  # noqa: E731
    lines += ["", "**Paired comparison** (same predictions; physics MAE minus model MAE; 95% CI resamples whole visits):", ""]
    for name, sub in (("Test, Jul–Aug (ŷ ≤ 24 h)", iv[iv["yhat"] <= 24]), ("Second test, Sep–Oct (ŷ ≤ 24 h)", iv_ext[iv_ext["yhat"] <= 24])):
        lo_p, hi_p = M.visit_bootstrap(sub, paired, n_boot=1000)
        lines.append(f"- {name}: the model is better by **{paired(sub):.2f} h** [95% CI {lo_p:.2f}, {hi_p:.2f}]"
                     + (" — the interval excludes zero." if lo_p > 0 or hi_p < 0 else " — the interval includes zero."))
    lines += ["", "## 80% conformal intervals on the test months (G2)", "",
              f"Method **{method}** (chosen on development data, `reports/method_selection.md`). Spread = q0.90 − q0.10 from "
              f"two XGBoost quantile models (train only, floor {M.SPREAD_FLOOR_H} h). Calibration score quantiles by group: {groups}.", "",
              "| Horizon bin (by ŷ) | Test snapshots | Coverage [95% CI] | Mean width (h) | Width 10th–90th pct (h) | Bin rule [0.70, 0.90] |",
              "|---|---|---|---|---|---|"]
    rel = iv[iv["yhat"] <= 24]
    g2 = True
    for lab in M.BIN_LABELS:
        sub = iv[iv["bin"] == lab]
        if len(sub) == 0:
            continue
        cov = float(sub["covered"].mean())
        lo, hi = M.visit_bootstrap(sub, lambda d: float(d["covered"].mean()), n_boot=1000)
        w = sub["hi"] - sub["lo"]
        used = lab != "24-72h"
        ok = 0.70 <= cov <= 0.90
        if used:
            g2 &= ok
        lines.append(f"| {lab}{'' if used else ' (not used in scenarios)'} | {len(sub):,} | {cov:.3f} [{lo:.3f}, {hi:.3f}] | "
                     f"{w.mean():.2f} | {w.quantile(.1):.1f}–{w.quantile(.9):.1f} | {'pass' if ok else 'FAIL'}{'' if used else ' (info)'} |")
    cov_rel = float(rel["covered"].mean())
    lo, hi = M.visit_bootstrap(rel, lambda d: float(d["covered"].mean()), n_boot=1000)
    overall_ok = 0.75 <= cov_rel <= 0.85
    g2 &= overall_ok
    lines += ["", f"Overall coverage for ŷ ≤ 24 h: **{cov_rel:.3f}** [95% CI {lo:.3f}, {hi:.3f}] (rule [0.75, 0.85]: "
              f"{'pass' if overall_ok else 'FAIL'}).", "", f"**G2: {'PASS' if g2 else 'FAIL'}**", "",
              "## Cross-validation inside the train months", "", cv.round(3).to_markdown(index=False)]
    g2e = M.g2_check(iv_ext)
    lo_e, hi_e = M.visit_bootstrap(iv_ext[iv_ext["yhat"] <= 24], lambda d: float(d["covered"].mean()), n_boot=1000)
    lines += ["", "## Second held-out check: Sep–Oct 2024 (SPEC v3.1; same models and calibration)", "",
              f"Coverage for ŷ ≤ 24 h: **{g2e['overall']:.3f}** [95% CI {lo_e:.3f}, {hi_e:.3f}]; by horizon: "
              + ", ".join(f"{k} {v:.3f}" for k, v in g2e["per_bin"].items())
              + f"; mean width {g2e['mean_width']:.1f} h. G2 rules on Sep–Oct: **{'PASS' if g2e['pass'] else 'FAIL'}**."]
    open(os.path.join(ROOT, "reports", "arrival_model.md"), "w").write("\n".join(lines) + "\n")
    json.dump({"G2": bool(g2), "coverage_le24": cov_rel, "method": method, "G2_sep_oct": bool(g2e["pass"]),
               "coverage_le24_sep_oct": g2e["overall"]}, open(os.path.join(MODELS, "gates_model.json"), "w"))
    print("\n".join(lines))
