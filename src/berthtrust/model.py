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
    """Time-ordered CV inside the train months only: fit Jan -> validate Feb; fit Jan-Feb -> validate Mar."""
    month = train["arrival_month"]
    folds = [(month <= 1, month == 2), (month <= 2, month == 3)]
    rows = []
    for vals in itertools.product(*GRID.values()):
        params = dict(zip(GRID.keys(), vals))
        maes = []
        for tr, va in folds:
            m = _fit(train.loc[tr, FEATURES], train.loc[tr, "y_hours"], params)
            maes.append(float(np.mean(np.abs(m.predict(train.loc[va, FEATURES]) - train.loc[va, "y_hours"]))))
        rows.append({**params, "cv_mae_feb": maes[0], "cv_mae_mar": maes[1], "cv_mae_mean": float(np.mean(maes))})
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


def calibrate(model, q_lo_model, q_hi_model, calib: pd.DataFrame) -> dict:
    """Normalised split conformal: z = (y - yhat) / spread on the calibration month, used once."""
    yhat = model.predict(calib[FEATURES])
    z = (calib["y_hours"].to_numpy() - yhat) / spread(q_lo_model, q_hi_model, calib)
    z_lo, z_hi = conformal_quantiles(z)
    return {"alpha": ALPHA, "method": "normalised split conformal", "n": int(len(z)),
            "z_lo": z_lo, "z_hi": z_hi, "z": z.tolist()}


def intervals(model, q_lo_model, q_hi_model, cal: dict, s: pd.DataFrame) -> pd.DataFrame:
    yhat = model.predict(s[FEATURES])
    sig = spread(q_lo_model, q_hi_model, s)
    out = s[["visit_id", "mmsi", "t", "y_hours"]].copy()
    out["yhat"] = yhat
    out["spread"] = sig
    out["bin"] = [BIN_LABELS[k] for k in bin_of(yhat)]
    out["lo"] = np.maximum(yhat + cal["z_lo"] * sig, 0.0)      # an arrival cannot precede the snapshot
    out["hi"] = yhat + cal["z_hi"] * sig
    out["covered"] = (out["y_hours"] >= out["lo"]) & (out["y_hours"] <= out["hi"])
    return out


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
