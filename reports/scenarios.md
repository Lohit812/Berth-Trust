# Scenario report (B4, gates G4 and G5)

Candidate planning hours in the scenario window (Jul–Oct) that passed the discard rules: **247** (236 AI-correct, 11 AI-wrong; AI-wrong share 4%).

Selected: 14 AI-correct + 6 AI-wrong main scenarios, 2 practice. Unfilled quota: {'ai_correct': 0, 'ai_wrong': 0}.

**G4 (CP-SAT = brute force on every scenario used): PASS**  
**G5 (pool ≥ 14 correct and ≥ 6 wrong; quotas filled): PASS**  
**G9 (C3's display signal agrees with the 20,000-draw truth in ≥ 95% of main scenarios): PASS** (100%)

Ground truth (SPEC v3.1): each plan's expected total waiting under the calibrated M3 arrival distribution
(20,000 draws). The truth and the C3 display share that distribution by design.

## Ideal-reader accuracy (reported after selection; never used for selection)

Share of the 20 main scenarios a reader gets right by always following each display's best-plan signal:

- C1 (plan alone): always accept the AI → **70%**
- C3 (clash risk): choose the plan with lower expected waiting → **100%**
- Whole scenario-window pool (247 planning hours, descriptive): always accept → **95.5%**; C3 signal → **100.0%**. The C3 signal flags 11 of 11 AI-wrong plans and wrongly flags 0 of 236 AI-correct plans.
- C2 (arrival intervals) carries the same information as C3 in principle, but the reader must work out the
  consequences themselves, so its ceiling equals C3's and its practical value is the empirical question (RQ2).

- Descriptive only: on the ships' *actual* arrivals, the truth label agrees with the better realised plan in 40% of the 20 main scenarios.

## Scenarios

Times are hours of total waiting. *Point* = if ships arrive as predicted; *truth* = expected waiting, 20,000 draws;
*display* = the C3 estimate (20,000 draws, separate seed); *actual* = replay with real AIS arrivals (descriptive only).

| ID | Type | Planning time (UTC) | Truth | AI point | Alt point | AI truth | Alt truth | AI display | Alt display | C3 signal right | AI actual | Alt actual |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S01 | main | 2024-07-01 22:00 | ai_correct | 20.4 | 23.9 | 28.72 | 31.64 | 28.44 | 31.84 | yes | 56.3 | 48.6 |
| S02 | main | 2024-07-09 16:00 | ai_correct | 11.7 | 12.0 | 19.55 | 21.84 | 19.56 | 21.73 | yes | 19.8 | 13.2 |
| S03 | main | 2024-07-12 08:00 | ai_correct | 1.7 | 4.6 | 10.64 | 14.13 | 10.60 | 14.14 | yes | 5.2 | 6.0 |
| S04 | main | 2024-07-13 04:00 | ai_wrong | 2.3 | 4.7 | 16.91 | 16.15 | 16.86 | 16.12 | yes | 11.7 | 11.8 |
| S05 | main | 2024-07-17 02:00 | ai_correct | 18.5 | 19.0 | 28.62 | 29.19 | 28.62 | 29.12 | yes | 35.0 | 7.6 |
| S06 | main | 2024-07-19 05:00 | ai_wrong | 24.3 | 24.9 | 29.72 | 28.93 | 29.79 | 28.76 | yes | 26.0 | 30.1 |
| S07 | main | 2024-07-23 07:00 | ai_correct | 10.7 | 12.0 | 17.06 | 18.18 | 16.90 | 18.05 | yes | 14.8 | 11.6 |
| S08 | main | 2024-07-24 11:00 | ai_correct | 11.1 | 13.1 | 19.78 | 20.59 | 19.62 | 20.41 | yes | 7.5 | 9.5 |
| S09 | main | 2024-07-27 02:00 | ai_correct | 26.1 | 27.7 | 33.52 | 35.08 | 33.40 | 35.19 | yes | 17.3 | 16.5 |
| S10 | main | 2024-08-03 06:00 | ai_correct | 2.1 | 3.0 | 11.60 | 12.32 | 11.50 | 12.28 | yes | 9.9 | 9.9 |
| S11 | main | 2024-08-06 08:00 | ai_correct | 9.9 | 12.4 | 18.97 | 20.76 | 18.80 | 20.51 | yes | 11.1 | 8.6 |
| S12 | main | 2024-08-10 03:00 | ai_wrong | 18.8 | 20.8 | 32.46 | 30.16 | 32.35 | 30.07 | yes | 18.7 | 28.5 |
| S13 | main | 2024-08-22 19:00 | ai_wrong | 11.3 | 12.4 | 20.98 | 18.96 | 20.84 | 18.85 | yes | 37.7 | 24.5 |
| S14 | main | 2024-08-28 08:00 | ai_wrong | 12.2 | 13.8 | 18.87 | 16.99 | 18.79 | 16.88 | yes | 23.1 | 16.6 |
| S15 | main | 2024-08-29 03:00 | ai_correct | 6.7 | 8.0 | 23.66 | 24.23 | 23.42 | 24.18 | yes | 9.8 | 28.2 |
| S16 | main | 2024-09-02 18:00 | ai_correct | 15.7 | 17.7 | 23.09 | 24.10 | 22.89 | 24.03 | yes | 24.8 | 22.6 |
| S17 | main | 2024-09-04 03:00 | ai_correct | 6.0 | 8.6 | 13.59 | 17.38 | 13.37 | 17.26 | yes | 13.6 | 6.2 |
| S18 | main | 2024-09-22 06:00 | ai_correct | 31.6 | 33.1 | 34.99 | 37.33 | 35.05 | 37.34 | yes | 33.2 | 37.1 |
| S19 | main | 2024-10-20 23:00 | ai_wrong | 25.1 | 26.7 | 38.38 | 36.85 | 38.22 | 36.74 | yes | 33.3 | 36.2 |
| S20 | main | 2024-10-31 02:00 | ai_correct | 10.5 | 13.1 | 20.26 | 21.76 | 20.20 | 21.73 | yes | 20.5 | 21.9 |
| P01 | practice | 2024-08-13 16:00 | ai_correct | 2.1 | 5.6 | 13.93 | 16.09 | 13.89 | 16.01 | yes | 1.1 | 1.1 |
| P02 | practice | 2024-08-01 16:00 | ai_correct | 3.3 | 5.0 | 18.20 | 19.21 | 18.12 | 19.15 | yes | 18.2 | 19.2 |
