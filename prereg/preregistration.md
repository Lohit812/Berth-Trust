# Preregistration draft: BerthTrust pilot

*Draft for OSF or AsPredicted. File it before the first real participant (SPEC §2 B6). Fields in [brackets] are
yours to fill.*

**Title.** Designing for Appropriate Reliance: How Uncertainty Presentation Shapes People's Use of AI
Berth-Scheduling Advice. A pilot.

**Author.** Lohit Arun Saravanan [affiliation, contact]

## 1. Have any data been collected for this study already?

No data from people. The scenario set, the uncertainty model and the app were built from public AIS data
(MarineCadastre 2024, CC0) before registration. The build is documented in `SPEC.md` (v1.5) and `reports/`.

## 2. Hypotheses

Pilot hypotheses, stated so they can be checked, not confirmed:

- **H1.** Compared with C1 (plan only), C2 (arrival intervals) and C3 (clash risk) raise appropriate override
  (AOR) without lowering appropriate acceptance (AAR) by more than 0.10.
- **H2.** C3 raises AOR more than C2 (consequences beat inputs).
- **H3.** Effects on AOR/AAR appear in the realised waiting of chosen plans (lower in C2/C3 than in C1).

## 3. Dependent variables

- **Primary:**
  - AAR: share of the 14 AI-correct scenarios where the participant followed the AI.
  - AOR: share of the 6 AI-wrong scenarios where the participant switched to the alternative.
- **Secondary:** accuracy over 20 scenarios; mean realised waiting of chosen plans; agreement with the AI;
  confidence; decision time. Self-reported trust is descriptive only.

"AI-correct" means the AI plan's waiting, replayed with the ships' actual arrivals, was ≥ 1 h lower than the
alternative's; "AI-wrong" means it was ≥ 1 h higher.

## 4. Conditions

Three between-subjects conditions, assigned at random (or balanced through the `?c=` link):

| Condition | What participants see |
|---|---|
| C1 | Point predictions only |
| C2 | Point predictions plus an 80% arrival interval per ship |
| C3 | Point predictions plus, for each plan, each ship's chance of waiting > 1 h and the expected total waiting with an 80% range |

All conditions see the same 20 scenarios (plus 2 practice) in random order, with Plan A/B labels counterbalanced.

## 5. Analyses

- **Contrasts:** C2 − C1, C3 − C1 and C3 − C2 on every primary and secondary measure. Each is reported as a
  mean difference with a 95% bootstrap CI (participants resampled within condition, 10,000 resamples).
- **All contrasts are reported, whatever they show.** No p-values are treated as confirmatory.
- **Supplementary:** Bayesian mixed logistic regression of correct choice on condition × AI correctness, with
  random intercepts for participant and scenario.

## 6. Outliers and exclusions

These are the only exclusion rules:
- the participant failed either of the two instructed-response items;
- the participant did not complete all 20 main scenarios.

No exclusions on response time or answer patterns.

## 7. Sample size

[45] participants: 15 per condition. Recruitment: [logistics and engineering students; online panel, e.g.
Prolific].

Precision planning (`reports/precision_planning.md`, simulated) gives these expected 95% CI half-widths at 15 per
condition:
- AAR contrast: about ±0.12;
- AOR contrast: about ±0.17.

The pilot estimates effect sizes and tests the procedure. It cannot detect small effects.

## 8. Known limitations, disclosed before data collection

1. **Interval calibration gate G2 failed.** On the held-out months (May–Jun 2024), the 80% intervals for ships
   predicted ≤ 24 h out covered **89.9%** of actual arrivals (target 75–85%). They are too wide for ships close
   to port: 96% coverage at 0–6 h, with a mean width of 14.4 h.
   - The intervals are therefore *conservative*: C2 and C3 overstate uncertainty for near ships.
   - By a precommitment in SPEC v1.4, the uncertainty model was not changed again after seeing this.
   - Participants are told only that 8 in 10 ships arrived within the range in past data. That is true of the
     calibration month by construction.
2. **The uncertainty model was changed once after looking at test-month scenarios** (SPEC v1.4). The bin-wise
   version gave identical uncertainty to ships at similar horizons, so no display could discriminate. The change
   was structural, and no parameter was chosen on test data.
3. **Information content of the displays** (computed after scenario selection, never used for it):
   - Always accepting the AI scores 70%.
   - Always following C3's lower-expected-waiting signal scores 85%. That signal is right in all 14 AI-correct
     scenarios and flags 3 of the 6 AI-wrong ones.
   - So the best achievable accuracy from the displays alone is 85%. The other three AI errors cannot be
     anticipated from them.
4. **The terminal is stylised.** Three berths, fixed handling times by ship length, plans executed without
   re-planning, and independent arrival errors in the clash-risk simulation. The arrivals and their errors are
   real; the terminal is not.
5. **"Arrival" is the start of a stationary stay at a berth polygon, inferred from AIS.** It may include waiting
   caused by the real port's own congestion, which the stylised terminal treats as arrival uncertainty.
6. **The point model is not clearly better than distance-over-speed physics** for ships ≤ 24 h out:
   - MAE 6.68 h [95% CI 5.83, 7.52] for the model;
   - 7.52 h [6.22, 8.78] for physics.

   The study relies on calibrated uncertainty, not point accuracy.
7. **Participants are not professional planners.** Any think-aloud with port practitioners is reported
   qualitatively.

## 9. Other

Materials:
- the app: `experiment/index.html` (one file; offline);
- the scenario answer key: `analysis/answer_key.json`;
- the analysis code: `scripts/08_analyse.py`;
- the build specification: `SPEC.md`.

The answer key is not part of the participants' page.
