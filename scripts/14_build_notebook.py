"""Builds notebooks/BerthTrust_end_to_end.ipynb (explanations + code + charts). Execute it with:
    jupyter nbconvert --to notebook --execute --inplace notebooks/BerthTrust_end_to_end.ipynb
"""
import os

import nbformat as nbf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s.strip("\n")))   # noqa: E731
code = lambda s: cells.append(nbf.v4.new_code_cell(s.strip("\n")))    # noqa: E731

# ---------------------------------------------------------------- 0. Title
md(r"""
# BerthTrust, end to end

**Can showing uncertainty help people catch an AI's bad plan?**

This notebook explains the whole BerthTrust project from scratch, with every number computed from the project's
own files. You do not need to know shipping, statistics or programming to follow it: read the text cells and
look at the charts. The code cells show exactly how each number was produced.

### The idea in one paragraph

Container ships rarely arrive exactly when predicted. A port must still decide, in advance, which ship goes to which
berth (a parking space for ships) and in what order. Suppose an AI planner suggests a berth plan. It has assumed
every ship arrives on time, so sometimes its plan will turn out worse than an alternative. **Would showing people how
uncertain the arrival times are help them notice when the AI is wrong?** And does it matter *how* the uncertainty is
shown: as a time range for each ship, or as the chance of a clash at the berth?

### How the project answers it, in eight steps

| Step | What happens | Part |
|---|---|---|
| 1 | Download ten months of public ship-tracking data for the Port of New York and New Jersey | 1 |
| 2 | Find every time a container ship arrived at a terminal | 2 |
| 3 | Predict, hours ahead, when each ship will arrive | 3 |
| 4 | Put an honest range around each prediction, and check the range is right 8 times in 10 | 4 |
| 5 | Build an AI berth planner and a runner-up plan | 5 |
| 6 | Decide which plan is really better, using the uncertainty | 6–7 |
| 7 | Build a web experiment that shows the plans three different ways | 8 |
| 8 | Run simulated decision-makers through it, because recruiting people was not possible | 9 |

### Words used in this notebook

| Word | Meaning |
|---|---|
| **AIS** | A radio system every large ship uses to broadcast its position and speed every few seconds. The US government publishes these messages for free |
| **Berth / terminal** | A berth is the spot along the quay where a ship is unloaded. A terminal is a group of berths run by one company |
| **Waiting** | Hours a ship spends ready but unable to use its berth because another ship is still there |
| **Prediction error (MAE)** | On average, how many hours a prediction is off by. Smaller is better |
| **Range (80% interval)** | A from–to window of arrival times that should contain the true arrival 8 times out of 10 |
| **Coverage** | How often the true arrival actually fell inside the range. The target is 80% |
| **Conformal prediction** | A simple, assumption-light way to size those ranges by looking at how wrong past predictions were |
| **CP-SAT** | A free Google solver that finds the best plan among many possibilities |
| **AI plan / runner-up** | The plan that is best if every ship arrives exactly as predicted, and the next-best different plan |
| **Expected waiting** | The average total waiting of a plan over thousands of possible arrival times |
| **AAR / AOR** | *Appropriate acceptance rate*: how often a decision-maker follows the AI when the AI is right. *Appropriate override rate*: how often they reject it when it is wrong |
| **Simulated decision-maker** | A small computer model of a person making the choice. **Not a real person** |
""")

code(r"""
# Setup: libraries, the project folder, chart style.
import json, os, sys, re, warnings
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon
from IPython.display import Image, Markdown, display
warnings.filterwarnings("ignore")

ROOT = Path.cwd()
while not (ROOT / "SPEC.md").exists() and ROOT != ROOT.parent:   # find the repository root from anywhere inside it
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT / "src"))
from berthtrust import planner as P, scenarios as SC, model as M, agents as AG

# Chart style: one validated palette (blue, orange, aqua in fixed order), quiet grid, text in neutral ink.
BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
COND = {1: ("C1 plan only", BLUE), 2: ("C2 arrival ranges", ORANGE), 3: ("C3 clash risk", AQUA)}
plt.rcParams.update({"figure.dpi": 110, "font.size": 10, "axes.edgecolor": AXIS, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.titlesize": 11, "axes.titleweight": "bold",
                     "axes.titlecolor": INK, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
                     "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False})

def label_bars(ax, bars, fmt="{:.0f}", inside=False):
    # Write each bar's value next to it, so no number depends on colour alone.
    for b in bars:
        v = b.get_height()
        ax.annotate(fmt.format(v), (b.get_x() + b.get_width() / 2, v), ha="center", va="bottom",
                    xytext=(0, 2), textcoords="offset points", fontsize=9, color=INK)

print("Project folder:", ROOT)
""")

# ---------------------------------------------------------------- 1. Data
md(r"""
## Part 1. The data: ten months of ship positions

Every large ship carries an **AIS** transponder that broadcasts where it is, how fast it is going and how long it
is. The US coastal agencies publish all of these messages for free as one file per day (the *MarineCadastre*
archive). This project downloaded **305 days (January to October 2024)**, checked each file against the server's
checksum, and kept only cargo ships within 300 nautical miles of the entrance to New York harbour.

The months are used for different jobs, and this split was fixed in advance. A model must never be tested on the
data it learned from:

| Months | Job | Plain meaning |
|---|---|---|
| Jan–Apr | **Train** | The model learns from these |
| May–Jun | **Calibrate** | Used once, to size the uncertainty ranges |
| Jul–Aug | **Test** | Untouched until the end: the honest exam |
| Sep–Oct | **Second test** | A second untouched exam, also used to draw the decision scenarios |
""")

