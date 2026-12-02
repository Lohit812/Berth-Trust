"""SPEC §2 B1: snapshot features use only AIS points at or before the snapshot time.
Scrambling every point after t must leave the features unchanged."""
import os

import numpy as np
import pandas as pd
import pytest

from berthtrust import events as E

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SNAPS = os.path.join(ROOT, "data", "processed", "snapshots.parquet")


CLIP = os.path.join(ROOT, "data", "interim", "clip")


@pytest.mark.skipif(not (os.path.exists(SNAPS) and os.path.isdir(CLIP) and os.listdir(CLIP)),
                    reason="needs the clipped AIS days: run `make data` and `make build` first")
def test_future_points_do_not_change_features():
    snaps = pd.read_parquet(SNAPS).sample(150, random_state=0)
    clip = os.path.join(ROOT, "data", "interim", "clip")
    days = sorted({d.strftime("%Y-%m-%d") for t in snaps["t"] for d in (t - pd.Timedelta(days=1), t, t + pd.Timedelta(days=1))})
    df = E.tag_zones(E.load_ais(clip, start=days[0], end=days[-1]))
    df = df[df["mmsi"].isin(snaps["mmsi"].unique())]
    rng = np.random.default_rng(0)
    cols = ["dist_nm", "sog_last", "sog_mean_1h", "head_align", "lat", "lon", "draft"]
    checked = 0
    for s in snaps.itertuples():
        g = df[df["mmsi"] == s.mmsi].reset_index(drop=True)
        f_true = E.snapshot_features(g, s.t)
        if f_true is None:
            continue
        g2 = g.copy()
        fut = g2["ts"] > s.t
        for c in ["sog", "cog", "lat", "lon", "draft", "dist_nm"]:
            g2.loc[fut, c] = rng.uniform(0, 400, fut.sum())
        g2.loc[fut, "in_harbor"] = rng.random(fut.sum()) < 0.5
        f_scr = E.snapshot_features(g2, s.t)
        for c in cols:
            a, b = f_true[c], f_scr[c]
            assert (np.isnan(a) and np.isnan(b)) or a == b, (s.visit_id, s.t, c)
        assert f_true["dist_nm"] == pytest.approx(s.dist_nm)
        checked += 1
    assert checked >= 100
