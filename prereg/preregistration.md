# Preregistration draft: BerthTrust pilot (SPEC v2.0)

*Draft for OSF or AsPredicted. File it before the first real participant (SPEC §2 B6). Fields in [brackets] are
yours to fill. §2 depends on the open design decision at the end of this file.*

**Title.** Designing for Appropriate Reliance: How Uncertainty Presentation Shapes People's Use of AI
Berth-Scheduling Advice. A pilot.

**Author.** Lohit Arun Saravanan [affiliation, contact]

## 1. Have any data been collected for this study already?

No data from people. The scenario set, the uncertainty model and the app were built from public AIS data
(MarineCadastre 2024, CC0) before registration, as documented in `SPEC.md` (v2.0), `reports/` and the git history.

## 2. Hypotheses (version A: run the scenario set as built)

The build found that the displays carry almost no decision-relevant signal in this task (§8.1). The hypotheses
are stated for that situation:

- **H1.** Compared with C1, C2 and C3 change reliance. This is tested two-sided on AOR and AAR.
- **H2.** Because the displays barely discriminate between good and bad AI plans, any rise in overrides (AOR)
  in C2/C3 comes with a fall in appropriate acceptance (AAR), with **no improvement** in the realised waiting of
  chosen plans.
- **H3.** C3 (consequences) moves reliance more than C2 (inputs), in either direction.

## 3. Dependent variables

- **Primary:**
  - AAR: share of the 14 AI-correct scenarios where the participant followed the AI.
  - AOR: share of the 6 AI-wrong scenarios where the participant switched to the alternative.
- **Secondary:** accuracy over 20 scenarios; mean realised waiting of chosen plans; agreement with the AI;
  confidence; decision time. Self-reported trust is descriptive only.

## 4. Conditions

All conditions see the same 20 scenarios (plus 2 practice) in random order, with Plan A/B labels counterbalanced:

| Condition | What participants see |
|---|---|
| C1 | Point predictions only |
| C2 | Point predictions plus an 80% arrival interval per ship |
| C3 | Point predictions plus, for each plan, each ship's chance of waiting > 1 h and the expected total waiting with an 80% range |

## 5. Analyses

- **Contrasts:** C2 − C1, C3 − C1 and C3 − C2 on every primary and secondary measure. Each is reported as a
  mean difference with a 95% bootstrap CI (participants resampled within condition, 10,000 resamples).
- **All contrasts are reported, whatever they show.** No p-values are treated as confirmatory.
- **Supplementary:** Bayesian mixed logistic regression of correct choice on condition × AI correctness, with
  random intercepts for participant and scenario.

## 6. Exclusions

These are the only exclusion rules:
- the participant failed either of the two instructed-response items;
- the participant did not complete all 20 main scenarios.

## 7. Sample size

[45] participants: 15 per condition. Expected 95% CI half-widths at that size (simulated,
`reports/precision_planning.md`):
- AAR contrast: about ±0.12;
- AOR contrast: about ±0.17.

The pilot estimates effect sizes; it cannot detect small effects.

## 8. Known properties and limitations, disclosed before data collection

1. **The displays carry almost no decision-relevant signal.**
   - On the 20 main scenarios: always accepting the AI scores 70%; following C3's lower-expected-waiting signal
     scores 65%.
   - On the whole July–August pool (138 planning hours): 61.6% vs 59.4%. The signal flags 21% of bad AI plans
     and 16% of good ones.
   - Development data (May–June) agree: 63.3% vs 64.2%.
   - A development-only probe made the alternative the uncertainty-aware plan. It was better in only 53.5% of
     decisive cases.
2. **Interval calibration passes on untouched test data.** The test months are July–August 2024, downloaded and
   processed only after SPEC v2.0 and the method choice were committed.
   - 80% coverage for ŷ ≤ 24 h: 0.805 [0.774, 0.833].
   - By horizon: 0.847 (0–6 h), 0.809 (6–12 h), 0.796 (12–24 h).
3. **History.**
   - An earlier version (v1.4) failed calibration on May–June.
   - Its uncertainty model had already been changed once after looking at those months.
   - v2.0 therefore chose among three named methods by a rule frozen in advance, using January–June only, and
     tested once on fresh months.
4. **The terminal is stylised.** Three berths, fixed handling times by ship length, plans executed without
   re-planning, and independent arrival errors in the clash-risk simulation. The arrivals and their errors are
   real; the terminal is not.
5. **"Arrival" is the start of a stationary berth stay inferred from AIS.** It may include waiting caused by the
   real port's own congestion.
6. **The point model is not clearly better than distance-over-speed physics** for ships ≤ 24 h out:
   - model MAE 7.47 h [6.38, 8.55];
   - physics 8.62 h [7.01, 10.23].
7. **Participants are not professional planners.**

## Open design decision (resolve before filing)

Version A tests a real but narrower question: what uncertainty displays do to reliance when they cannot help.
For the question in the title (do displays help people catch bad AI plans?), the displays must carry signal. The
options are in the README and in the message accompanying this build.