code(r"""
visits = pd.read_parquet(ROOT / "data/processed/visits.parquet")
snaps = pd.read_parquet(ROOT / "data/processed/snapshots.parquet")
iv = pd.read_parquet(ROOT / "data/processed/test_intervals.parquet")

role = {"train": "Train (Jan–Apr)", "calibration": "Calibrate (May–Jun)", "test": "Test (Jul–Aug)", "test_ext": "Second test (Sep–Oct)"}
colors = {"train": BLUE, "calibration": ORANGE, "test": AQUA, "test_ext": YELLOW}
per_month = visits.assign(month=visits["arrival_ts"].dt.month).groupby(["month", "split"]).size().reset_index(name="n")

fig, ax = plt.subplots(figsize=(8, 3.2))
for sp in role:
    d = per_month[per_month["split"] == sp]
    bars = ax.bar(d["month"], d["n"], color=colors[sp], width=0.75, label=role[sp], edgecolor="white", linewidth=1.5)
    label_bars(ax, bars)
ax.set_xticks(range(1, 11), ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct"])
ax.set_ylabel("Container-ship arrivals"); ax.set_title("Container-ship arrivals detected each month (2024)")
ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.12), fontsize=9); ax.grid(axis="x", visible=False)
plt.show()
print(f"{len(visits):,} arrivals in total; {visits['mmsi'].nunique():,} different ships.")
""")

md(r"""
**What the maps below show.** On the left, grey dots are positions of ships *at sea*, sampled at the moments a
prediction was made. You can see the shipping lanes converging on New York. The blue outline is the harbour
boundary, the line ships cross when they enter. On the right, zoomed into the harbour, the orange shapes are the
berth zones of each container terminal, taken from official nautical charts.
""")

code(r"""
geo = json.load(open(ROOT / "geofences/v0.4.0-enc.geojson"))
fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), gridspec_kw={"width_ratios": [1.15, 1]})
sample = snaps.sample(min(8000, len(snaps)), random_state=0)
harbor = next(f for f in geo["features"] if f["properties"]["zone_type"] == "harbor")
hx = np.array([pt for ring in (harbor["geometry"]["coordinates"] if harbor["geometry"]["type"] == "Polygon" else [r for poly in harbor["geometry"]["coordinates"] for r in poly]) for pt in ring])
hb = ((hx[:, 0].min() - 0.03, hx[:, 0].max() + 0.03), (hx[:, 1].min() - 0.02, hx[:, 1].max() + 0.02))
for n, (ax, (xlim, ylim, title)) in enumerate(zip(axes, [((-76.5, -69.5), (37.8, 41.6), "Where ships were when predictions were made"),
                                         (hb[0], hb[1], "Inside the harbour: the container-terminal berths")])):
    if n == 0:
        ax.scatter(sample["lon"], sample["lat"], s=2, color="#9c9c9c", alpha=0.35, linewidths=0)
    for f in geo["features"]:
        z = f["properties"]["zone_type"]
        if z not in ("harbor", "terminal_berth"):
            continue
        polys = f["geometry"]["coordinates"] if f["geometry"]["type"] == "MultiPolygon" else [f["geometry"]["coordinates"]]
        for poly in polys:
            ax.add_patch(MplPolygon(np.array(poly[0]), closed=True, fill=(z == "terminal_berth"), alpha=0.8 if z == "terminal_berth" else 1,
                                    facecolor=ORANGE if z == "terminal_berth" else "none", edgecolor=BLUE if z == "harbor" else ORANGE, lw=1.2))
    ax.set_xlim(xlim); ax.set_ylim(ylim); ax.set_aspect(1 / np.cos(np.radians(40.5))); ax.set_title(title)
    ax.set_xlabel("Longitude"); ax.set_ylabel("Latitude")
axes[0].scatter([], [], s=12, color="#9c9c9c", label="Ship at sea (sample)"); axes[0].plot([], [], color=BLUE, lw=1.2, label="Harbour boundary")
axes[0].legend(loc="lower right", fontsize=8)
axes[1].plot([], [], color=BLUE, lw=1.2, label="Harbour boundary"); axes[1].plot([], [], color=ORANGE, lw=6, label="Terminal berth zones")
axes[1].legend(loc="lower right", fontsize=8)
plt.tight_layout(); plt.show()
""")

# ---------------------------------------------------------------- 2. Arrivals
md(r"""
## Part 2. Finding when ships really arrived

AIS does not say "I have arrived", so the project infers it. A **visit (arrival)** is counted when a ship:

1. is at least 150 m long (an ocean-going container ship);
2. sits still (speed ≤ 1 knot) for at least 30 minutes inside a terminal's berth zone;
3. had been seen at sea within the previous 72 hours, so it really came in from outside rather than moving
   between berths.

The arrival time is the first moment of that stationary stay. The rules are the same ones used in the earlier
PortPulse NYC project, and they were frozen before any results existed.
""")

code(r"""
NAMES = {"newark_elizabeth": "Newark–Elizabeth", "howland_hook": "Howland Hook", "bayonne": "Bayonne", "red_hook": "Red Hook"}
by_term = visits["terminal_id"].map(lambda t: NAMES.get(t, t)).value_counts().sort_values()
fig, ax = plt.subplots(figsize=(7, 2.8))
bars = ax.barh(by_term.index, by_term.values, color=BLUE, height=0.6)
for b in bars:
    ax.annotate(f"{int(b.get_width())}", (b.get_width(), b.get_y() + b.get_height() / 2), xytext=(3, 0),
                textcoords="offset points", va="center", fontsize=9, color=INK)
ax.set_xlabel("Arrivals, Jan–Oct 2024"); ax.set_title("Arrivals by container terminal"); ax.grid(axis="y", visible=False)
plt.show()
""")

