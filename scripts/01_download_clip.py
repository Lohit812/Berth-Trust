"""Download MarineCadastre 2024 daily AIS GeoParquet, verify MD5, clip to cargo ships within
300 nm of the Ambrose entrance, downsample offshore points, delete the raw file.

Boundaries: raw files are never kept or edited; every clipped file records the source MD5.
"""
import base64, datetime as dt, hashlib, json, os, subprocess, sys, time
import numpy as np, pyarrow as pa, pyarrow.parquet as pq

URL = "https://ocmgeodatastor1.blob.core.windows.net/marinecadastre/ais2024/ais-{d}.parquet"
AMB_LAT, AMB_LON = 40.45, -73.83          # approximate Ambrose Channel entrance
MAX_NM = 300.0                            # clip radius
OFFSHORE_NM = 20.0                        # beyond this, keep at most one point per vessel per 5 min
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW, OUT, MAN = (os.path.join(ROOT, p) for p in ("data/raw", "data/interim/clip", "data/manifest"))

def md5_b64(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return base64.b64encode(h.digest()).decode()

def header_md5(url):
    out = subprocess.run(["curl", "-sSI", url], capture_output=True, text=True, timeout=60).stdout
    for line in out.splitlines():
        if line.lower().startswith("content-md5:"):
            return line.split(":", 1)[1].strip()
    return None

def clip(path):
    cols = ["mmsi", "base_date_time", "sog", "cog", "heading", "vessel_type", "status", "length", "draft", "geometry"]
    t = pq.read_table(path, columns=cols)
    vt = t["vessel_type"].to_numpy(zero_copy_only=False)
    t = t.filter(pa.array((vt >= 70) & (vt <= 79)))
    g = t["geometry"].combine_chunks()
    off = np.frombuffer(g.buffers()[1], dtype=np.int32)[: len(g) + 1]
    raw = np.frombuffer(g.buffers()[2], dtype=np.uint8)
    assert (np.diff(off) == 21).all(), "expected 21-byte WKB points"
    pts = raw[off[0]: off[-1]].reshape(-1, 21)
    assert (pts[:, 0] == 1).all(), "expected little-endian WKB"
    lon = pts[:, 5:13].copy().view("<f8").ravel()
    lat = pts[:, 13:21].copy().view("<f8").ravel()
    d = 60 * np.hypot(lat - AMB_LAT, (lon - AMB_LON) * np.cos(np.radians(AMB_LAT)))
    keep = d < MAX_NM
    df = t.drop(["geometry"]).to_pandas()
    df["lat"], df["lon"], df["dist_nm"] = lat, lon, d
    df = df[keep]
    # downsample offshore: first point per vessel per 5-minute bucket
    bucket = df["base_date_time"].dt.floor("5min")
    off_mask = df["dist_nm"] > OFFSHORE_NM
    dup = df[off_mask].assign(b=bucket[off_mask]).duplicated(["mmsi", "b"])
    df = df.drop(index=df[off_mask].index[dup.values])
    return df.sort_values(["mmsi", "base_date_time"]).reset_index(drop=True)

def run(day):
    out = os.path.join(OUT, f"{day}.parquet")
    if os.path.exists(out):
        return "skip"
    url = URL.format(d=day)
    raw = os.path.join(RAW, f"ais-{day}.parquet")
    for attempt in range(3):
        r = subprocess.run(["curl", "-sS", "--fail", "-o", raw, url], timeout=900)
        if r.returncode == 0:
            break
        time.sleep(10)
    else:
        return "download_failed"
    expected, got = header_md5(url), md5_b64(raw)
    if expected and expected != got:
        os.remove(raw)
        return "md5_mismatch"
    df = clip(raw)
    df.to_parquet(out, index=False)
    json.dump({"day": day, "url": url, "content_md5_b64": got, "server_md5_b64": expected,
               "bytes": os.path.getsize(raw), "rows_clipped": int(len(df)),
               "vessels": int(df["mmsi"].nunique())},
              open(os.path.join(MAN, f"{day}.json"), "w"))
    os.remove(raw)
    return f"ok rows={len(df)}"

if __name__ == "__main__":
    start, end = (dt.date.fromisoformat(s) for s in sys.argv[1:3])
    d = start
    while d <= end:
        try:
            status = run(d.isoformat())
        except Exception as e:  # record and continue; a missing day is reported, never filled in
            status = f"error {e!r}"
        print(d, status, flush=True)
        d += dt.timedelta(days=1)
