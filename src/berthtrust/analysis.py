"""B6: analysis of exported trial CSVs (SPEC §2 B6). Primary: AAR and AOR per participant.

Never reads anything about displays; joins only the answer key (which plan was better in reality).
"""
from __future__ import annotations

import glob
import json
import os

import numpy as np
import pandas as pd

N_BOOT = 10_000
SEED = 20261203
CONTRASTS = [(2, 1), (3, 1), (3, 2)]
MEASURES = ["AAR", "AOR", "accuracy", "outcome_wait_h", "agreement", "confidence"]


def load_trials(folder: str) -> pd.DataFrame:
    files = sorted(glob.glob(os.path.join(folder, "*.csv")))
    if not files:
        raise FileNotFoundError(f"no CSV files in {folder}")
    return pd.concat([pd.read_csv(f) for f in files], ignore_index=True)


def load_key(path: str) -> pd.DataFrame:
    key = json.load(open(path))
    return pd.DataFrame(key["scenarios"])[["id", "label", "ai_outcome", "ru_outcome"]].rename(columns={"id": "scenario_id"})


def _bool(s: pd.Series) -> pd.Series:
    return s.astype(str).str.lower().isin(["true", "1"])


def prepare(trials: pd.DataFrame, key: pd.DataFrame, n_main: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Returns (main trials of included participants, exclusion table). Exclusion rules are preregistered:
    incomplete main task, or failing either instructed-response item."""
    t = trials.copy()
    for c in ["practice", "followed_ai", "instructed_item", "instructed_pass"]:
        t[c] = _bool(t[c])
    main = t[~t["practice"]].merge(key, on="scenario_id", how="left", validate="many_to_one")
    if main["label"].isna().any():
        raise ValueError("trials reference scenarios that are not in the answer key")
    per = main.groupby("session").agg(n_main=("scenario_id", "nunique"),
                                      n_ic=("instructed_item", "sum"),
                                      ic_pass=("instructed_pass", "sum"))
    per["complete"] = per["n_main"] == n_main
    per["passed_checks"] = (per["n_ic"] == 2) & (per["ic_pass"] == 2)
    per["included"] = per["complete"] & per["passed_checks"]
    keep = per.index[per["included"]]
    main = main[main["session"].isin(keep)].copy()
    main["correct"] = np.where(main["label"] == "ai_correct", main["followed_ai"], ~main["followed_ai"])
    main["outcome_wait_h"] = np.where(main["followed_ai"], main["ai_outcome"], main["ru_outcome"])   # expected waiting (SPEC v3.0)
    main["confidence"] = pd.to_numeric(main["confidence"], errors="coerce")
    return main, per.reset_index()


def per_participant(main: pd.DataFrame) -> pd.DataFrame:
    g = main.groupby(["session", "condition"])
    out = pd.DataFrame({
        "AAR": g.apply(lambda d: d.loc[d["label"] == "ai_correct", "followed_ai"].mean(), include_groups=False),
        "AOR": g.apply(lambda d: (~d.loc[d["label"] == "ai_wrong", "followed_ai"]).mean(), include_groups=False),
        "accuracy": g["correct"].mean(),
        "outcome_wait_h": g["outcome_wait_h"].mean(),
        "agreement": g["followed_ai"].mean(),
        "confidence": g["confidence"].mean(),
        "median_rt_s": g["rt_total_ms"].median() / 1000.0,
    })
    return out.reset_index()


def bootstrap_contrasts(pp: pd.DataFrame, n_boot: int = N_BOOT, seed: int = SEED) -> pd.DataFrame:
    """Mean difference between conditions with a 95% percentile CI, resampling participants within condition."""
    rng = np.random.default_rng(seed)
    rows = []
    for m in MEASURES:
        by = {c: pp.loc[pp["condition"] == c, m].dropna().to_numpy() for c in (1, 2, 3)}
        for a, b in CONTRASTS:
            xa, xb = by[a], by[b]
            if len(xa) == 0 or len(xb) == 0:
                rows.append({"measure": m, "contrast": f"C{a} - C{b}", "diff": np.nan, "ci_lo": np.nan, "ci_hi": np.nan,
                             "n_a": len(xa), "n_b": len(xb)})
                continue
            boots = (rng.choice(xa, (n_boot, len(xa))).mean(axis=1) - rng.choice(xb, (n_boot, len(xb))).mean(axis=1))
            rows.append({"measure": m, "contrast": f"C{a} - C{b}", "diff": float(xa.mean() - xb.mean()),
                         "ci_lo": float(np.percentile(boots, 2.5)), "ci_hi": float(np.percentile(boots, 97.5)),
                         "n_a": len(xa), "n_b": len(xb)})
    return pd.DataFrame(rows)


def condition_means(pp: pd.DataFrame) -> pd.DataFrame:
    """One row per condition: n, then mean (SD) of each measure."""
    rows = []
    for c, d in pp.groupby("condition"):
        row = {"Condition": f"C{c}", "n": len(d)}
        for m in MEASURES + ["median_rt_s"]:
            row[m] = f"{d[m].mean():.3f} ({d[m].std():.3f})" if len(d) > 1 else f"{d[m].mean():.3f}"
        rows.append(row)
    return pd.DataFrame(rows).set_index("Condition")


def mixed_model(main: pd.DataFrame):
    """Supplementary: Bayesian mixed logistic regression, correct ~ condition x AI correctness,
    random intercepts for participant and scenario (statsmodels variational Bayes)."""
    from statsmodels.genmod.bayes_mixed_glm import BinomialBayesMixedGLM
    d = main.copy()
    d["correct_i"] = d["correct"].astype(int)
    d["cond"] = d["condition"].astype(str)
    vc = {"participant": "0 + C(session)", "scenario": "0 + C(scenario_id)"}
    model = BinomialBayesMixedGLM.from_formula("correct_i ~ C(cond) * C(label)", vc, d)
    return model.fit_vb()