md(r"""
**Two ships' approaches, hour by hour.** Each dot is a *prediction moment*: a whole hour when the ship was still at
sea. The left panel shows distance to the harbour entrance, the right panel speed.

* The **blue** ship sails steadily in from far away. Distance ÷ speed predicts its arrival well.
* The **orange** ship sits still a few miles outside the entrance for about two days, then comes in. From its
  position alone, nobody could tell exactly when it would move.

Ships like the orange one are why arrival times are uncertain, and why the project needs honest ranges.
""")

code(r"""
g = snaps.groupby("visit_id")
stats = pd.DataFrame({"n": g.size(), "far": g["dist_nm"].max(), "slow_share": g["sog_mean_1h"].apply(lambda v: (v < 1).mean())})
steady = stats[(stats["far"] > 120) & (stats["slow_share"] == 0) & stats["n"].between(12, 30)].index[0]
waited = stats[(stats["slow_share"] > 0.8) & stats["n"].between(40, 72)].index[0]
fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.3), sharex=True)
for vid_, color, name in [(steady, BLUE, "steady approach"), (waited, ORANGE, "waited offshore")]:
    one = snaps[snaps["visit_id"] == vid_].sort_values("t")
    for ax, colname in zip(axes, ["dist_nm", "sog_mean_1h"]):
        ax.plot(-one["y_hours"], one[colname], color=color, lw=2, marker="o", ms=3)
        ax.annotate(name, (-one["y_hours"].iloc[0], one[colname].iloc[0]), xytext=(4, 6), textcoords="offset points", color=INK, fontsize=9)
axes[0].set_ylabel("Distance to entrance (nautical miles)"); axes[0].set_title("Distance to the harbour entrance")
axes[1].set_ylabel("Speed (knots)"); axes[1].set_title("Speed")
for ax in axes:
    ax.set_xlabel("Hours before arriving at the berth")
plt.tight_layout(); plt.show()
""")

# ---------------------------------------------------------------- 3. Prediction
md(r"""
## Part 3. Predicting the arrival time

At each prediction moment the project asks: **how many hours until this ship arrives at its berth?** It may use
only what was known at that moment (position, speed, heading, size, time of day). A test checks that no future
information leaks in.

Two predictors are compared:

* **Physics rule**: distance ÷ speed, plus the usual time from the harbour entrance to the berth. This is what a
  person with a calculator would do.
* **Machine learning (XGBoost)**: learns patterns from January–April, such as ships that slow down before entering.

The honest test is on the untouched months. A model is only worth using if it beats the simple rule.
""")

code(r"""
rel = iv[iv["yhat"] <= 24]                   # the ships that matter for planning: predicted within 24 h
rows = []
for sp, name in [("test", "Test (Jul–Aug)"), ("test_ext", "Second test (Sep–Oct)")]:
    d = rel[rel["split"] == sp]
    rows.append({"Window": name, "Machine learning": (d["yhat"] - d["y_hours"]).abs().mean(),
                 "Physics rule": (d["physics_eta"] - d["y_hours"]).abs().mean(), "Predictions": len(d)})
mae = pd.DataFrame(rows)

fig, ax = plt.subplots(figsize=(7, 3.2))
x = np.arange(len(mae)); w = 0.36
b1 = ax.bar(x - w / 2 - 0.01, mae["Machine learning"], w, color=BLUE, label="Machine learning (XGBoost)")
b2 = ax.bar(x + w / 2 + 0.01, mae["Physics rule"], w, color=ORANGE, label="Physics rule (distance ÷ speed)")
label_bars(ax, b1, "{:.1f} h"); label_bars(ax, b2, "{:.1f} h")
ax.set_xticks(x, mae["Window"]); ax.set_ylabel("Average error (hours)"); ax.set_title("How far off are the predictions? (ships ≤ 24 h out)")
ax.legend(loc="upper left", fontsize=9); ax.grid(axis="x", visible=False); ax.set_ylim(0, mae[["Machine learning", "Physics rule"]].max().max() * 1.25)
plt.show()
display(mae.round(2))
""")

md(r"""
**Reading it.** The machine-learning model is off by about 1–2 hours less than the physics rule. Is that real or
luck? The fair test compares the two methods **on the same predictions**: for each ship, which error was smaller.
It then repeats the calculation many times on resampled ships to get a confidence interval. The next cell runs that
check. The improvement is real but **modest**, and the study does not depend on it. It depends on *honest ranges*
around the predictions, which come in Part 4.


""")

code(r"""
# Paired comparison: physics error minus model error on the same predictions, resampling whole ship visits.
for sp, name in [("test", "Test (Jul–Aug)"), ("test_ext", "Second test (Sep–Oct)")]:
    d = rel[rel["split"] == sp]
    paired = lambda x: float((x["physics_eta"] - x["y_hours"]).abs().mean() - (x["yhat"] - x["y_hours"]).abs().mean())
    lo, hi = M.visit_bootstrap(d, paired, n_boot=300)
    print(f"{name}: the model is better by {paired(d):.2f} h (95% CI {lo:.2f} to {hi:.2f}). "
          f"{'Zero is outside the interval, so the improvement is real.' if lo > 0 else 'Zero is inside the interval, so it could be luck.'}")
""")

md(r"""
The chart below compares predicted and actual hours-to-arrival for each prediction. Points on the dashed line are
perfect. Most points sit a little *below* the line: in these months many ships arrived somewhat earlier than
predicted. A smaller group sits far *above* it: ships that lingered offshore and arrived much later. Errors in both
directions, and especially the long late tail, are what the ranges in Part 4 must capture.
""")

