# Scenario report (B4, gates G4 and G5)

Candidate planning hours in the test months (May–Jun) that passed the discard rules: **109** (69 AI-correct, 40 AI-wrong; AI-wrong share 37%).

Selected: 14 AI-correct + 6 AI-wrong main scenarios, 2 practice. Unfilled quota: {'ai_correct': 0, 'ai_wrong': 0}.

**G4 (CP-SAT = brute force on every scenario used): PASS**  
**G5 (pool ≥ 14 correct and ≥ 6 wrong; quotas filled): PASS**

## Ideal-reader accuracy (reported after selection; never used for selection)

Share of the 20 main scenarios a reader gets right by always following each display's best-plan signal:

- C1 (plan alone): always accept the AI → **70%**
- C3 (clash risk): choose the plan with lower expected waiting → **85%**
- C2 (arrival intervals) carries the same information as C3 in principle, but the reader must work out the
  consequences themselves, so its ceiling equals C3's and its practical value is the empirical question (RQ2).

## Scenarios

Times are hours of total waiting. *Point* = if ships arrive as predicted; *real* = replayed with actual arrivals;
*expected* = mean over 2,000 simulated outcomes (the C3 display).

| ID | Type | Planning time (UTC) | Truth | AI point | Alt point | AI real | Alt real | AI expected | Alt expected | C3 signal right |
|---|---|---|---|---|---|---|---|---|---|---|
| S01 | main | 2024-05-01 03:00 | ai_correct | 3.6 | 5.9 | 13.7 | 16.4 | 19.6 | 21.2 | yes |
| S02 | main | 2024-05-04 17:00 | ai_correct | 7.8 | 8.1 | 27.7 | 50.0 | 15.4 | 16.9 | yes |
| S03 | main | 2024-05-05 22:00 | ai_correct | 4.0 | 4.4 | 7.9 | 14.5 | 12.3 | 12.9 | yes |
| S04 | main | 2024-05-08 18:00 | ai_wrong | 3.4 | 3.7 | 8.5 | 2.4 | 10.3 | 9.6 | yes |
| S05 | main | 2024-05-14 03:00 | ai_correct | 1.8 | 8.5 | 16.9 | 17.9 | 23.1 | 27.7 | yes |
| S06 | main | 2024-05-14 18:00 | ai_wrong | 9.6 | 12.0 | 6.8 | 0.0 | 18.4 | 19.5 | no |
| S07 | main | 2024-05-16 17:00 | ai_wrong | 15.1 | 15.5 | 15.5 | 2.4 | 21.4 | 21.6 | no |
| S08 | main | 2024-05-20 14:00 | ai_correct | 19.4 | 20.5 | 29.0 | 53.9 | 28.2 | 30.0 | yes |
| S09 | main | 2024-05-24 18:00 | ai_correct | 10.5 | 10.9 | 10.2 | 11.4 | 18.3 | 18.5 | yes |
| S10 | main | 2024-05-29 13:00 | ai_correct | 4.7 | 7.6 | 3.6 | 5.9 | 15.1 | 17.8 | yes |
| S11 | main | 2024-05-30 06:00 | ai_correct | 3.5 | 8.9 | 17.0 | 19.7 | 15.1 | 18.8 | yes |
| S12 | main | 2024-06-05 02:00 | ai_wrong | 4.9 | 6.5 | 12.6 | 11.4 | 24.5 | 25.0 | no |
| S13 | main | 2024-06-08 05:00 | ai_correct | 12.7 | 13.4 | 16.7 | 20.0 | 25.1 | 25.9 | yes |
| S14 | main | 2024-06-13 00:00 | ai_correct | 15.0 | 17.0 | 12.0 | 16.3 | 23.9 | 27.0 | yes |
| S15 | main | 2024-06-16 23:00 | ai_wrong | 19.1 | 21.2 | 21.2 | 20.2 | 29.4 | 28.8 | yes |
| S16 | main | 2024-06-20 18:00 | ai_wrong | 9.1 | 9.9 | 2.9 | 0.0 | 19.7 | 17.7 | yes |
| S17 | main | 2024-06-21 06:00 | ai_correct | 2.2 | 3.5 | 1.2 | 3.2 | 12.8 | 13.1 | yes |
| S18 | main | 2024-06-24 03:00 | ai_correct | 22.8 | 23.7 | 29.7 | 30.8 | 30.1 | 31.5 | yes |
| S19 | main | 2024-06-27 13:00 | ai_correct | 13.5 | 14.4 | 14.4 | 18.6 | 23.3 | 25.3 | yes |
| S20 | main | 2024-06-28 11:00 | ai_correct | 3.2 | 4.9 | 0.4 | 5.3 | 12.9 | 14.5 | yes |
| P01 | practice | 2024-05-21 20:00 | ai_correct | 0.0 | 3.2 | 6.7 | 13.2 | 15.8 | 18.9 | yes |
| P02 | practice | 2024-05-20 02:00 | ai_wrong | 3.5 | 4.7 | 6.3 | 0.4 | 17.0 | 17.1 | no |
