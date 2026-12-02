"""B2: arrival-time model, baselines and split-conformal intervals (SPEC §2 B2).

Order of use is fixed: fit on train (hyper-parameters by time-ordered CV inside train) -> freeze ->
calibrate once on the calibration month -> score once on the test month.
"""
from __future__ import annotations

import itertools
import json
import math

import numpy as np
import pandas as pd
import xgboost as xgb

FEATURES = ["dist_nm", "sog_last", "sog_mean_1h", "head_align", "lat", "lon", "length_m", "draft",
            "hour", "dow", "physics_eta"]
BINS = [(0.0, 6.0), (6.0, 12.0), (12.0, 24.0), (24.0, 72.0)]
BIN_LABELS = ["0-6h", "6-12h", "12-24h", "24-72h"]
ALPHA = 0.20                      # 80% intervals
MIN_SPEED_KN = 6.0
SEED = 20261203
GRID = {"max_depth": [3, 5], "n_estimators": [200, 400], "min_child_weight": [5, 20]}


def add_physics_eta(s: pd.DataFrame, pilot_offset_h: float) -> pd.DataFrame:
    s = s.copy()
    s["physics_eta"] = s["dist_nm"] / np.maximum(s["sog_mean_1h"].fillna(s["sog_last"]), MIN_SPEED_KN) + pilot_offset_h
    return s


def bin_of(yhat: np.ndarray) -> np.ndarray:
    out = np.full(len(yhat), len(BINS) - 1)
    for k, (lo, hi) in enumerate(BINS[:-1]):
        out[(yhat >= lo) & (yhat < hi)] = k
    out[yhat < 0] = 0
    return out


def _fit(X, y, params):
    m = xgb.XGBRegressor(objective="reg:absoluteerror", learning_rate=0.05, subsample=0.8,
                         colsample_bytree=0.8, random_state=SEED, n_jobs=2, **params)
    m.fit(X, y)
    return m


def select_and_fit(train: pd.DataFrame) -> tuple[xgb.XGBRegressor, dict, pd.DataFrame]:
    """Time-ordered CV inside the train months only: for each month after the first, fit on all earlier
    months and validate on that month (Jan-Mar: 2 folds; Jan-Apr: 3 folds)."""
    month = train["arrival_month"]
    months = sorted(month.unique())
    folds = [(month < m, month == m) for m in months[1:]]
    rows = []
    for vals in itertools.product(*GRID.values()):
        params = dict(zip(GRID.keys(), vals))
        maes = []
        for tr, va in folds:
            m = _fit(train.loc[tr, FEATURES], train.loc[tr, "y_hours"], params)
            maes.append(float(np.mean(np.abs(m.predict(train.loc[va, FEATURES]) - train.loc[va, "y_hours"]))))
        rows.append({**params, **{f"cv_mae_m{m}": v for m, v in zip(months[1:], maes)}, "cv_mae_mean": float(np.mean(maes))})
    cv = pd.DataFrame(rows).sort_values("cv_mae_mean").reset_index(drop=True)
    best = {k: int(cv.loc[0, k]) for k in GRID}
    return _fit(train[FEATURES], train["y_hours"], best), best, cv


SPREAD_FLOOR_H = 0.5


def fit_spread(train: pd.DataFrame, params: dict) -> tuple[xgb.XGBRegressor, xgb.XGBRegressor]:
    """Quantile models (q0.10, q0.90) on train only, with the point model's hyper-parameters (no extra tuning).
    Their difference is the ship-specific spread used to normalise residuals (SPEC v1.4)."""
    out = []
    for q in (0.10, 0.90):
        m = xgb.XGBRegressor(objective="reg:quantileerror", quantile_alpha=q, learning_rate=0.05, subsample=0.8,
                             colsample_bytree=0.8, random_state=SEED, n_jobs=2, **params)
        m.fit(train[FEATURES], train["y_hours"])
        out.append(m)
    return out[0], out[1]


def spread(q_lo_model, q_hi_model, s: pd.DataFrame) -> np.ndarray:
    return np.maximum(q_hi_model.predict(s[FEATURES]) - q_lo_model.predict(s[FEATURES]), SPREAD_FLOOR_H)