code(r"""
d = rel[rel["split"] == "test"].sample(3000, random_state=1)
fig, ax = plt.subplots(figsize=(5.2, 4.6))
ax.scatter(d["yhat"], d["y_hours"], s=8, color=BLUE, alpha=0.25, linewidths=0)
ax.plot([0, 24], [0, 24], ls="--", color=INK2, lw=1); ax.text(1, 57, "dashed line = perfect prediction", color=INK2, fontsize=9)
ax.set_xlim(0, 24.5); ax.set_ylim(0, 60)
ax.set_xlabel("Predicted hours until arrival"); ax.set_ylabel("Actual hours until arrival")
ax.set_title("Predicted vs actual (test months, sample of 3,000)")
plt.show()
""")

# ---------------------------------------------------------------- 4. Uncertainty ranges
md(r"""
## Part 4. Honest uncertainty ranges

A single predicted time hides how unsure we are, so each prediction also gets a **range**: "this ship should arrive
between 4 and 13 hours from now". The range is meant to contain the true arrival **8 times out of 10**.

**How the range is sized (conformal prediction, in plain words):**

1. Take the May–June predictions, whose true arrivals we know, and look at how wrong they were.
2. Measure each error relative to how unsure the model said it was for that ship. Slow, idling or distant ships
   get wider ranges.
3. Choose the error size that covers 80% of those past cases, and use it for future ships.

**The check (coverage):** on the untouched months, did the true arrival fall inside the range about 80% of the
time? The project set the pass mark in advance at 75–85% overall, and 70–90% for each group of ships, grouped by
how far ahead the prediction was made.

*An earlier version of the project failed this check. Its ranges were far too wide for ships close to port. The
method was then chosen again on January–June only, by a rule written down before July–October was even
downloaded. The chart shows the final, passing result.*
""")

code(r"""
cov = (rel.groupby(["split", "bin"])["covered"].mean().unstack(0).reindex(["0-6h", "6-12h", "12-24h"]))
overall = rel.groupby("split")["covered"].mean()
fig, ax = plt.subplots(figsize=(8, 3.6))
ax.axhspan(0.70, 0.90, color="#f2f2f2", zorder=0, label="Pass band per group (70–90%)")
ax.axhline(0.80, color=INK2, ls="--", lw=1); ax.text(2.45, 0.80, " target 80%", color=INK2, fontsize=9, va="center", ha="left"); ax.set_xlim(-0.6, 2.95)
x = np.arange(3); w = 0.36
b1 = ax.bar(x - w / 2 - 0.01, cov["test"], w, color=BLUE, label=f"Test, Jul–Aug (overall {overall['test']:.1%})")
b2 = ax.bar(x + w / 2 + 0.01, cov["test_ext"], w, color=AQUA, label=f"Second test, Sep–Oct (overall {overall['test_ext']:.1%})")
label_bars(ax, b1, "{:.0%}"); label_bars(ax, b2, "{:.0%}")
ax.set_xticks(x, ["0–6 h ahead", "6–12 h ahead", "12–24 h ahead"]); ax.set_ylim(0.5, 1.0)
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
ax.set_ylabel("Arrivals inside the range"); ax.set_title("Do 80% ranges contain the true arrival 80% of the time?")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), ncol=3, fontsize=8.5); ax.grid(axis="x", visible=False)
plt.show()
gates = json.load(open(ROOT / "models/gates_model.json"))
print(f"Calibration check: Jul–Aug {'PASS' if gates['G2'] else 'FAIL'} ({gates['coverage_le24']:.3f}); "
      f"Sep–Oct {'PASS' if gates['G2_sep_oct'] else 'FAIL'} ({gates['coverage_le24_sep_oct']:.3f}). Method used: {gates['method']}.")
""")

md(r"""
**What a range looks like for individual ships.** Each row below is one prediction. The bar is the range, the
dot is the prediction, and the ✕ is when the ship really arrived. Most ✕ marks fall inside their bars; about 1
in 5 should fall outside, and some do. Notice how the ranges stretch further to the right: ships are much more
likely to be late than early.
""")

code(r"""
ex = rel[rel["split"] == "test"].sample(18, random_state=4).sort_values("yhat").reset_index(drop=True)
fig, ax = plt.subplots(figsize=(8, 5))
for i, r in ex.iterrows():
    ax.plot([r["lo"], r["hi"]], [i, i], color=BLUE, lw=6, alpha=0.35, solid_capstyle="round")
    ax.plot(r["yhat"], i, "o", color=BLUE, ms=6)
    ax.plot(r["y_hours"], i, marker="x", color=INK, ms=8, mew=2, ls="none")
ax.plot([], [], color=BLUE, lw=6, alpha=0.35, label="80% range"); ax.plot([], [], "o", color=BLUE, label="Prediction")
ax.plot([], [], "x", color=INK, mew=2, ls="none", label="Actual arrival")
ax.set_yticks([]); ax.set_xlabel("Hours from the prediction moment"); ax.set_title("Eighteen predictions with their ranges")
ax.legend(loc="lower right", fontsize=9); ax.grid(axis="y", visible=False)
plt.show()
print(f"{ex['covered'].sum()} of {len(ex)} actual arrivals fall inside their range in this sample.")
""")

