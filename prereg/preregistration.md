# Preregistration draft: BerthTrust pilot (SPEC v3.1)

*Draft for OSF or AsPredicted. File it before the first real participant (SPEC §2 B6). Fields in [brackets] are
yours to fill.*

**Title.** Designing for Appropriate Reliance: How Uncertainty Presentation Shapes People's Use of AI
Berth-Scheduling Advice. A pilot.

**Author.** Lohit Arun Saravanan [affiliation, contact]

## 1. Have any data been collected for this study already?

No data from people. The scenario set, the uncertainty model and the app were built from public AIS data
(MarineCadastre 2024, CC0) before registration, as documented in `SPEC.md` (v3.1), `reports/` and the git history.

## 2. Hypotheses

The study is a pilot; these hypotheses are estimated, not confirmed.

- **H1.** Compared with C1 (plan only), C2 (arrival intervals) and C3 (clash risk) raise appropriate override
  (AOR) without lowering appropriate acceptance (AAR) by more than 0.10.
- **H2.** C3 raises AOR more than C2. Consequences beat inputs: C2 holds the same information, but people must
  work out its consequences themselves.
- **H3.** The expected waiting of chosen plans is lower in C2 and C3 than in C1.

## 3. Task and ground truth

- **Setting:** a stylised 3-berth terminal. The ships, their predicted arrivals and their 80% arrival ranges come
  from real AIS data (Port of New York and New Jersey, Jul–Oct 2024).
- **The choice:** an AI planner recommends the plan that is optimal if every ship arrives as predicted.
  Participants accept it or switch to the runner-up plan.
- **Ground truth:** each plan's expected total waiting over 20,000 arrival draws from the calibrated
  distribution. The AI is *correct* when its plan's expected waiting is ≥ 0.5 h lower than the runner-up's.
- **What participants are told:** plans are judged by average waiting over possible arrival times generated
  from how accurate past predictions were.

## 4. Dependent variables

- **Primary:**
  - AAR: share of the 14 AI-correct scenarios where the participant followed the AI.
  - AOR: share of the 6 AI-wrong scenarios where the participant switched.
- **Secondary:** accuracy over 20 scenarios; expected waiting of chosen plans; agreement with the AI;
  confidence; decision time. Self-reported trust is descriptive only.

## 5. Conditions

All conditions see the same 20 scenarios (plus 2 practice) in random order, with Plan A/B labels counterbalanced:

| Condition | What participants see |
|---|---|
| C1 | Point predictions only |
| C2 | Point predictions plus an 80% arrival interval per ship |
| C3 | Point predictions plus, for each plan, each ship's chance of waiting > 1 h and the expected total waiting with an 80% range |

## 6. Analyses

- **Contrasts:** C2 − C1, C3 − C1 and C3 − C2 on every primary and secondary measure. Each is reported as a
  mean difference with a 95% bootstrap CI (participants resampled within condition, 10,000 resamples).
- **All contrasts are reported, whatever they show.** No p-values are treated as confirmatory.
- **Supplementary:** Bayesian mixed logistic regression of correct choice on condition × AI correctness, with
  random intercepts for participant and scenario.

## 7. Exclusions

These are the only exclusion rules:
- the participant failed either of the two instructed-response items;
- the participant did not complete all 20 main scenarios.

## 8. Sample size

[45] participants: 15 per condition. Expected 95% CI half-widths (simulated, `reports/precision_planning.md`):
- AAR contrast: about ±0.12;
- AOR contrast: about ±0.17.

The pilot estimates effect sizes; it cannot detect small effects.

## 9. Known properties and limitations, disclosed before data collection

1. **Outcomes are simulated** from calibrated uncertainty, not real.
   - The intervals passed calibration on two untouched windows: Jul–Aug 0.805 [0.774, 0.833] and Sep–Oct
     0.768 [0.735, 0.801] (80% target, ŷ ≤ 24 h).
   - On real arrivals, the uncertainty barely discriminates between plans. In the v2.0 build, following the
     display scored 59.4% against 61.6% for always accepting the AI.
   - On these 20 scenarios, the truth label agrees with the better plan on actual arrivals only 40% of the
     time.
   - Claims are about how people use calibrated uncertainty, not about real port performance.
2. **The displays are informative by design.** C3's signal agrees with the truth in 20 of 20 scenarios (both
   come from the same distribution). C1's ideal reader (always accept) scores 70%.
3. **AI errors are over-sampled.** Across the Jul–Oct pool, the AI plan is better on average in 95.5% of
   planning hours; the study uses 30% AI-wrong scenarios.
   - The AI-wrong gaps are small: 0.8–2.3 h on totals of 16–38 h.
4. **History.** SPEC moved from v1.0 to v3.1 before any data from people, with each change logged.
   - The uncertainty method was chosen on Jan–Jun only, by a rule frozen before Jul–Aug was downloaded.
   - The switch to controlled outcomes (v3.0) and the extended scenario window (v3.1) were each frozen before
     the code or the new data.
5. **The terminal is stylised.** Three berths, fixed handling times by ship length, plans executed without
   re-planning, and arrival errors independent across ships.
6. **The point model is not clearly better than distance-over-speed physics:**
   - model MAE 7.47 h [6.38, 8.55];
   - physics 8.62 h [7.01, 10.23].
7. **Participants are not professional planners.**
