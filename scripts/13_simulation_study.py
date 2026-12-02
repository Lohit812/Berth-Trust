"""SPEC v4.0 §10: computational experiment with SIMULATED decision-makers. Writes reports/simulation_study.md and
reports/simulation_grid.csv. No number produced here is a finding about people."""
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
from berthtrust import agents as AG, analysis as A  # noqa: E402

N_REPS, N_PILOT = 200, 15

if __name__ == "__main__":
    sc = AG.load_scenarios()
    rows = []
    for ci, cell in enumerate(AG.cells()):
        for cond in (1, 2, 3):
            r = AG.score(AG.simulate(cond, sc, cell["B0"], cell["B"], cell["k"], cell["sigma_read"], cell["w"],
                                     seed_key=(ci,)), sc)
            rows.append({"cell": ci, **cell, "condition": cond, **r})
    g = pd.DataFrame(rows)
    g.to_csv(os.path.join(ROOT, "reports", "simulation_grid.csv"), index=False)
    wide = g.pivot_table(index=["cell", "B0", "B", "k", "sigma_read", "w"], columns="condition",
                         values=["AAR", "AOR", "accuracy", "exp_wait_h"])
    wide.columns = [f"{m}_{c}" for m, c in wide.columns]
    wide = wide.reset_index()

    def col(m, c):
        return wide[f"{m}_{c}"]

    R1 = ((col("AOR", 3) - col("AOR", 1) >= 0.10) & (col("AAR", 1) - col("AAR", 3) <= 0.10)).mean()
    R2 = ((col("AOR", 2) - col("AOR", 1) >= 0.10) & (col("AAR", 1) - col("AAR", 2) <= 0.10)).mean()
    R3 = ((col("AOR", 3) > col("AOR", 2)) & (col("accuracy", 3) > col("accuracy", 2))).mean()
    R4 = ((col("accuracy", 2) < col("accuracy", 1)) | (col("accuracy", 3) < col("accuracy", 1))).mean()
    R4_c2 = (col("accuracy", 2) < col("accuracy", 1)).mean()
    R4_c3 = (col("accuracy", 3) < col("accuracy", 1)).mean()
    R5_3 = (col("exp_wait_h", 3) - col("exp_wait_h", 1)).mean()
    R5_2 = (col("exp_wait_h", 2) - col("exp_wait_h", 1)).mean()

    # R6: pilot detectability through the real analysis code
    key = A.load_key(os.path.join(ROOT, "analysis", "answer_key.json"))
    r6 = []
    for cell in [c for c in AG.cells() if c["B0"] == 1.0 and c["B"] in (1.0, 2.0) and c["k"] == 3 and c["sigma_read"] == 1.0]:
        ci = AG.cells().index(cell)
        hits, diffs = 0, []
        for rep in range(N_REPS):
            trials = pd.concat([AG.as_trials(AG.simulate(cond, sc, cell["B0"], cell["B"], cell["k"], cell["sigma_read"],
                                                         cell["w"], n=N_PILOT, seed_key=(ci, 1000 + rep)), sc, cond, f"r{rep}_")
                                for cond in (1, 2, 3)])
            main, _ = A.prepare(trials, key, n_main=len(key))
            con = A.bootstrap_contrasts(A.per_participant(main), n_boot=2000, seed=rep)
            row = con[(con["measure"] == "AOR") & (con["contrast"] == "C3 - C1")].iloc[0]
            diffs.append(row["diff"])
            hits += (row["ci_lo"] > 0) or (row["ci_hi"] < 0)
        big = g[(g["cell"] == ci)].set_index("condition")
        r6.append({**cell, "true_AOR_diff_large_N": big.loc[3, "AOR"] - big.loc[1, "AOR"],
                   "mean_estimate_N15": float(np.mean(diffs)), "share_CI_excludes_0": hits / N_REPS})
    r6 = pd.DataFrame(r6)

    pct = lambda x: f"{100 * x:.0f}%"  # noqa: E731
    lines = ["# Computational experiment with simulated decision-makers (SPEC v4.0 §10)", "",
             "**SIMULATED. These are model consequences, not observations of people.** Each number answers:",
             "*if* people used the displays the way decision model M assumes, with parameters in the stated ranges, what",
             "would follow on these 20 scenarios? The model and the grid were frozen in git (commit `14ee5b8`) before",
             "this script was written or run.", "",
             f"Grid: {len(AG.cells())} cells × 3 conditions × {AG.N_AGENTS:,} simulated agents × 20 scenarios.", "",
             "## Pre-specified summaries", "",
             "| Summary | Definition | Result |", "|---|---|---|",
             f"| R1 | C3 raises AOR by ≥ 0.10 over C1 while costing ≤ 0.10 AAR | **{pct(R1)}** of cells |",
             f"| R2 | Same for C2 | **{pct(R2)}** of cells |",
             f"| R3 | C3 beats C2 on both AOR and accuracy | **{pct(R3)}** of cells |",
             f"| R4 | C2 or C3 has lower accuracy than C1 (displays hurt) | **{pct(R4)}** of cells (C2: {pct(R4_c2)}; C3: {pct(R4_c3)}) |",
             f"| R5 | Mean change in expected waiting of chosen plans vs C1 | C2: {R5_2:+.3f} h; C3: {R5_3:+.3f} h per scenario |", "",
             "## Means by condition, averaged over all cells", "",
             g.groupby("condition")[["AAR", "AOR", "accuracy", "exp_wait_h"]].mean().round(3).to_markdown(), "",
             "## Where the displays help: AOR gain over C1 by evidence sensitivity B and anchoring w", "",
             "Mean over B₀, k and σ_read within each (B, w) pair.", ""]
    gain = wide.assign(c2=col("AOR", 2) - col("AOR", 1), c3=col("AOR", 3) - col("AOR", 1),
                       acc2=col("accuracy", 2) - col("accuracy", 1), acc3=col("accuracy", 3) - col("accuracy", 1))
    tab = gain.groupby(["B", "w"])[["c2", "c3", "acc2", "acc3"]].mean().round(3)
    tab.columns = ["AOR gain C2", "AOR gain C3", "Accuracy gain C2", "Accuracy gain C3"]
    lines += [tab.reset_index().to_markdown(index=False), "",
              "## C2: effect of the number of mental samples k", "",
              "Mean over the other parameters.", "",
              gain.groupby("k")[["c2", "acc2"]].mean().round(3).rename(columns={"c2": "AOR gain C2", "acc2": "Accuracy gain C2"}).rename_axis("k").to_markdown(), "",
              "## R6: would a 45-person pilot detect the C3 − C1 override effect?", "",
              f"{N_REPS} simulated pilots of {N_PILOT} agents per condition per cell, analysed with the real pipeline "
              "(`berthtrust.analysis`, 2,000 bootstrap resamples).", "",
              r6.round(3).to_markdown(index=False), "",
              "## Reading this honestly", "",
              "- These results depend on model M. A real human study could fall outside every cell in the grid.",
              "- Simulated agents always read the displays as specified; real people may ignore, misread or distrust them.",
              "- The value here is to show *which assumptions decide the outcome* (anchoring w, evidence sensitivity B, mental",
              "  samples k), so a human study can be designed to measure them.", "",
              "Full per-cell results: `reports/simulation_grid.csv`."]
    open(os.path.join(ROOT, "reports", "simulation_study.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