# ---------------------------------------------------------------- 5. Planner
md(r"""
## Part 5. The AI berth planner

Now imagine a terminal with **three berths**. Five ships are on their way and a berth may still be busy with an
earlier ship. A **plan** says which berth each ship uses and in what order. The rules are simple:

* each ship needs a fixed time at the berth (12, 16 or 20 hours, by size);
* if a ship arrives while its berth is busy, it **waits**;
* once the plan is fixed, ships keep their order on each berth.

The **AI planner** uses the CP-SAT solver to find the plan with the least total waiting, *assuming every ship
arrives exactly at its predicted time*. That assumption is its weak spot. The **runner-up** is the best plan that
schedules at least one ship at least an hour differently.

The ships, their predictions and their ranges below are real (from AIS). The terminal is simplified: real
terminals have more berths, cranes and contracts, and the project never claims otherwise.

The next cell rebuilds one of the 20 study scenarios **live**, solving it again with CP-SAT and checking it against
the stored version.
""")

code(r"""
pub = {s["id"]: s for s in json.load(open(ROOT / "experiment/scenarios.json"))["scenarios"]}
key = {s["id"]: s for s in json.load(open(ROOT / "analysis/answer_key.json"))["scenarios"]}
SID = "S04"                                     # one of the six scenarios where the AI's plan is the worse one
sc = pub[SID]
yhat = np.array([sh["yhat"] for sh in sc["ships"]]); handling = [sh["handling_h"] for sh in sc["ships"]]
free = sc["berth_free"]
ai_plan, ai_obj = P.cp_sat_plan(yhat, handling, free)            # solve again, live
ru_plan, ru_obj = P.runner_up(ai_plan, yhat, handling, free)
stored = {k: tuple(tuple(b) for b in sc["plans"][k]["berths"]) for k in ("ai", "alt")}
print("Live CP-SAT plan matches the stored AI plan:", P.total_wait(ai_plan, yhat, handling, free) == P.total_wait(stored["ai"], yhat, handling, free))
print(f"If every ship arrives exactly on time: AI plan waits {ai_obj:.1f} h in total, runner-up {ru_obj:.1f} h.")
display(pd.DataFrame(sc["ships"]).rename(columns={"name": "Ship", "length_m": "Length (m)", "handling_h": "Time at berth (h)",
        "yhat": "Predicted arrival (h)", "lo": "Range from (h)", "hi": "Range to (h)"}))
print("Berths free in (hours):", free)
""")

code(r"""
def gantt(ax, sc, plan_key, title):
    plan = sc["plans"][plan_key]; tmax = 0
    for k, seq in enumerate(plan["berths"]):
        y = 2 - k
        if sc["berth_free"][k] > 0:
            ax.barh(y, sc["berth_free"][k], left=0, height=0.5, color="#d9d9d9")
            ax.text(0.3, y, "busy", va="center", fontsize=8, color=INK2)
        for i in seq:
            sh = sc["ships"][i]; st = plan["starts"][i]; tmax = max(tmax, st + sh["handling_h"])
            ax.barh(y, sh["handling_h"], left=st, height=0.5, color=BLUE, edgecolor="white", linewidth=2)
            ax.text(st + 0.5, y, sh["name"], va="center", color="white", fontsize=8.5, fontweight="bold")
            ax.plot(sh["yhat"], y + 0.38, marker="v", color=INK, ms=6)
            if st > sh["yhat"] + 1e-6:
                ax.plot([sh["yhat"], st], [y - 0.36, y - 0.36], color=INK, ls=":", lw=1.5)
    ax.set_yticks([2, 1, 0], ["Berth 1", "Berth 2", "Berth 3"]); ax.set_xlim(0, max(48, tmax + 2))
    ax.set_xlabel("Hours from now"); ax.set_title(title); ax.grid(axis="y", visible=False)

fig, axes = plt.subplots(2, 1, figsize=(9, 5.2), sharex=True)
gantt(axes[0], sc, "ai", f"AI plan: {sc['plans']['ai']['planned_wait']:.1f} h of waiting if every ship is on time")
gantt(axes[1], sc, "alt", f"Runner-up plan: {sc['plans']['alt']['planned_wait']:.1f} h of waiting if every ship is on time")
h1, = axes[1].plot([], [], "v", color=INK, ls="none"); h2, = axes[1].plot([], [], color=INK, ls=":")
h3 = plt.Rectangle((0, 0), 1, 1, color=BLUE); h4 = plt.Rectangle((0, 0), 1, 1, color="#d9d9d9")
plt.tight_layout()
fig.legend([h1, h2, h3, h4], ["Predicted arrival", "Planned waiting", "Ship at berth", "Berth still busy"], loc="lower center", ncol=4,
           bbox_to_anchor=(0.5, -0.04), fontsize=9)
plt.show()
""")

# ---------------------------------------------------------------- 6. Ground truth
md(r"""
## Part 6. Which plan is really better?

The AI plan looks better *if everyone is on time*. But ships are not on time. To judge the plans fairly, the project
**replays each plan 20,000 times**, each time drawing a realistic arrival time for every ship from its uncertainty
(the same calibrated uncertainty checked in Part 4). The plan with the **lower average waiting** is the right
choice.

* If the AI plan's average waiting is at least 0.5 h lower, the AI is **right**.
* If the runner-up's is at least 0.5 h lower, the AI is **wrong**.

The next cell recomputes this live for the scenario above.
""")

