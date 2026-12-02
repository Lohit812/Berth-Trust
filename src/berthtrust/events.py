"""B1: terminal arrivals (visits) and hourly prediction snapshots from clipped AIS.

SPEC.md §2 B1 defines every rule used here. Functions take the full AIS frame but the
snapshot features read only points at or before the snapshot time (tested in tests/test_leakage.py).
"""
from __future__ import annotations

import glob
import json
import os

import numpy as np
import pandas as pd
import shapely

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GEOFENCES = os.path.join(ROOT, "geofences", "v0.4.0-enc.geojson")
AMB_LAT, AMB_LON = 40.45, -73.83

MIN_LENGTH_M = 150.0
STOP_SOG_KN = 1.0
MIN_STOP_MIN = 30.0
MAX_GAP_IN_STOP_MIN = 10.0     # consecutive points further apart than this break a stationary run
VISIT_SEPARATION_H = 12.0
CALL_WINDOW_H = 72.0
MAX_STALENESS_MIN = 30.0


def load_geofences():
    g = json.load(open(GEOFENCES))
    berths, harbor = [], None
    for f in g["features"]:
        p = f["properties"]
        geom = shapely.geometry.shape(f["geometry"])
        if p["zone_type"] == "terminal_berth":
            berths.append((p["name"], p["terminal_id"], geom))
        elif p["zone_type"] == "harbor":
            harbor = geom
    return berths, harbor


def load_ais(clip_dir: str, start: str | None = None, end: str | None = None) -> pd.DataFrame:
    files = sorted(glob.glob(os.path.join(clip_dir, "*.parquet")))
    if start:
        files = [f for f in files if os.path.basename(f)[:10] >= start]
    if end:
        files = [f for f in files if os.path.basename(f)[:10] <= end]
    cols = ["mmsi", "base_date_time", "sog", "cog", "heading", "length", "draft", "lat", "lon", "dist_nm"]
    df = pd.concat([pd.read_parquet(f, columns=cols) for f in files], ignore_index=True)
    df = df.rename(columns={"base_date_time": "ts"})
    df["ts"] = pd.to_datetime(df["ts"])
    for c in ["sog", "cog", "heading", "length", "draft", "lat", "lon", "dist_nm"]:
        df[c] = pd.to_numeric(df[c], errors="coerce").astype("float64")
    df = df.drop_duplicates(["mmsi", "ts"]).sort_values(["mmsi", "ts"]).reset_index(drop=True)
    return df


def tag_zones(df: pd.DataFrame) -> pd.DataFrame:
    """Adds in_harbor (bool), berth_name / terminal_id (str or None)."""
    berths, harbor = load_geofences()
    x, y = df["lon"].to_numpy(), df["lat"].to_numpy()
    df = df.copy()
    df["in_harbor"] = shapely.contains_xy(harbor, x, y)
    df["berth_name"] = None
    df["terminal_id"] = None
    cand = np.flatnonzero(df["in_harbor"].to_numpy())
    for name, term, geom in berths:
        inside = shapely.contains_xy(geom, x[cand], y[cand])
        idx = df.index[cand[inside]]
        df.loc[idx, "berth_name"] = name
        df.loc[idx, "terminal_id"] = term
    return df


def ship_lengths(df: pd.DataFrame) -> pd.Series:
    """One length per MMSI: the most common non-null reported length (median as tie-break)."""
    s = df.dropna(subset=["length"])
    s = s[s["length"] > 0]
    return s.groupby("mmsi")["length"].agg(lambda v: v.mode().median())


def detect_visits(df: pd.DataFrame) -> pd.DataFrame:
    """Visits (SPEC v1.1 §2 B1): first point of >= 30 min stationary (SOG <= 1 kn) inside a terminal berth
    polygon, for ships >= 150 m; >= 12 h after the end of the ship's previous stationary berth stay; and the
    ship was observed outside the harbour polygon within the 72 h before arrival (an observed arrival from sea)."""
    lengths = ship_lengths(df)
    rows = []
    for mmsi, g in df[df["mmsi"].isin(lengths[lengths >= MIN_LENGTH_M].index)].groupby("mmsi", sort=False):
        ts = g["ts"].to_numpy()
        stop = (g["berth_name"].notna() & (g["sog"] <= STOP_SOG_KN)).to_numpy(dtype=bool, na_value=False)
        outside_ts = ts[~g["in_harbor"].to_numpy(dtype=bool)]
        names = g["berth_name"].to_numpy()
        terms = g["terminal_id"].to_numpy()
        gaps_min = np.diff(ts).astype("timedelta64[s]").astype(float) / 60.0
        last_stop_end = None
        i, n = 0, len(g)
        while i < n:
            if not stop[i]:
                i += 1
                continue
            j = i
            while j + 1 < n and stop[j + 1] and gaps_min[j] <= MAX_GAP_IN_STOP_MIN:
                j += 1
            dur_min = (ts[j] - ts[i]).astype("timedelta64[s]").astype(float) / 60.0
            if dur_min >= MIN_STOP_MIN:
                separated = (last_stop_end is None or
                             (ts[i] - last_stop_end).astype("timedelta64[s]").astype(float) / 3600.0
                             >= VISIT_SEPARATION_H)
                lo = ts[i] - np.timedelta64(int(CALL_WINDOW_H * 3600), "s")
                from_sea = bool(((outside_ts >= lo) & (outside_ts < ts[i])).any())
                if separated and from_sea:
                    rows.append({"mmsi": int(mmsi), "arrival_ts": pd.Timestamp(ts[i]),
                                 "berth_name": names[i], "terminal_id": terms[i],
                                 "length_m": float(lengths[mmsi])})
            last_stop_end = ts[j]          # any stationary berth run, however short, ends a stay
            i = j + 1
    v = pd.DataFrame(rows).sort_values("arrival_ts").reset_index(drop=True)
    v.insert(0, "visit_id", [f"V{k:05d}" for k in range(len(v))])
    return v


