# Preregistration: BerthTrust pilot (SPEC v3.2)

> **Status (SPEC v4.0):** no human data will be collected for the current study. It is a computational
> experiment whose protocol (SPEC §10) was frozen in commit `14ee5b8` before it ran. This preregistration is for
> the later human validation study. Do not file it until that study is set up.


*Ready to file on OSF Registries (template: "Preregistration Template from AsPredicted.org" or "Open-Ended
Registration"; paste the sections below). Only two items remain: your email, and the ethics line once review is
obtained. Both are marked ⟨…⟩. File it after the five-person check (G8) and ethics approval, and before the
first study participant. See `prereg/filing_guide.md`.*

**Title.** Designing for Appropriate Reliance: How Uncertainty Presentation Shapes People's Use of AI
Berth-Scheduling Advice. A pilot.

**Author.** Lohit Arun Saravanan, independent researcher, Chennai, India (MS Data Science, University of
Michigan–Dearborn, 2025). Contact: ⟨your email⟩.

**Ethics.** ⟨Reviewing body, approval reference, date⟩. Minimal-risk, anonymous, consented online task with
adults; see `prereg/ethics_plan.md`.

**Materials.** Public repository: ⟨GitHub/OSF link⟩. It contains the app (`experiment/index.html`), the scenario
answer key, the analysis code, the build specification `SPEC.md` (v3.2) and the full git history.

## 1. Have any data been collected for this study already?

No, no data from people have been collected for this study.
- The scenarios, the uncertainty model and the app were built from public AIS data (MarineCadastre 2024, CC0)
  before registration.
- Five people completed a wording check (G8) before filing. Their sessions are not analysed and they are
  excluded from the study.

## 2. Hypotheses

The study is a pilot; these hypotheses are estimated, not confirmed.

- **H1.** Compared with C1 (plan only), C2 (arrival intervals) and C3 (clash risk) raise appropriate override
  (AOR) without lowering appropriate acceptance (AAR) by more than 0.10.
- **H2.** C3 raises AOR more than C2. C2 holds the same information, but people must work out its consequences
  themselves.
- **H3.** The expected waiting of chosen plans is lower in C2 and C3 than in C1.

## 3. Task and ground truth

- **Setting:** a stylised 3-berth terminal. The ships, their predicted arrivals and their 80% arrival ranges come
  from real AIS data (Port of New York and New Jersey, Jul–Oct 2024).
- **The choice:** an AI planner recommends the plan that is optimal if every ship arrives as predicted.
  Participants accept it or switch to the runner-up plan.
- **Ground truth:** each plan's expected total waiting over 20,000 arrival draws from the calibrated
  distribution. The AI is *correct* when its plan's expected waiting is ≥ 0.5 h lower than the runner-up's, and
  *wrong* when it is ≥ 0.5 h higher.
- **What participants are told:** plans are judged by their average waiting over arrival times that vary as
  much as real ships' do.

## 4. Dependent variables

- **Primary:**
  - AAR: share of the 14 AI-correct scenarios where the participant followed the AI.
  - AOR: share of the 6 AI-wrong scenarios where the participant switched.
- **Secondary:** accuracy over 20 scenarios; expected waiting of chosen plans; agreement with the AI;
  confidence (1–7); decision time. Self-reported trust is descriptive only.

## 5. Conditions

Between subjects:

| Condition | What participants see |
|---|---|
| C1 | Point predictions only |
| C2 | Point predictions plus an 80% arrival interval per ship |
| C3 | Point predictions plus, for each plan, each ship's chance of waiting > 1 h for its berth and the expected total waiting with an 80% range |

- All participants see the same 20 scenarios plus 2 practice scenarios, with order randomised and Plan A/B
  labels counterbalanced.
- **Assignment:** three Prolific studies of equal size, one per condition (links with `?c=1`, `?c=2`, `?c=3`),
  launched at the same time. Participants in any one study are blocked from the other two.

## 6. Analyses

- **Contrasts:** C2 − C1, C3 − C1 and C3 − C2 on every primary and secondary measure. Each is reported as a
  mean difference with a 95% bootstrap CI (participants resampled within condition, 10,000 resamples).
- **All contrasts are reported, whatever they show.** No p-values are treated as confirmatory.
- **Supplementary:** Bayesian mixed logistic regression of correct choice on condition × AI correctness, with
  random intercepts for participant and scenario.
- Code: `scripts/08_analyse.py`, validated on simulated agents (`reports/g7_analysis_validation.md`).

## 7. Exclusions

These are the only exclusion rules:
- the participant failed either of the two instructed-response items;
- the participant did not complete all 20 main scenarios;
- the participant took part in the G8 wording check.

There are no exclusions on response time or answer patterns.

## 8. Sample size and recruitment

- **Target:** 45 included participants, 15 per condition.
- **Platform and eligibility:** Prolific; aged 18 or over; fluent English; laptop or desktop only; Prolific
  approval rate ≥ 95%.
- **Pay:**
  - base £4.50 for a 30-minute estimated median (£9/h), raised if the G8 median time is longer;
  - plus £0.05 per main scenario where the chosen plan has less average waiting (up to £1.00).
- **Stopping rule:** recruit until each condition has 15 included participants, up to 20 sessions per
  condition.
- **Precision:** expected 95% CI half-widths of about ±0.12 (AAR contrast) and ±0.17 (AOR contrast) at 15 per
  condition (simulated, `reports/precision_planning.md`). The pilot estimates effect sizes; it cannot detect
  small effects.

## 9. Known properties and limitations, disclosed before data collection

1. **Outcomes are simulated from calibrated uncertainty, not real.**
   - The intervals passed calibration on two untouched windows: Jul–Aug 0.805 [0.774, 0.833] and Sep–Oct
     0.768 [0.735, 0.801] (80% target, ŷ ≤ 24 h).
   - On real arrivals, the uncertainty barely discriminates between plans. In an earlier build, following the
     display scored 59.4% against 61.6% for always accepting the AI.
   - On these 20 scenarios, the truth label agrees with the better plan on actual arrivals only 40% of the
     time.
   - Claims are about how people use calibrated uncertainty, not about real port performance.
2. **The displays are informative by design.** C3's signal agrees with the truth in 20 of 20 scenarios. C1's
   ideal reader (always accept) scores 70%.
3. **AI errors are over-sampled.** Across the Jul–Oct pool, the AI plan is better on average in 95.5% of
   planning hours; the study uses 30% AI-wrong scenarios.
   - The AI-wrong gaps are small: 0.8–2.3 h on totals of 16–38 h.
4. **History.** SPEC moved from v1.0 to v3.2 before any data from people, with each change logged.
   - The uncertainty method was chosen on Jan–Jun only, by a rule frozen before Jul–Aug was downloaded.
   - The controlled-outcome design (v3.0) and the extended scenario window (v3.1) were each frozen before the
     code or the new data.
   - v3.2 changed wording only, after a simulated walkthrough (`reports/walkthrough_simulated.md`).
5. **The terminal is stylised.** Three berths, fixed handling times by ship length, plans executed in order
   without re-planning, and arrival errors independent across ships.
6. **The point model beats distance-over-speed physics only modestly.** On the same predictions, its average
   error is lower by 1.15 h [95% CI 0.57, 1.73] in Jul–Aug and 1.94 h [1.24, 2.62] in Sep–Oct (MAE 7.47 h vs
   8.62 h in Jul–Aug). An earlier draft wrongly called the difference unclear, from overlapping separate CIs.
7. **Participants are online-panel adults, not professional planners.**