code(r"""
cal = json.load(open(ROOT / "models/conformal_calibration.json"))
k_ = key[SID]
t0 = pd.Timestamp(k_["planning_time_utc"])
ships = iv[(iv["t"] == t0) & iv["visit_id"].isin(k_["visit_ids"])].set_index("visit_id").loc[k_["visit_ids"]].reset_index()
pools = SC.residual_pools(ships, cal)
rng = np.random.default_rng(SC.TRUTH_SEED)
draws = np.column_stack([np.maximum(ships["yhat"].to_numpy()[i] + rng.choice(pools[i], SC.N_TRUTH), 0) for i in range(5)])
w_ai = P.total_wait(stored["ai"], draws, handling, free); w_alt = P.total_wait(stored["alt"], draws, handling, free)
print(f"Average waiting over {SC.N_TRUTH:,} replays: AI plan {w_ai.mean():.2f} h, runner-up {w_alt.mean():.2f} h "
      f"(stored answer key: {k_['ai_outcome']:.2f} h and {k_['ru_outcome']:.2f} h).")
print(f"Verdict: the AI is {'RIGHT' if k_['label'] == 'ai_correct' else 'WRONG'} in this scenario.")

fig, ax = plt.subplots(figsize=(8, 3.4))
bins = np.linspace(0, np.percentile(np.r_[w_ai, w_alt], 99), 60)
ax.hist(w_ai, bins=bins, histtype="step", color=BLUE, lw=2, label=f"AI plan (average {w_ai.mean():.1f} h)")
ax.hist(w_alt, bins=bins, histtype="step", color=ORANGE, lw=2, label=f"Runner-up (average {w_alt.mean():.1f} h)")
for v, c in [(w_ai.mean(), BLUE), (w_alt.mean(), ORANGE)]:
    ax.axvline(v, color=c, lw=1.5, ls="--")
ax.set_xlabel("Total waiting in one replay (hours)"); ax.set_ylabel("Number of replays")
ax.set_title(f"Scenario {SID}: 20,000 replays with realistic arrival times"); ax.legend(fontsize=9)
plt.show()
""")

md(r"""
**Reading the chart.** Each outline shows how often each total waiting time came up in the 20,000 replays.
Usually the waiting is short, but sometimes a late ship holds everyone up and the waiting is very long (the long
tail to the right). The dashed lines mark the averages. Here the runner-up's average is lower, so the AI is wrong.

**Why can the AI be wrong?** Its plan is the best *only if everyone is on time*. When one ship is very uncertain,
for example slow or idling offshore, putting it first on a berth can hold up everyone behind it. The runner-up
hedges against that. Seeing the uncertainty is what could reveal this to a person.

### An honest finding along the way

The project first tried judging the plans by what **really happened**, replaying them with the ships' actual
arrival times. It turned out that the calibrated uncertainty, honest as it is, **barely tells good AI plans from
bad ones on real outcomes**. Following the uncertainty display scored 59.4%, against 61.6% for simply always
trusting the AI (July–August scenarios). The ranges say *how much* uncertainty there is, not *which* ship will be
late. That is why the final study judges plans by their average over realistic arrivals, and why its conclusions
are about **how people would use uncertainty**, not about real port performance. The next cell shows the same
effect on the final 20 scenarios.
""")

code(r"""
main_ids = [f"S{i:02d}" for i in range(1, 21)]
rows = []
for sid in main_ids:
    k = key[sid]
    rows.append({"Scenario": sid, "AI right on average?": k["label"] == "ai_correct",
                 "Average gap (runner-up − AI), h": k["ru_outcome"] - k["ai_outcome"],
                 "AI better on real arrivals?": k["ai_actual_descriptive"] <= k["ru_actual_descriptive"]})
tab = pd.DataFrame(rows)
agree = (tab["AI right on average?"] == tab["AI better on real arrivals?"]).mean()
print(f"The verdict 'on average' matches what happened on real arrivals in {agree:.0%} of the 20 scenarios.")

fig, ax = plt.subplots(figsize=(9, 3.2))
c = [BLUE if r else ORANGE for r in tab["AI right on average?"]]
bars = ax.bar(tab["Scenario"], tab["Average gap (runner-up − AI), h"], color=c, width=0.7)
ax.axhline(0, color=AXIS, lw=1)
ax.bar(0, 0, color=BLUE, label="AI right (14 scenarios)"); ax.bar(0, 0, color=ORANGE, label="AI wrong (6 scenarios)")
ax.set_ylabel("Runner-up minus AI waiting (h)"); ax.set_title("The 20 study scenarios: above zero, the AI plan is better on average")
ax.legend(fontsize=9, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2); ax.grid(axis="x", visible=False); ax.tick_params(axis="x", labelsize=8)
plt.show()
""")

md(r"""
**Reading it.** In 14 scenarios the AI is right: the bar is above zero. In 6 it is wrong: the bar is below zero,
and the gaps there are small, 1–2 hours. In real data the AI is wrong far less often. Across all of July–October
it was the better plan in about 95% of planning moments, so the study deliberately includes more of its mistakes,
30%, to be able to measure whether people catch them.
""")

# ---------------------------------------------------------------- 8. App
md(r"""
## Part 7. The experiment: three ways to show the same plans

The project built a complete web experiment: one file that runs in any browser, with consent, instructions, a
comprehension check, two practice scenarios, the 20 scenarios and a short questionnaire. Every person sees the same
two plans and the AI's recommendation. Only the extra information differs:

| Condition | What is shown | The question it tests |
|---|---|---|
| **C1 plan only** | Predicted arrival times | The baseline |
| **C2 arrival ranges** | Plus each ship's 80% range (the whiskers) | Can people work out the consequences of uncertainty themselves? |
| **C3 clash risk** | Plus each ship's chance of waiting over 1 h, and each plan's expected total waiting | Does showing the *consequences* directly help more? |

Below are the actual screens, as rendered by an automated browser test.
""")

code(r"""
for c in (1, 2, 3):
    display(Markdown(f"**{COND[c][0]}**"))
    display(Image(filename=str(ROOT / f"reports/app_screens/condition{c}_trial.png"), width=760))
""")