def harbor_entry_times(df: pd.DataFrame, visits: pd.DataFrame) -> pd.Series:
    """For each visit: the first point of the uninterrupted inside-harbour stretch that ends at arrival.
    NaT when the ship was never seen outside the harbour in the 72 h before arrival."""
    out = {}
    by = {m: g for m, g in df.groupby("mmsi", sort=False)}
    for v in visits.itertuples():
        g = by[v.mmsi]
        g = g[(g["ts"] <= v.arrival_ts) & (g["ts"] >= v.arrival_ts - pd.Timedelta(hours=CALL_WINDOW_H))]
        outside = np.flatnonzero(~g["in_harbor"].to_numpy())
        if len(outside) == 0 or outside[-1] == len(g) - 1:
            out[v.visit_id] = pd.NaT
            continue
        out[v.visit_id] = g["ts"].iloc[outside[-1] + 1]
    return pd.Series(out, name="harbor_entry_ts")


def _bearing_deg(lat, lon, lat2=AMB_LAT, lon2=AMB_LON):
    p1, p2 = np.radians(lat), np.radians(lat2)
    dl = np.radians(lon2 - lon)
    x = np.sin(dl) * np.cos(p2)
    y = np.cos(p1) * np.sin(p2) - np.sin(p1) * np.cos(p2) * np.cos(dl)
    return (np.degrees(np.arctan2(x, y)) + 360) % 360


def snapshot_features(g: pd.DataFrame, t: pd.Timestamp) -> dict | None:
    """Features for one ship at snapshot time t, from its AIS points g (any span; only ts <= t is read).
    Returns None when the snapshot is ineligible (stale, or ship inside the harbour)."""
    past = g[g["ts"] <= t]
    if past.empty:
        return None
    last = past.iloc[-1]
    stale_min = (t - last["ts"]).total_seconds() / 60.0
    if stale_min > MAX_STALENESS_MIN or bool(last["in_harbor"]):
        return None
    hour = past[past["ts"] > t - pd.Timedelta(hours=1)]
    cog = float(last["cog"]) if pd.notna(last["cog"]) and last["cog"] < 360 else np.nan
    brg = float(_bearing_deg(last["lat"], last["lon"]))
    draft = past["draft"].dropna()
    return {
        "dist_nm": float(last["dist_nm"]),
        "sog_last": float(last["sog"]),
        "sog_mean_1h": float(hour["sog"].mean()),
        "head_align": float(np.cos(np.radians(cog - brg))) if not np.isnan(cog) else np.nan,
        "lat": float(last["lat"]),
        "lon": float(last["lon"]),
        "draft": float(draft.iloc[-1]) if len(draft) else np.nan,
        "staleness_min": stale_min,
        "n_points_1h": int(len(hour)),
    }


def build_snapshots(df: pd.DataFrame, visits: pd.DataFrame) -> pd.DataFrame:
    rows = []
    by = {m: g.reset_index(drop=True) for m, g in df.groupby("mmsi", sort=False)}
    for v in visits.itertuples():
        g = by[v.mmsi]
        g = g[(g["ts"] <= v.arrival_ts) & (g["ts"] >= v.arrival_ts - pd.Timedelta(hours=CALL_WINDOW_H + 1))]
        first_hour = (v.arrival_ts - pd.Timedelta(hours=CALL_WINDOW_H)).ceil("h")
        for t in pd.date_range(first_hour, v.arrival_ts, freq="h", inclusive="left"):
            f = snapshot_features(g, t)
            if f is None:
                continue
            f.update({"visit_id": v.visit_id, "mmsi": v.mmsi, "t": t, "length_m": v.length_m,
                      "hour": t.hour, "dow": t.dayofweek,
                      "y_hours": (v.arrival_ts - t).total_seconds() / 3600.0})
            rows.append(f)
    s = pd.DataFrame(rows)
    return s[["visit_id", "mmsi", "t", "y_hours", "dist_nm", "sog_last", "sog_mean_1h", "head_align",
              "lat", "lon", "length_m", "draft", "hour", "dow", "staleness_min", "n_points_1h"]]


def split_of(ts: pd.Series) -> pd.Series:
    """SPEC v3.1 §2 B1: train = Jan-Apr, calibration = May-Jun, test = Jul-Aug, test_ext = Sep-Oct (scenarios + a
    second G2 check only).
    Applied to the visit's arrival time, so all snapshots of one visit stay in one set."""
    m = ts.dt.month
    return pd.Series(np.select([m <= 4, (m == 5) | (m == 6), (m == 7) | (m == 8), (m == 9) | (m == 10)],
                               ["train", "calibration", "test", "test_ext"], "outside"),
                     index=ts.index)
