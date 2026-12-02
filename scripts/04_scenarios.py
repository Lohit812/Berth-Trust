"""B4: scenario pool and selection from the test month; answer key; public scenario file. Gates G4 and G5."""
import json
import os
import sys

import numpy as np
import pandas as pd
import xgboost as xgb

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
from berthtrust import planner as P, scenarios as SC  # noqa: E402

PROC = os.path.join(ROOT, "data", "processed")
VERSION = "berthtrust-3.0"


def plan_json(plan, c):
    yhat = c["ships"]["yhat"].to_numpy()
    starts = P.schedule(plan, yhat, c["handling"], c["berth_free"])
    return {"berths": [list(map(int, seq)) for seq in plan], "starts": [round(float(x), 3) for x in starts],
            "planned_wait": round(float(P.total_wait(plan, yhat, c["handling"], c["berth_free"])), 3)}


if __name__ == "__main__":
    cal = json.load(open(os.path.join(ROOT, "models", "conformal_calibration.json")))
    iv = pd.read_parquet(os.path.join(PROC, "test_intervals.parquet"))
    pool = SC.build_pool(iv, cal)
    chosen, stats = SC.select(pool)
    chosen_t = {c["t"] for c in chosen}
    rest = [c for c in pool if c["t"] not in chosen_t and
            all(abs((c["t"] - d["t"]).total_seconds()) / 3600 >= SC.MIN_SPACING_H for d in chosen)]
    rng = np.random.default_rng(SC.SEED + 1)
    practice = [rest[i] for i in rng.choice(len(rest), SC.N_PRACTICE, replace=False)] if len(rest) >= SC.N_PRACTICE else []

    # G4 on every scenario actually used: CP-SAT optimum = brute-force optimum
    g4 = True
    for c in chosen + practice:
        yhat = c["ships"]["yhat"].to_numpy()
        _, objs, _ = P.brute_force(yhat, c["handling"], c["berth_free"])
        g4 &= abs(c["ai_obj_point"] - objs.min()) <= 5 * 0.5 / 60
    g5 = stats["pool_ai_correct"] >= SC.N_CORRECT and stats["pool_ai_wrong"] >= SC.N_WRONG and \
        all(v == 0 for v in stats["unfilled_quota"].values()) and len(practice) == SC.N_PRACTICE

    public, key, table = [], [], []
    for kind, items in (("main", sorted(chosen, key=lambda c: c["t"])), ("practice", practice)):
        for j, c in enumerate(items):
            sid = f"{'P' if kind == 'practice' else 'S'}{j + 1:02d}"
            sims = SC.displays(c, cal)
            ships = [{"name": f"Ship {i + 1}", "length_m": round(float(r.length_m)),
                      "handling_h": c["handling"][i], "yhat": round(float(r.yhat), 2),
                      "lo": round(float(r.lo), 2), "hi": round(float(r.hi), 2)}
                     for i, r in enumerate(c["ships"].itertuples())]
            public.append({"id": sid, "practice": kind == "practice", "ships": ships,
                           "berth_free": [float(x) for x in c["berth_free"]],
                           "plans": {"ai": plan_json(c["ai_plan"], c), "alt": plan_json(c["ru_plan"], c)},
                           "c3": {"ai": sims["ai"], "alt": sims["ru"]}})
            ideal_c3 = "ai" if sims["ai"]["exp_total_wait"] <= sims["ru"]["exp_total_wait"] else "alt"
            truth_best = "ai" if c["label"] == "ai_correct" else "alt"
            key.append({"id": sid, "practice": kind == "practice", "planning_time_utc": c["t"].isoformat(),
                        "visit_ids": list(c["ships"]["visit_id"]), "label": c["label"],
                        "ai_outcome": round(c["ai_exp"], 3), "ru_outcome": round(c["ru_exp"], 3),
                        "ai_actual_descriptive": round(c["ai_real"], 3), "ru_actual_descriptive": round(c["ru_real"], 3),
                        "actual_arrival_h": [round(float(x), 3) for x in c["ships"]["y_hours"]],
                        "ai_point_obj": round(c["ai_obj_point"], 3), "ru_point_obj": round(c["ru_obj_point"], 3),
                        "c3_signal": ideal_c3, "c3_signal_correct": ideal_c3 == truth_best})
            table.append((sid, kind, c["t"], c["label"], c["ai_obj_point"], c["ru_obj_point"], c["ai_exp"], c["ru_exp"],
                          sims["ai"]["exp_total_wait"], sims["ru"]["exp_total_wait"], ideal_c3 == truth_best,
                          c["ai_real"], c["ru_real"]))

    os.makedirs(os.path.join(ROOT, "analysis"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "experiment"), exist_ok=True)
    json.dump({"version": VERSION, "scenarios": [k for k in key if not k["practice"]], "practice": [k for k in key if k["practice"]]},
              open(os.path.join(ROOT, "analysis", "answer_key.json"), "w"), indent=1)
    json.dump({"version": VERSION, "scenarios": public}, open(os.path.join(ROOT, "experiment", "scenarios.json"), "w"))

    # descriptive only, after selection: the same signal over the whole test-month pool
    pool_right = []
    for c in pool:
        sims_c = SC.displays(c, cal)
        sig = "ai_correct" if sims_c["ai"]["exp_total_wait"] <= sims_c["ru"]["exp_total_wait"] else "ai_wrong"
        pool_right.append((sig == c["label"], c["label"], sig))
    pool_c3 = np.mean([r[0] for r in pool_right])
    pool_acc = np.mean([r[1] == "ai_correct" for r in pool_right])
    pool_flag_wrong = sum(r[1] == "ai_wrong" and r[2] == "ai_wrong" for r in pool_right)
    pool_flag_good = sum(r[1] == "ai_correct" and r[2] == "ai_wrong" for r in pool_right)
    main_rows = [r for r in table if r[1] == "main"]
    c3_acc = np.mean([r[10] for r in main_rows]) if main_rows else float("nan")
    g9 = c3_acc >= 0.95
    actual_agree = np.mean([(r[11] <= r[12]) == (r[3] == "ai_correct") for r in main_rows])
    lines = ["# Scenario report (B4, gates G4 and G5)", "",
             f"Candidate planning hours in the scenario window (Jul–Oct) that passed the discard rules: **{stats['pool_size']}** "
             f"({stats['pool_ai_correct']} AI-correct, {stats['pool_ai_wrong']} AI-wrong; AI-wrong share "
             f"{stats['pool_ai_wrong'] / max(stats['pool_size'], 1):.0%}).", "",
             f"Selected: {sum(r[3] == 'ai_correct' for r in main_rows)} AI-correct + {sum(r[3] == 'ai_wrong' for r in main_rows)} AI-wrong "
             f"main scenarios, {len(practice)} practice. Unfilled quota: {stats['unfilled_quota']}.", "",
             f"**G4 (CP-SAT = brute force on every scenario used): {'PASS' if g4 else 'FAIL'}**  ",
             f"**G5 (pool ≥ 14 correct and ≥ 6 wrong; quotas filled): {'PASS' if g5 else 'FAIL'}**  ",
             f"**G9 (C3's display signal agrees with the 20,000-draw truth in ≥ 95% of main scenarios): {'PASS' if g9 else 'FAIL'}** ({c3_acc:.0%})", "",
             "Ground truth (SPEC v3.1): each plan's expected total waiting under the calibrated M3 arrival distribution",
             "(20,000 draws). The truth and the C3 display share that distribution by design.", "",
             "## Ideal-reader accuracy (reported after selection; never used for selection)", "",
             "Share of the 20 main scenarios a reader gets right by always following each display's best-plan signal:", "",
             f"- C1 (plan alone): always accept the AI → **{sum(r[3] == 'ai_correct' for r in main_rows) / max(len(main_rows), 1):.0%}**",
             f"- C3 (clash risk): choose the plan with lower expected waiting → **{c3_acc:.0%}**",
             f"- Whole scenario-window pool ({len(pool)} planning hours, descriptive): always accept → **{pool_acc:.1%}**; C3 signal → "
             f"**{pool_c3:.1%}**. The C3 signal flags {pool_flag_wrong} of {sum(r[1] == 'ai_wrong' for r in pool_right)} AI-wrong "
             f"plans and wrongly flags {pool_flag_good} of {sum(r[1] == 'ai_correct' for r in pool_right)} AI-correct plans.",
             "- C2 (arrival intervals) carries the same information as C3 in principle, but the reader must work out the",
             "  consequences themselves, so its ceiling equals C3's and its practical value is the empirical question (RQ2).", "",
             f"- Descriptive only: on the ships' *actual* arrivals, the truth label agrees with the better realised plan in "
             f"{actual_agree:.0%} of the 20 main scenarios.", "",
             "## Scenarios", "",
             "Times are hours of total waiting. *Point* = if ships arrive as predicted; *truth* = expected waiting, 20,000 draws;",
             f"*display* = the C3 estimate ({SC.N_SIM:,} draws, separate seed); *actual* = replay with real AIS arrivals (descriptive only).", "",
             "| ID | Type | Planning time (UTC) | Truth | AI point | Alt point | AI truth | Alt truth | AI display | Alt display | C3 signal right | AI actual | Alt actual |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in table:
        lines.append(f"| {r[0]} | {r[1]} | {r[2]:%Y-%m-%d %H:%M} | {r[3]} | {r[4]:.1f} | {r[5]:.1f} | {r[6]:.2f} | {r[7]:.2f} | "
                     f"{r[8]:.2f} | {r[9]:.2f} | {'yes' if r[10] else 'no'} | {r[11]:.1f} | {r[12]:.1f} |")
    open(os.path.join(ROOT, "reports", "scenarios.md"), "w").write("\n".join(lines) + "\n")
    json.dump({"G4": bool(g4), "G5": bool(g5), "G9": bool(g9)}, open(os.path.join(ROOT, "models", "gates_scenarios.json"), "w"))
    print("\n".join(lines))