# ---------------------------------------------------------------- 9. Simulation
md(r"""
## Part 8. Simulated decision-makers (instead of people)

Recruiting real participants was not possible, so the human part is **simulated**. This is a legitimate kind of
study, a *computational experiment*, as long as it is described honestly. Every result below is a statement of
the form *"if people used the displays the way this model assumes, then …"*. **It is not a finding about real
people.**

### How a simulated decision-maker chooses

Think of each simulated person as weighing **evidence**: how many hours better the runner-up looks than the AI
plan.

* **C1:** the only evidence is the "planned waiting" numbers, which always favour the AI.
* **C2:** the person imagines a few possible futures (*k* of them) by picking arrival times from the ranges, and
  sees which plan does better in their head.
* **C3:** the person reads the two expected-waiting numbers, with a little reading error.

They then follow the AI with a probability that depends on two things: how much they trust the AI anyway (**B₀**)
and how strongly the evidence moves them (**B**). Some people also lean on the "planned waiting" numbers
regardless (**anchoring, w**).

Because nobody knows the true values of these human traits, the project tested **every combination** of
plausible values. That gives 144 settings, each with 2,000 simulated people per condition. The model and every
setting were written down and saved *before* the simulation was run.

| Trait | Values tried |
|---|---|
| Trust in the AI, B₀ | none, some, strong (0, 1, 2) |
| Sensitivity to evidence, B | 0.5, 1, 2, 4 |
| Futures imagined in C2, k | 1, 3, 10 |
| Reading error in C3, σ | 0 or 1 hour |
| Anchoring on planned numbers, w | none or half (0, 0.5) |

The next cell runs one setting **live**: some trust, moderate sensitivity, 3 imagined futures, a little reading
error, no anchoring.
""")

code(r"""
SCN = AG.load_scenarios()
live = {c: AG.score(AG.simulate(c, SCN, B0=1.0, B=1.0, k=3, sigma_read=1.0, w=0.0, seed_key=(999,)), SCN) for c in (1, 2, 3)}
live_df = pd.DataFrame(live).T.rename(index={c: COND[c][0] for c in (1, 2, 3)})
display(live_df[["AAR", "AOR", "accuracy"]].round(3).rename(columns={"AAR": "Follows AI when right (AAR)",
        "AOR": "Rejects AI when wrong (AOR)", "accuracy": "Accuracy"}))
""")

md(r"""
### Results across all 144 settings

**AAR** shows how often a simulated person follows the AI when it is right. **AOR** shows how often they reject it
when it is wrong. A good display raises AOR without lowering AAR much.
""")

code(r"""
grid = pd.read_csv(ROOT / "reports/simulation_grid.csv")
means = grid.groupby("condition")[["AAR", "AOR", "accuracy"]].mean()
fig, axes = plt.subplots(1, 3, figsize=(11, 3.2), sharey=True)
for ax, (col, title) in zip(axes, [("AAR", "Follows the AI when it is right"), ("AOR", "Rejects the AI when it is wrong"),
                                    ("accuracy", "Right choice overall")]):
    bars = ax.bar([COND[c][0].split(" ", 1)[0] for c in (1, 2, 3)], means[col], color=[COND[c][1] for c in (1, 2, 3)], width=0.6)
    label_bars(ax, bars, "{:.0%}"); ax.set_title(title); ax.grid(axis="x", visible=False); ax.set_ylim(0, 1.08)
axes[0].yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
handles = [plt.Rectangle((0, 0), 1, 1, color=COND[c][1]) for c in (1, 2, 3)]
fig.legend(handles, [COND[c][0] for c in (1, 2, 3)], loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.06), fontsize=9)
fig.suptitle("Simulated decision-makers, averaged over 144 settings", fontsize=11, color=INK2, y=1.03)
plt.tight_layout(); plt.show()
""")

md(r"""
**Reading it.** With the plan only (C1), simulated people almost never reject the AI, because nothing on screen
says it might be wrong. Clash risk (C3) lets them reject bad plans far more often *while still following good
ones*. Arrival ranges (C2) also raise rejections, but they make people reject good plans too.

The heatmaps below show **where** each display helps: how much it raises the rejection of bad plans compared with
C1, for each combination of evidence sensitivity and anchoring. "+27 pts" means 27 more bad plans rejected out of
every 100. Darker means a bigger gain.
""")

code(r"""
g1 = grid[grid["condition"] == 1].set_index("cell")
fig, axes = plt.subplots(1, 2, figsize=(10, 3.4), sharey=True)
for ax, c in zip(axes, (2, 3)):
    gc = grid[grid["condition"] == c].set_index("cell")
    gain = (gc["AOR"] - g1["AOR"]).to_frame("gain").join(gc[["B", "w"]]).groupby(["w", "B"])["gain"].mean().unstack()
    im = ax.imshow(gain.values, cmap="Blues", vmin=0, vmax=0.9, aspect="auto")
    for (i, j), v in np.ndenumerate(gain.values):
        ax.text(j, i, f"+{100 * v:.0f} pts", ha="center", va="center", fontsize=9, color="white" if v > 0.45 else INK)
    ax.set_xticks(range(gain.shape[1]), [f"B = {b:g}" for b in gain.columns]); ax.set_yticks(range(2), ["No anchoring", "Half anchoring"])
    ax.set_title(f"{COND[c][0]}: extra bad plans rejected vs C1"); ax.grid(False)
    ax.set_xlabel("Sensitivity to evidence")
plt.tight_layout(); plt.show()
""")

md(r"""
**Reading it.** Clash risk (right) gains the most when people respond to evidence and do not anchor. With half
anchoring, its advantage shrinks by more than half, and arrival ranges (left) catch up on this measure. Anchoring
on the misleading "planned waiting" numbers is therefore the human trait that matters most. A real study should
measure it.

The last chart asks whether arrival ranges (C2) help or hurt **overall accuracy**, depending on how many possible
futures a person imagines.
""")