def conformal_quantiles(scores: np.ndarray, alpha: float = ALPHA) -> tuple[float, float]:
    """Split conformal on signed (normalised) scores, equal-tailed, finite-sample corrected."""
    r = np.sort(scores)
    n = len(r)
    k_lo = math.floor((n + 1) * (alpha / 2))
    k_hi = math.ceil((n + 1) * (1 - alpha / 2))
    if k_lo < 1 or k_hi > n:
        raise ValueError(f"too few calibration scores ({n}) for alpha={alpha}")
    return float(r[k_lo - 1]), float(r[k_hi - 1])


METHODS = ("M1", "M2", "M3")      # bin-wise; normalised pooled; normalised by bin (SPEC v2.0)
MIN_GROUP_N = 50


def _group(method: str, bin_label: str) -> str:
    return "all" if method == "M2" else bin_label


def _scale(method: str, sig: np.ndarray) -> np.ndarray:
    return np.ones_like(sig) if method == "M1" else sig


def calibrate(method: str, model, q_lo_model, q_hi_model, calib: pd.DataFrame) -> dict:
    """Split conformal on the calibration set for one candidate method. Scores = (y - yhat) / scale, where
    scale = 1 (M1) or the ship-specific spread (M2, M3); quantiles pooled (M2) or per horizon bin (M1, M3)."""
    if method not in METHODS:
        raise ValueError(method)
    yhat = model.predict(calib[FEATURES])
    sig = spread(q_lo_model, q_hi_model, calib)
    scores = (calib["y_hours"].to_numpy() - yhat) / _scale(method, sig)
    labs = np.array([BIN_LABELS[k] for k in bin_of(yhat)])
    keys = np.array([_group(method, l) for l in labs])
    groups = {}
    for g in sorted(set(keys)):
        sc = scores[keys == g]
        if len(sc) < MIN_GROUP_N:
            raise ValueError(f"{method}: calibration group {g} has only {len(sc)} scores")
        lo, hi = conformal_quantiles(sc)
        groups[g] = {"n": int(len(sc)), "z_lo": lo, "z_hi": hi, "scores": sc.tolist()}
    return {"alpha": ALPHA, "method": method, "groups": groups}


def intervals(model, q_lo_model, q_hi_model, cal: dict, s: pd.DataFrame) -> pd.DataFrame:
    m = cal["method"]
    yhat = model.predict(s[FEATURES])
    sig = spread(q_lo_model, q_hi_model, s)
    scale = _scale(m, sig)
    labs = [BIN_LABELS[k] for k in bin_of(yhat)]
    keys = [_group(m, l) for l in labs]
    z_lo = np.array([cal["groups"][k]["z_lo"] for k in keys])
    z_hi = np.array([cal["groups"][k]["z_hi"] for k in keys])
    out = s[["visit_id", "mmsi", "t", "y_hours"]].copy()
    out["yhat"] = yhat
    out["spread"] = sig
    out["scale"] = scale
    out["bin"] = labs
    out["group"] = keys
    out["lo"] = np.maximum(yhat + z_lo * scale, 0.0)      # an arrival cannot precede the snapshot
    out["hi"] = yhat + z_hi * scale
    out["covered"] = (out["y_hours"] >= out["lo"]) & (out["y_hours"] <= out["hi"])
    return out


def g2_check(iv: pd.DataFrame) -> dict:
    """SPEC G2 rules on intervals with yhat <= 24 h: overall in [0.75, 0.85], each used bin in [0.70, 0.90]."""
    rel = iv[iv["yhat"] <= 24]
    per_bin = {lab: float(rel.loc[rel["bin"] == lab, "covered"].mean()) for lab in BIN_LABELS[:3]
               if (rel["bin"] == lab).any()}
    overall = float(rel["covered"].mean())
    ok = 0.75 <= overall <= 0.85 and all(0.70 <= v <= 0.90 for v in per_bin.values())
    return {"overall": overall, "per_bin": per_bin, "mean_width": float((rel["hi"] - rel["lo"]).mean()), "pass": ok}


def visit_bootstrap(df: pd.DataFrame, stat, n_boot: int = 2000, seed: int = SEED) -> tuple[float, float]:
    """95% CI of stat(df) resampling whole visits (snapshots of one visit are not independent)."""
    rng = np.random.default_rng(seed)
    groups = [g for _, g in df.groupby("visit_id")]
    vals = []
    for _ in range(n_boot):
        pick = rng.integers(0, len(groups), len(groups))
        vals.append(stat(pd.concat([groups[i] for i in pick])))
    return float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))


def save_calibration(cal: dict, path: str) -> None:
    json.dump(cal, open(path, "w"))
