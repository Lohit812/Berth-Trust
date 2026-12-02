# Computational experiment with simulated decision-makers (SPEC v4.0 §10)

**SIMULATED. These are model consequences, not observations of people.** Each number answers:
*if* people used the displays the way decision model M assumes, with parameters in the stated ranges, what
would follow on these 20 scenarios? The model and the grid were frozen in git (commit `14ee5b8`) before
this script was written or run.

Grid: 144 cells × 3 conditions × 2,000 simulated agents × 20 scenarios.

## Pre-specified summaries

| Summary | Definition | Result |
|---|---|---|
| R1 | C3 raises AOR by ≥ 0.10 over C1 while costing ≤ 0.10 AAR | **95%** of cells |
| R2 | Same for C2 | **46%** of cells |
| R3 | C3 beats C2 on both AOR and accuracy | **56%** of cells |
| R4 | C2 or C3 has lower accuracy than C1 (displays hurt) | **32%** of cells (C2: 32%; C3: 0%) |
| R5 | Mean change in expected waiting of chosen plans vs C1 | C2: -0.044 h; C3: -0.219 h per scenario |

## Means by condition, averaged over all cells

|   condition |   AAR |   AOR |   accuracy |   exp_wait_h |
|------------:|------:|------:|-----------:|-------------:|
|           1 | 0.916 | 0.087 |      0.668 |       23.119 |
|           2 | 0.799 | 0.44  |      0.691 |       23.075 |
|           3 | 0.907 | 0.513 |      0.788 |       22.9   |

## Where the displays help: AOR gain over C1 by evidence sensitivity B and anchoring w

Mean over B₀, k and σ_read within each (B, w) pair.

|   B |   w |   AOR gain C2 |   AOR gain C3 |   Accuracy gain C2 |   Accuracy gain C3 |
|----:|----:|--------------:|--------------:|-------------------:|-------------------:|
| 0.5 | 0   |         0.273 |         0.281 |              0.03  |              0.08  |
| 0.5 | 0.5 |         0.159 |         0.123 |              0.027 |              0.037 |
| 1   | 0   |         0.391 |         0.503 |              0.024 |              0.139 |
| 1   | 0.5 |         0.259 |         0.203 |              0.029 |              0.059 |
| 2   | 0   |         0.48  |         0.741 |              0.014 |              0.205 |
| 2   | 0.5 |         0.342 |         0.291 |              0.031 |              0.088 |
| 4   | 0   |         0.531 |         0.889 |              0.007 |              0.245 |
| 4   | 0.5 |         0.389 |         0.377 |              0.03  |              0.114 |

## C2: effect of the number of mental samples k

Mean over the other parameters.

|   k |   AOR gain C2 |   Accuracy gain C2 |
|----:|--------------:|-------------------:|
|   1 |         0.317 |             -0.031 |
|   3 |         0.36  |              0.025 |
|  10 |         0.382 |              0.077 |

## R6: would a 45-person pilot detect the C3 − C1 override effect?

200 simulated pilots of 15 agents per condition per cell, analysed with the real pipeline (`berthtrust.analysis`, 2,000 bootstrap resamples).

|   B0 |   B |   k |   sigma_read |   w |   true_AOR_diff_large_N |   mean_estimate_N15 |   share_CI_excludes_0 |
|-----:|----:|----:|-------------:|----:|------------------------:|--------------------:|----------------------:|
|    1 |   1 |   3 |            1 | 0   |                   0.521 |               0.52  |                 1     |
|    1 |   1 |   3 |            1 | 0.5 |                   0.203 |               0.206 |                 0.945 |
|    1 |   2 |   3 |            1 | 0   |                   0.724 |               0.724 |                 1     |
|    1 |   2 |   3 |            1 | 0.5 |                   0.294 |               0.303 |                 1     |

## Reading this honestly

- These results depend on model M. A real human study could fall outside every cell in the grid.
- Simulated agents always read the displays as specified; real people may ignore, misread or distrust them.
- The value here is to show *which assumptions decide the outcome* (anchoring w, evidence sensitivity B, mental
  samples k), so a human study can be designed to measure them.

Full per-cell results: `reports/simulation_grid.csv`.