code(r"""
acc = []
for k in (1, 3, 10):
    gc = grid[(grid["condition"] == 2) & (grid["k"] == k)].set_index("cell")
    acc.append(100 * (gc["accuracy"] - g1.loc[gc.index, "accuracy"]).mean())
fig, ax = plt.subplots(figsize=(6, 3))
bars = ax.bar(["1 future", "3 futures", "10 futures"], acc, color=ORANGE, width=0.55)
for b, v in zip(bars, acc):
    ax.annotate(f"{v:+.1f} pts", (b.get_x() + b.get_width() / 2, max(v, 0)), xytext=(0, 3), textcoords="offset points",
                ha="center", fontsize=9, color=INK)
ax.axhline(0, color=AXIS, lw=1); ax.set_ylabel("Accuracy change vs C1 (points)"); ax.set_ylim(min(acc) - 1.5, max(acc) + 1.5)
ax.set_title("C2 arrival ranges: helps only if people imagine several futures"); ax.grid(axis="x", visible=False)
plt.show()
""")

md(r"""
### The pre-registered summaries

These six questions and their definitions were fixed before the simulation ran. The first five are recomputed
here from the saved grid; the sixth is read from the generated report.
""")

code(r"""
w_ = grid.pivot_table(index="cell", columns="condition", values=["AAR", "AOR", "accuracy", "exp_wait_h"])
col = lambda m, c: w_[(m, c)]
R = {
 "R1  C3 raises rejection of bad plans by 10+ points at ≤10 points' cost to acceptance": ((col("AOR", 3) - col("AOR", 1) >= .10) & (col("AAR", 1) - col("AAR", 3) <= .10)).mean(),
 "R2  Same for C2": ((col("AOR", 2) - col("AOR", 1) >= .10) & (col("AAR", 1) - col("AAR", 2) <= .10)).mean(),
 "R3  C3 beats C2 on both rejection and accuracy": ((col("AOR", 3) > col("AOR", 2)) & (col("accuracy", 3) > col("accuracy", 2))).mean(),
 "R4a C2 makes accuracy worse than C1": (col("accuracy", 2) < col("accuracy", 1)).mean(),
 "R4b C3 makes accuracy worse than C1": (col("accuracy", 3) < col("accuracy", 1)).mean(),
}
display(pd.DataFrame({"Share of the 144 settings": {k: f"{v:.0%}" for k, v in R.items()}}))
print(f"R5  Average change in waiting vs C1: C2 {(col('exp_wait_h', 2) - col('exp_wait_h', 1)).mean():+.2f} h, "
      f"C3 {(col('exp_wait_h', 3) - col('exp_wait_h', 1)).mean():+.2f} h per scenario (small: the AI's mistakes are small).")
rep = open(ROOT / "reports/simulation_study.md").read().split("## R6")[1].split("## Reading")[0]
display(Markdown("**R6: would a real 45-person study detect C3's effect?** 200 simulated studies per setting, analysed with the real analysis code:" + rep.split("\n", 1)[1]))
""")

# ---------------------------------------------------------------- 10. Claims
md(r"""
## Part 9. What this project shows, and what it does not

**It shows:**

1. Public AIS data can produce **honest arrival-time ranges** for a major port. The 80% ranges were right about
   80% of the time on two untouched windows.
2. Those ranges say *how uncertain* arrivals are, but on real outcomes they **barely reveal which berth plan will
   work out better**.
3. In a computational experiment, **showing consequences (clash risk) was the robust choice**. It helped
   simulated decision-makers reject bad AI plans in 95% of settings and never made them less accurate.
   **Showing raw ranges was risky**: it hurt accuracy in about a third of settings, and helped only when people
   imagine several possible futures.
4. **Anchoring on the AI's own optimistic numbers** is the human trait that most decides whether uncertainty
   displays help.

**It does not show:**

* anything about how **real people** behave: the decision-makers are simulated;
* that any display would improve **real port operations**: the terminal is simplified and the outcomes are
  simulated;
* that the machine-learning model is much better than the simple physics rule: it is better, but only by
  1–2 hours of average error.

**The natural next step** is a human study with the ready-made app, preregistration and ethics plan in the
repository. It should measure anchoring and how many futures people imagine, not just which display wins.

## How the project kept itself honest

Every design decision was written into a specification and saved with a timestamp *before* the data or code it
governed. Each change is logged with its reason, including the failures. The table is read live from the
specification's change log.
""")

code(r"""
log = open(ROOT / "SPEC.md").read().split("## 9. Change log")[1]
rows = [l.split("|")[1:5] for l in log.splitlines() if re.match(r"^\| \d\.\d", l)]
summary = pd.DataFrame([{"Version": v.strip(), "Change (first sentence)": re.split(r"(?<=[.;])\s", ch.strip())[0][:170]} for v, _, ch, _ in rows])
pd.set_option("display.max_colwidth", 200)
display(summary)
""")

md(r"""
### Rebuild everything yourself

```bash
pip install -r requirements.txt
make data    # download and check 305 days of public AIS data (large: about 83 GB transferred)
make build   # arrivals → model → scenarios → app → simulation study
make test    # 212 automated tests, the app test and the analysis check
```

The full rules are in `SPEC.md`, the results in `reports/`, and the experiment in `experiment/index.html`.
""")

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"] = {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
                  "language_info": {"name": "python"}}
os.makedirs(os.path.join(ROOT, "notebooks"), exist_ok=True)
out = os.path.join(ROOT, "notebooks", "BerthTrust_end_to_end.ipynb")
nbf.write(nb, out)
print("wrote", out, "with", len(cells), "cells")
