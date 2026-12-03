# Arrival model report (B2, gates G2 and G3)

Train snapshots 20,195 (610 visits); calibration 10,224 (304); test 12,557 (323).

Pilotage offset (median harbour entry → berth arrival, train visits, n = 610): 2.29 h.
Chosen hyper-parameters (time-ordered CV inside Jan–Apr): {'max_depth': 5, 'n_estimators': 200, 'min_child_weight': 20}.

## Point accuracy on the test months (G3: reported, no pass/fail)

Separate CIs per method are shown below; whether one method beats the other is judged by the paired comparison after the table.

MAE in hours; 95% CIs resample whole visits.

| Subset | Snapshots | XGBoost | Physics ETA | Train median |
|---|---|---|---|---|
| All test snapshots (0–72 h) | 12,557 | 9.42 [8.73, 10.08] | 13.70 [12.55, 14.84] | 15.11 [14.50, 15.71] |
| Scenario-relevant (ŷ ≤ 24 h) | 6,047 | 7.47 [6.38, 8.55] | 8.62 [7.01, 10.23] | 12.59 [11.95, 13.27] |

**Paired comparison** (same predictions; physics MAE minus model MAE; 95% CI resamples whole visits):

- Test, Jul–Aug (ŷ ≤ 24 h): the model is better by **1.15 h** [95% CI 0.57, 1.73] — the interval excludes zero.
- Second test, Sep–Oct (ŷ ≤ 24 h): the model is better by **1.94 h** [95% CI 1.24, 2.62] — the interval excludes zero.

## 80% conformal intervals on the test months (G2)

Method **M3** (chosen on development data, `reports/method_selection.md`). Spread = q0.90 − q0.10 from two XGBoost quantile models (train only, floor 0.5 h). Calibration score quantiles by group: 0-6h: n=731, [-0.113, +0.117]; 12-24h: n=3,488, [-0.259, +0.692]; 24-72h: n=4,767, [-0.403, +0.593]; 6-12h: n=1,238, [-0.144, +0.502].

| Horizon bin (by ŷ) | Test snapshots | Coverage [95% CI] | Mean width (h) | Width 10th–90th pct (h) | Bin rule [0.70, 0.90] |
|---|---|---|---|---|---|
| 0-6h | 751 | 0.847 [0.816, 0.876] | 3.60 | 2.2–5.3 | pass |
| 6-12h | 1,253 | 0.809 [0.770, 0.846] | 15.69 | 10.5–20.8 | pass |
| 12-24h | 4,043 | 0.796 [0.760, 0.832] | 30.72 | 22.5–37.5 | pass |
| 24-72h (not used in scenarios) | 6,510 | 0.776 [0.753, 0.797] | 33.99 | 24.9–42.6 | pass (info) |

Overall coverage for ŷ ≤ 24 h: **0.805** [95% CI 0.774, 0.833] (rule [0.75, 0.85]: pass).

**G2: PASS**

## Cross-validation inside the train months

|   max_depth |   n_estimators |   min_child_weight |   cv_mae_m2 |   cv_mae_m3 |   cv_mae_m4 |   cv_mae_mean |
|------------:|---------------:|-------------------:|------------:|------------:|------------:|--------------:|
|           5 |            200 |                 20 |       9.714 |       9.783 |       9.671 |         9.722 |
|           3 |            200 |                 20 |       9.674 |       9.766 |       9.792 |         9.744 |
|           5 |            200 |                  5 |       9.8   |       9.803 |       9.656 |         9.753 |
|           3 |            200 |                  5 |       9.656 |       9.822 |       9.795 |         9.758 |
|           3 |            400 |                 20 |       9.791 |       9.825 |       9.834 |         9.817 |
|           3 |            400 |                  5 |       9.788 |       9.887 |       9.816 |         9.83  |
|           5 |            400 |                 20 |       9.986 |      10.002 |       9.888 |         9.959 |
|           5 |            400 |                  5 |      10.174 |      10.046 |       9.883 |        10.034 |

## Second held-out check: Sep–Oct 2024 (SPEC v3.1; same models and calibration)

Coverage for ŷ ≤ 24 h: **0.768** [95% CI 0.735, 0.801]; by horizon: 0-6h 0.825, 6-12h 0.770, 12-24h 0.757; mean width 24.2 h. G2 rules on Sep–Oct: **PASS**.
