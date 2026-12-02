# Uncertainty-method selection (development data only, SPEC v2.0)

Fit Jan–Mar, calibrate Apr, evaluate May–Jun (ŷ ≤ 24 h). No Jul–Aug data read (asserted in code).

Point-model hyper-parameters (CV inside Jan–Mar): {'max_depth': 3, 'n_estimators': 200, 'min_child_weight': 20}. Scenario pool: 109 planning hours (40 AI-wrong); always-accept accuracy 0.633.

| method   |   coverage |   cov_0-6h |   cov_6-12h |   cov_12-24h |   mean_width_h | g2_pass   |   pool_n |   pool_ai_wrong |   c3_ideal_acc |   always_accept_acc |
|:---------|-----------:|-----------:|------------:|-------------:|---------------:|:----------|---------:|----------------:|---------------:|--------------------:|
| M1       |      0.795 |      0.737 |       0.741 |        0.826 |         28.218 | True      |      109 |              40 |          0.624 |               0.633 |
| M2       |      0.899 |      0.96  |       0.92  |        0.879 |         29.404 | False     |      109 |              40 |          0.67  |               0.633 |
| M3       |      0.784 |      0.737 |       0.726 |        0.814 |         27.228 | True      |      109 |              40 |          0.642 |               0.633 |

**Choice: M3** (eligible: M1, M3; best C3 ideal-reader accuracy 0.642; within 0.02: M1, M3; narrowest of those: M3).
