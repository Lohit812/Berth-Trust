# Scenario report (B4, gates G4 and G5)

Candidate planning hours in the test months (Jul–Aug) that passed the discard rules: **143** (135 AI-correct, 8 AI-wrong; AI-wrong share 6%).

Selected: 14 AI-correct + 4 AI-wrong main scenarios, 2 practice. Unfilled quota: {'ai_correct': 0, 'ai_wrong': 2}.

**G4 (CP-SAT = brute force on every scenario used): PASS**  
**G5 (pool ≥ 14 correct and ≥ 6 wrong; quotas filled): FAIL**  
**G9 (C3's 2,000-draw signal agrees with the 20,000-draw truth in ≥ 95% of main scenarios): FAIL** (94%)

Ground truth (SPEC v3.0): each plan's expected total waiting under the calibrated M3 arrival distribution
(20,000 draws). The truth and the C3 display share that distribution by design.

## Ideal-reader accuracy (reported after selection; never used for selection)

Share of the 20 main scenarios a reader gets right by always following each display's best-plan signal:

- C1 (plan alone): always accept the AI → **78%**
- C3 (clash risk): choose the plan with lower expected waiting → **94%**
- Whole test-month pool (143 planning hours, descriptive): always accept → **94.4%**; C3 signal → **99.3%**. The C3 signal flags 8 of 8 AI-wrong plans and wrongly flags 1 of 135 AI-correct plans.
- C2 (arrival intervals) carries the same information as C3 in principle, but the reader must work out the
  consequences themselves, so its ceiling equals C3's and its practical value is the empirical question (RQ2).

- Descriptive only: on the ships' *actual* arrivals, the truth label agrees with the better realised plan in 61% of the 20 main scenarios.

## Scenarios

Times are hours of total waiting. *Point* = if ships arrive as predicted; *truth* = expected waiting, 20,000 draws;
*display* = the C3 estimate (2,000 draws); *actual* = replay with real AIS arrivals (descriptive only).

| ID | Type | Planning time (UTC) | Truth | AI point | Alt point | AI truth | Alt truth | AI display | Alt display | C3 signal right | AI actual | Alt actual |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S01 | main | 2024-07-01 04:00 | ai_correct | 4.4 | 6.8 | 16.94 | 18.71 | 16.80 | 18.60 | yes | 29.1 | 30.3 |
| S02 | main | 2024-07-01 22:00 | ai_correct | 20.4 | 23.9 | 28.72 | 31.64 | 29.53 | 32.96 | yes | 56.3 | 48.6 |
| S03 | main | 2024-07-05 10:00 | ai_correct | 25.9 | 26.7 | 32.42 | 33.02 | 31.94 | 33.52 | yes | 28.8 | 43.0 |
| S04 | main | 2024-07-08 13:00 | ai_correct | 23.9 | 26.2 | 29.37 | 33.25 | 28.83 | 33.08 | yes | 16.4 | 20.2 |
| S05 | main | 2024-07-09 15:00 | ai_correct | 10.6 | 11.8 | 19.49 | 21.90 | 19.50 | 21.46 | yes | 30.4 | 36.0 |
| S06 | main | 2024-07-12 04:00 | ai_correct | 8.2 | 14.3 | 17.73 | 21.51 | 17.50 | 21.04 | yes | 10.7 | 25.9 |
| S07 | main | 2024-07-13 04:00 | ai_wrong | 2.3 | 4.7 | 16.91 | 16.15 | 17.10 | 16.45 | yes | 11.7 | 11.8 |
| S08 | main | 2024-07-14 21:00 | ai_correct | 23.1 | 26.8 | 30.14 | 33.29 | 31.24 | 33.95 | yes | 34.7 | 34.1 |
| S09 | main | 2024-07-17 02:00 | ai_correct | 18.5 | 19.0 | 28.62 | 29.19 | 29.15 | 29.62 | yes | 35.0 | 7.6 |
| S10 | main | 2024-07-19 00:00 | ai_correct | 12.7 | 14.6 | 29.65 | 30.20 | 30.05 | 29.70 | no | 19.7 | 24.7 |
| S11 | main | 2024-07-23 11:00 | ai_correct | 6.7 | 10.2 | 16.06 | 21.92 | 16.41 | 22.06 | yes | 46.3 | 8.3 |
| S12 | main | 2024-07-24 15:00 | ai_wrong | 7.8 | 8.5 | 16.66 | 15.84 | 17.13 | 15.64 | yes | 41.1 | 48.3 |
| S13 | main | 2024-08-06 10:00 | ai_correct | 9.3 | 10.0 | 19.34 | 21.24 | 19.13 | 21.37 | yes | 14.0 | 16.0 |
| S14 | main | 2024-08-10 01:00 | ai_wrong | 20.4 | 22.1 | 34.10 | 33.18 | 34.92 | 34.20 | yes | 19.9 | 13.5 |
| S15 | main | 2024-08-16 17:00 | ai_correct | 26.6 | 26.9 | 33.55 | 34.53 | 34.18 | 34.78 | yes | 8.6 | 11.2 |
| S16 | main | 2024-08-19 04:00 | ai_correct | 9.1 | 10.7 | 20.65 | 21.91 | 20.36 | 21.63 | yes | 0.1 | 0.0 |
| S17 | main | 2024-08-22 12:00 | ai_correct | 19.9 | 20.9 | 25.65 | 26.46 | 25.51 | 26.34 | yes | 20.6 | 21.6 |
| S18 | main | 2024-08-28 08:00 | ai_wrong | 12.2 | 13.8 | 18.87 | 16.99 | 19.49 | 17.00 | yes | 23.1 | 16.6 |
| P01 | practice | 2024-07-25 08:00 | ai_correct | 5.2 | 7.8 | 13.30 | 14.15 | 13.53 | 14.23 | yes | 30.0 | 30.0 |
| P02 | practice | 2024-07-22 21:00 | ai_correct | 28.4 | 28.7 | 32.83 | 34.21 | 32.73 | 35.57 | yes | 0.2 | 27.8 |
