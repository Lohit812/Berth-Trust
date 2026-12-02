"""B1: visits and snapshots for 2024-01-01..2024-10-31; writes data/processed/ and reports/data_report.md (G1)."""
import glob
import json
import os
import sys

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
from berthtrust import events as E  # noqa: E402

OUT = os.path.join(ROOT, "data", "processed")
EXPECTED_DAYS = pd.date_range("2024-01-01", "2024-10-31").strftime("%Y-%m-%d").tolist()

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    have = sorted(os.path.basename(f)[:10] for f in glob.glob(os.path.join(ROOT, "data/interim/clip/*.parquet")))
    missing = sorted(set(EXPECTED_DAYS) - set(have))
    df = E.tag_zones(E.load_ais(os.path.join(ROOT, "data/interim/clip")))
    visits = E.detect_visits(df)
    entry = E.harbor_entry_times(df, visits)
    visits = visits.merge(entry.rename_axis("visit_id").reset_index(), on="visit_id", how="left")
    visits["split"] = E.split_of(visits["arrival_ts"])
    snaps = E.build_snapshots(df, visits)
    snaps = snaps.merge(visits[["visit_id", "split", "arrival_ts"]], on="visit_id")
    visits.to_parquet(os.path.join(OUT, "visits.parquet"), index=False)
    snaps.to_parquet(os.path.join(OUT, "snapshots.parquet"), index=False)

    vc = visits["split"].value_counts()
    sc = snaps["split"].value_counts()
    g1 = len(visits) >= 300 and vc.get("test", 0) >= 60
    lines = ["# Data report (B1, gate G1)", "",
             f"AIS days expected: {len(EXPECTED_DAYS)}; clipped and MD5-verified: {len(have)}; missing: {len(missing)}"
             + (f" ({', '.join(missing)})" if missing else ""), "",
             f"AIS points (cargo types 70-79, within 300 nm): {len(df):,}; distinct MMSI: {df['mmsi'].nunique():,}", "",
             "| Split | Months | Visits | Visits with ≥1 snapshot | Snapshots |", "|---|---|---|---|---|"]
    for sp, months in (("train", "Jan–Apr"), ("calibration", "May–Jun"), ("test", "Jul–Aug"), ("test_ext", "Sep–Oct")):
        nv = int(vc.get(sp, 0))
        nvs = int(snaps.loc[snaps["split"] == sp, "visit_id"].nunique())
        lines.append(f"| {sp} | {months} | {nv} | {nvs} | {int(sc.get(sp, 0)):,} |")
    lines += ["", f"Visits by terminal: " + ", ".join(f"{k} {v}" for k, v in visits["terminal_id"].value_counts().items()), "",
              f"Visits with an observed harbour entry: {visits['harbor_entry_ts'].notna().sum()} of {len(visits)}", "",
              f"**G1 (≥ 300 visits overall and ≥ 60 in the test months, Jul–Aug): {'PASS' if g1 else 'FAIL'}**"]
    open(os.path.join(ROOT, "reports", "data_report.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    sys.exit(0 if g1 else 1)
