# Scenario report (B4, gates G4 and G5)

Candidate planning hours in the test months (Jul–Aug) that passed the discard rules: **138** (85 AI-correct, 53 AI-wrong; AI-wrong share 38%).

Selected: 14 AI-correct + 6 AI-wrong main scenarios, 2 practice. Unfilled quota: {'ai_correct': 0, 'ai_wrong': 0}.

**G4 (CP-SAT = brute force on every scenario used): PASS**  
**G5 (pool ≥ 14 correct and ≥ 6 wrong; quotas filled): PASS**

## Ideal-reader accuracy (reported after selection; never used for selection)

Share of the 20 main scenarios a reader gets right by always following each display's best-plan signal:

- C1 (plan alone): always accept the AI → **70%**
- C3 (clash risk): choose the plan with lower expected waiting → **65%**
- Whole test-month pool (138 planning hours, descriptive): always accept → **61.6%**; C3 signal → **59.4%**. The C3 signal flags 11 of 53 AI-wrong plans and wrongly flags 14 of 85 AI-correct plans.
- C2 (arrival intervals) carries the same information as C3 in principle, but the reader must work out the
  consequences themselves, so its ceiling equals C3's and its practical value is the empirical question (RQ2).

## Scenarios

Times are hours of total waiting. *Point* = if ships arrive as predicted; *real* = replayed with actual arrivals;
*expected* = mean over 2,000 simulated outcomes (the C3 display).

| ID | Type | Planning time (UTC) | Truth | AI point | Alt point | AI real | Alt real | AI expected | Alt expected | C3 signal right |
|---|---|---|---|---|---|---|---|---|---|---|
| S01 | main | 2024-07-01 04:00 | ai_correct | 4.4 | 6.8 | 29.1 | 30.3 | 16.8 | 18.6 | yes |
| S02 | main | 2024-07-01 22:00 | ai_wrong | 20.4 | 23.9 | 56.3 | 48.6 | 29.5 | 33.0 | no |
| S03 | main | 2024-07-05 06:00 | ai_correct | 3.5 | 4.5 | 8.9 | 16.8 | 11.9 | 13.0 | yes |
| S04 | main | 2024-07-07 05:00 | ai_correct | 4.0 | 5.5 | 18.9 | 20.7 | 15.7 | 16.9 | yes |
| S05 | main | 2024-07-08 08:00 | ai_correct | 15.3 | 17.5 | 12.3 | 28.6 | 23.9 | 27.7 | yes |
| S06 | main | 2024-07-11 15:00 | ai_correct | 5.2 | 10.6 | 6.9 | 13.3 | 17.9 | 21.1 | yes |
| S07 | main | 2024-07-12 06:00 | ai_correct | 14.9 | 16.9 | 28.6 | 30.6 | 25.4 | 26.7 | yes |
| S08 | main | 2024-07-15 18:00 | ai_wrong | 3.9 | 5.9 | 5.1 | 3.6 | 12.5 | 12.8 | no |
| S09 | main | 2024-07-16 07:00 | ai_wrong | 1.4 | 2.0 | 14.7 | 13.0 | 14.1 | 15.9 | no |
| S10 | main | 2024-07-19 07:00 | ai_wrong | 18.6 | 19.1 | 26.7 | 24.7 | 24.2 | 24.5 | no |
| S11 | main | 2024-07-22 14:00 | ai_correct | 12.6 | 14.1 | 3.2 | 22.2 | 21.1 | 21.7 | yes |
| S12 | main | 2024-07-23 07:00 | ai_wrong | 10.7 | 12.0 | 14.8 | 11.6 | 16.7 | 17.9 | no |
| S13 | main | 2024-07-25 11:00 | ai_wrong | 11.6 | 16.4 | 35.4 | 29.0 | 23.9 | 24.3 | no |
| S14 | main | 2024-07-29 07:00 | ai_correct | 3.5 | 5.0 | 8.7 | 12.0 | 12.3 | 14.2 | yes |
| S15 | main | 2024-08-01 17:00 | ai_correct | 0.0 | 5.8 | 2.0 | 11.7 | 8.5 | 13.2 | yes |
| S16 | main | 2024-08-10 07:00 | ai_correct | 17.3 | 18.3 | 28.3 | 29.5 | 22.9 | 23.1 | yes |
| S17 | main | 2024-08-14 00:00 | ai_correct | 12.4 | 13.7 | 0.8 | 6.8 | 20.7 | 20.2 | no |
| S18 | main | 2024-08-19 03:00 | ai_correct | 8.2 | 8.6 | 3.9 | 12.7 | 19.6 | 19.6 | yes |
| S19 | main | 2024-08-27 16:00 | ai_correct | 23.2 | 27.2 | 25.4 | 29.2 | 28.1 | 31.1 | yes |
| S20 | main | 2024-08-29 03:00 | ai_correct | 6.7 | 8.0 | 9.8 | 28.2 | 23.7 | 24.4 | yes |
| P01 | practice | 2024-07-24 01:00 | ai_wrong | 9.8 | 12.5 | 50.4 | 8.8 | 19.7 | 24.8 | no |
| P02 | practice | 2024-07-17 02:00 | ai_wrong | 18.5 | 19.0 | 35.0 | 7.6 | 29.1 | 29.6 | no |
