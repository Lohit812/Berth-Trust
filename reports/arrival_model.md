# Arrival model report (B2, gates G2 and G3)

Train snapshots 14,738 (461 visits); calibration 5,457 (149); test 10,224 (304).

Pilotage offset (median harbour entry → berth arrival, train visits, n = 461): 2.27 h.
Chosen hyper-parameters (time-ordered CV inside Jan–Mar): {'max_depth': 3, 'n_estimators': 200, 'min_child_weight': 20}.

## Point accuracy on the test months (G3: reported, no pass/fail)

MAE in hours; 95% CIs resample whole visits.

| Subset | Snapshots | XGBoost | Physics ETA | Train median |
|---|---|---|---|---|
| All test snapshots (0–72 h) | 10,224 | 8.86 [8.19, 9.53] | 12.25 [11.05, 13.54] | 14.23 [13.47, 14.96] |
| Scenario-relevant (ŷ ≤ 24 h) | 5,318 | 6.68 [5.83, 7.52] | 7.52 [6.22, 8.78] | 11.91 [11.37, 12.53] |

## 80% conformal intervals on the test months (G2)

Method: normalised split conformal (SPEC v1.4). Spread = q0.90 − q0.10 from two XGBoost quantile models (train only, floor 0.5 h). Calibration scores z = (y − ŷ) / spread, n = 5,457: interval = ŷ + spread × [-0.319, +0.646].

| Horizon bin (by ŷ) | Test snapshots | Coverage [95% CI] | Mean width (h) | Width 10th–90th pct (h) | Bin rule [0.70, 0.90] |
|---|---|---|---|---|---|
| 0-6h | 703 | 0.960 [0.939, 0.979] | 14.39 | 10.6–21.7 | FAIL |
| 6-12h | 1,224 | 0.920 [0.888, 0.947] | 26.72 | 23.1–31.2 | FAIL |
| 12-24h | 3,391 | 0.879 [0.850, 0.905] | 33.48 | 28.9–38.2 | pass |
| 24-72h (not used in scenarios) | 4,906 | 0.743 [0.717, 0.771] | 35.46 | 29.0–42.2 | pass (info) |

Overall coverage for ŷ ≤ 24 h: **0.899** [95% CI 0.875, 0.923] (rule [0.75, 0.85]: FAIL).

**G2: FAIL**

## Cross-validation inside the train months

|   max_depth |   n_estimators |   min_child_weight |   cv_mae_feb |   cv_mae_mar |   cv_mae_mean |
|------------:|---------------:|-------------------:|-------------:|-------------:|--------------:|
|           3 |            200 |                 20 |        9.674 |        9.766 |         9.72  |
|           3 |            200 |                  5 |        9.656 |        9.822 |         9.739 |
|           5 |            200 |                 20 |        9.714 |        9.783 |         9.748 |
|           5 |            200 |                  5 |        9.8   |        9.803 |         9.801 |
|           3 |            400 |                 20 |        9.791 |        9.825 |         9.808 |
|           3 |            400 |                  5 |        9.788 |        9.887 |         9.837 |
|           5 |            400 |                 20 |        9.986 |       10.002 |         9.994 |
|           5 |            400 |                  5 |       10.174 |       10.046 |        10.11  |
