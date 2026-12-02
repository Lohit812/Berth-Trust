"""Planning simulation for the preregistration: expected 95% CI half-width of the AAR and AOR contrasts at
different sample sizes. SIMULATED; it describes precision, not any result.

Assumptions (stated in the output): per-participant rates vary between people (Beta with the given mean and
SD 0.15); 14 AI-correct and 6 AI-wrong scenarios per person.
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N_CORRECT, N_WRONG, SD_BETWEEN, REPS = 14, 6, 0.15, 2000


def beta_params(mean, sd):
    k = mean * (1 - mean) / sd ** 2 - 1
    return mean * k, (1 - mean) * k


def half_width(n, mean, n_items, rng):
    a, b = beta_params(mean, SD_BETWEEN)
    diffs = []
    for _ in range(REPS):
        x = rng.binomial(n_items, rng.beta(a, b, n)) / n_items
        y = rng.binomial(n_items, rng.beta(a, b, n)) / n_items
        diffs.append(x.mean() - y.mean())
    return 1.96 * np.std(diffs)


if __name__ == "__main__":
    rng = np.random.default_rng(20261203)
    lines = ["# Precision planning (SIMULATED, not results)", "",
             f"Expected 95% CI half-width of a between-condition difference, assuming person-to-person SD {SD_BETWEEN}",
             f"in each rate, {N_CORRECT} AI-correct and {N_WRONG} AI-wrong scenarios per person.", "",
             "| Participants per condition | AAR contrast (mean 0.85) | AOR contrast (mean 0.35) |", "|---|---|---|"]
    for n in (15, 30, 60, 100):
        lines.append(f"| {n} | ±{half_width(n, 0.85, N_CORRECT, rng):.3f} | ±{half_width(n, 0.35, N_WRONG, rng):.3f} |")
    lines += ["", "Reading: at 15 per condition (45 total), only a difference in override rate of roughly 0.2 or more",
              "would have a CI excluding zero. The pilot estimates effect sizes; it cannot rule out small effects."]
    open(os.path.join(ROOT, "reports", "precision_planning.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
