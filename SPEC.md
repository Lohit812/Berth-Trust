# BerthTrust: build specification (v4.0, frozen 2026-12-03)

**Working title.** *Designing for Appropriate Reliance: Evaluating How Uncertainty Presentation Shapes
Maritime Planners' Use of AI Berth-Scheduling Advice. A pilot.*

This file is the contract for the project. A rule marked **MUST** or **MUST NOT** may change only through a new
version of this file. Each change records the date, the rule and the reason in §9. Results produced under one
version are never silently re-labelled under another.

---

## 0. The one question

> When an AI planner recommends a berth plan, does showing arrival uncertainty help people **follow the plan when
> it is right and override it when it is wrong**? And does it matter whether the uncertainty is shown as **inputs**
> (arrival intervals) or as **consequences** (chance of berth clashes)?

| | Research question |
|---|---|
| RQ1 | Compared with a plan alone (C1), do arrival intervals (C2) or clash risk (C3) improve appropriate reliance? |
| RQ2 | Does consequence uncertainty (C3) beat input uncertainty (C2)? |
| RQ3 | Does any effect show up in the outcome that matters (realised waiting time), not only in reliance rates? |

Anything that does not serve these three questions is out of scope (§3).

---

## 1. What to build (exactly six components)

| ID | Component | Output |
|---|---|---|
| B1 | **Arrival events and prediction snapshots** from public AIS | `data/processed/visits.parquet`, `snapshots.parquet` |
| B2 | **Arrival-time model** with conformal intervals | `models/`, `reports/arrival_model.md` |
| B3 | **Berth planner**: CP-SAT recommended plan, runner-up plan, replay scoring | `src/berthtrust/planner.py` |
| B4 | **Scenario set**: 20 main + 2 practice, from the test month only | `experiment/scenarios.json`, `reports/scenarios.md` |
| B5 | **Experiment app**: one static web page, three conditions, accept-or-switch protocol, data export | `experiment/index.html` |
| B6 | **Analysis pipeline and preregistration**, validated on simulated agents | `analysis/`, `prereg/preregistration.md` |

### Assumptions (stated, not hidden)

| ID | Assumption | Why it is acceptable for a pilot |
|---|---|---|
| A1 | The planner knows which ships will call in the next 72 h (the call list) | Terminals receive line schedules; the study is about *when* ships arrive, not *whether* |
| A2 | The terminal is **stylised**: 3 berths, berths free at stated times | Arrivals and errors are real; berth layout is not. No claim is made about a real terminal |
| A3 | Handling time is fixed by ship length: < 250 m → 12 h; 250–330 m → 16 h; ≥ 330 m → 20 h | Isolates **arrival** uncertainty as the only uncertain factor |
| A4 | A plan is executed as sequenced (no re-planning after arrival) | Makes the commitment decision meaningful; stated in the task instructions |
| A5 | Arrival errors of different ships are independent in the clash-risk simulation | Simplest defensible choice; flagged as a limitation |
| A6 | "Arrival" = start of the first stationary stay inside a container-terminal berth polygon | Same geofences as PortPulse NYC (v0.4.0-enc, frozen) |

---

## 2. How to build

### B1. Arrival events and snapshots

- **MUST** use MarineCadastre 2024 daily GeoParquet (CC0), **2024-01-01 to 2024-10-31**, MD5-verified against the
  server, clipped to AIS types 70–79 within 300 nm of the Ambrose entrance.
- **MUST** split by visit arrival time. Two fixed protocols (v2.0):
  - **Development** (method selection only): fit Jan–Mar, calibrate Apr, evaluate May–Jun.
  - **Final**: train **Jan–Apr**, calibration **May–Jun**, test **Jul–Aug**. July–August was not downloaded or
    looked at before v2.0 was frozen, and is used **once**.
  - **Scenario window (v3.1):** Jul–Oct. Sep–Oct was downloaded only after v3.1 was frozen. G2 is reported
    separately on Sep–Oct as a second held-out check; the models and calibration do not change.
- Visit (arrival) **MUST** be: ship length ≥ 150 m; ≥ 30 consecutive minutes at SOG ≤ 1 kn inside a
  `terminal_berth` polygon of `geofences/v0.4.0-enc`; arrival time = first point of that stay. A new visit starts
  ≥ 12 h after the end of the ship's previous stationary berth stay, and the ship **MUST** have been observed
  outside the harbour polygon within the 72 h before arrival (an observed arrival from sea).
- Snapshot **MUST** be: at a whole clock hour *t*; ship outside the harbour polygon (seaward of the COLREGS line);
  last AIS point ≤ 30 min before *t*; the ship's next visit starts within 72 h of *t* (A1).
- Features **MUST** use only AIS points at or before *t*: distance to Ambrose, SOG (last point, 1 h mean),
  heading alignment toward Ambrose, latitude, longitude, length, draft, hour of day, day of week, physics ETA.
- **MUST** test for leakage: recompute features from data truncated at *t* and assert that they are identical.

### B2. Arrival-time model

- Target: hours from *t* to arrival. Point model **MUST** be XGBoost with absolute-error loss, trained on train
  only. Hyper-parameters **MUST** be chosen by time-ordered cross-validation **inside the train months**.
- Baselines **MUST** be reported: (i) physics ETA = distance / max(SOG, 6 kn) + median train pilotage offset;
  (ii) train median target.
- Intervals **MUST** be split conformal, equal-tailed 80%, with the finite-sample correction. The method is
  chosen from exactly three candidates, by the rule below, on **development data only**:
  - **M1 bin-wise:** signed residuals y − ŷ, quantiles per horizon bin of ŷ ([0,6), [6,12), [12,24], (24,72] h).
  - **M2 normalised:** scores z = (y − ŷ)/σ̂, one pooled set. σ̂(x) = q̂₀.₉₀(x) − q̂₀.₁₀(x) from two XGBoost
    quantile models (train only, point-model hyper-parameters, floor 0.5 h).
  - **M3 normalised by bin:** as M2, but z-quantiles computed separately per horizon bin.
- **Selection rule (frozen before any Jul–Aug data is processed):**
  1. Eligible = passes G2's rules on the development evaluation months (May–Jun, ŷ ≤ 24 h).
  2. Among eligible methods, highest C3 ideal-reader accuracy on the development scenario pool (every May–Jun
     planning hour that passes the B3/B4 discard rules; the pool does not depend on the method).
  3. Ties within 0.02 → narrower mean interval width.
  4. If no method is eligible: stop and report. No fourth method is added.
- Final protocol: refit point and spread models on Jan–Apr (hyper-parameters by time-ordered CV inside Jan–Apr:
  fit Jan→Feb, Jan–Feb→Mar, Jan–Mar→Apr), calibrate the chosen method on May–Jun, score once on Jul–Aug.
- **Precommitment:** the chosen method is not changed after the Jul–Aug test. A G2 failure there is reported as
  final for this pilot.
- The same calibration scores **MUST** drive both C2 (intervals) and C3 (Monte Carlo clash risk: each ship's
  arrival sampled from the chosen method's calibration scores for that ship, rescaled by σ̂ for M2/M3). Both
  displays come from one uncertainty model, so the conditions differ only in **presentation**.

### B3. Berth planner

- A plan = for each of 3 berths, an ordered list of ships. Start time = max(arrival, previous ship's finish on
  that berth, berth free time). Objective = total waiting hours (start − arrival).
- AI plan **MUST** be the CP-SAT optimum under **point predictions** (that is how a naive AI planner behaves).
- Runner-up plan **MUST** be the best point-prediction plan whose planned start differs from the AI plan's by
  ≥ 1 h for at least one ship. If the objective gap between the two is < 0.25 h, the scenario is discarded.
- **Ground truth (v3.0, controlled outcomes):** each plan's *outcome* is its **expected total waiting** under the
  generating distribution. That distribution is the calibrated M3 one: each ship's arrival = ŷ + scale × a score
  drawn from its group's May–Jun calibration scores, independently across ships, **20,000 draws**, seed
  `20261203 + 7`. The display uses its own 2,000-draw estimate with a different seed.
- The AI is *correct* when its plan's expected waiting is ≥ 0.5 h lower than the runner-up's; *wrong* when
  ≥ 0.5 h higher; otherwise the scenario is discarded.
- Replay with **actual** AIS arrivals (A4) is still computed and reported **descriptively only**. It never
  defines correctness, selection or bonuses.
- A brute-force enumerator (all ≤ 2,520 plans for 5 ships on 3 berths) **MUST** be the test oracle for CP-SAT.

### B4. Scenario set

- Planning times **MUST** come from the **scenario window (Jul–Oct) only**. At each whole hour, the 5 eligible ships with the
  smallest ŷ (ŷ ≤ 24 h) form the candidate scenario. Berth free times are drawn from Uniform{0,…,12} h with a
  fixed seed.
- Selection **MUST** use only: AI correct/wrong (expected-waiting truth), the discard rules above, ≤ 1 scenario
  per 12 h window and ≤ 2 scenarios per visit. In v3.0 the truth and the C3 display come from the same
  generating distribution **by design**.
- The C3 display estimate uses **20,000 draws** with its own seed (v3.1 precision fix under G9). That is the point of controlled outcomes, and it is stated in every
  description of the study.
- Final set: **14 AI-correct + 6 AI-wrong (30%)**, sampled at random within those two strata, seed `20261203`.
  Two practice scenarios, drawn at random from the remaining pool, are excluded from analysis.
- After selection only, the report **MUST** state each display's *ideal-reader accuracy* (the share of scenarios
  a reader would get right by always following the display's best-plan signal), so readers can see how much
  information each display carries. This number is never used for selection.

### B5. Experiment app

- One static HTML page plus `scenarios.json`. No server, no login, no tracking. It runs offline.
- Condition is set by URL (`?c=1|2|3`) or assigned at random. Scenario order is randomised per participant. Which
  plan is labelled "A" is counterbalanced.
- Participants are told how plans are judged: "each plan's waiting is averaged over many possible arrival times,
  generated from how accurate past predictions were". The goal and the bonus are less *average* waiting.
- **Accept-or-switch protocol per scenario:** the page shows the ship list, Gantt charts of Plan A and Plan B,
  each plan's planned waiting if ships arrive as predicted, the text "The AI planner recommends Plan X" and the
  condition's display. The participant commits to one plan and rates confidence 1–7.
- Before the main task: instructions, a 3-question comprehension check (repeat until correct) and the 2 practice
  scenarios. Attention: 2 instructed-response items ("select 2 for this question") embedded in the confidence
  scale on two random trials.
- Displays: **C1** point predictions only. **C2** adds each ship's 80% arrival interval as a whisker.
  **C3** adds, for each plan, the chance each ship waits > 1 h, plus expected total waiting with an 80% range.
- No outcome feedback during the task, and **no outcomes anywhere in the participant's page**: the true arrivals
  and realised waiting live only in `analysis/answer_key.json`. Bonuses are computed by the researcher from the
  export.
- Export: one CSV row per scenario (all fields in `analysis/codebook.md`), downloaded by the participant.
  Optionally also POSTed to a URL given as `?sink=`. Nothing personal is collected; an optional `?pid=` is
  stored as given.

### B6. Analysis and preregistration

- Primary measures per participant over the 20 main scenarios:
  - **Appropriate acceptance (AAR)** = accepted the AI plan / AI-correct scenarios (14).
  - **Appropriate override (AOR)** = switched to the alternative / AI-wrong scenarios (6).
  - Outcome measure: expected waiting of the chosen plans (the ground truth above).
  - Over-reliance = 1 − AOR; under-reliance = 1 − AAR.
- Secondary: final accuracy; realised waiting of the chosen plans; agreement with the AI; confidence; time.
- Contrasts: C2 − C1, C3 − C1, C3 − C2. Report mean differences with participant-level bootstrap 95% CIs
  (10,000 resamples). Supplementary: mixed-effects logistic regression with participant and scenario effects.
- The pipeline **MUST** first be run on simulated agents with known reliance parameters and shown to recover them.
- The preregistration **MUST** be filed (OSF or AsPredicted) before the first real participant.

---

## 3. What NOT to build

1. **MUST NOT** model a real terminal's berths, cranes or contracts, or describe the stylised terminal as real.
2. **MUST NOT** add uncertainty in handling times, tides, pilots or cranes. Arrival is the only uncertain factor.
3. **MUST NOT** use deep learning, LLMs, live AIS feeds or external ETA services. XGBoost and conformal are enough.
4. **MUST NOT** add conditions (explanations, SHAP, confidence %, AI "personality"). They confound presentation.
5. **MUST NOT** pre-select the AI's plan, style it more prominently, or use colours that imply a recommendation
   beyond the text "AI recommends Plan X".
6. **MUST NOT** re-plan after arrivals, give outcome feedback mid-task, or let participants edit plans. The choice
   is binary by design.
7. **MUST NOT** build accounts, dashboards, databases or anything that stores personal data.
8. **MUST NOT** hand-pick, edit or "improve" scenarios. Every scenario comes from the selection rule in B4.
9. **MUST NOT** use calibration or test data for any modelling choice, or move days between splits.
10. **MUST NOT** fill missing AIS days or interpolate arrivals. Missing days are reported.

---

## 4. How to evaluate (gates, in order)

| Gate | Check | Pass rule | If it fails |
|---|---|---|---|
| G1 | Data volume | ≥ 300 visits overall and ≥ 60 in the test months (Jul–Aug) | Stop; report the counts; extend the window under a new SPEC version |
| G2 | Interval calibration on test (ŷ ≤ 24 h) | 80% coverage within [0.75, 0.85] overall and [0.70, 0.90] per bin; CIs by visit-level bootstrap | Report the failure. Do **not** retune on test. The study may proceed only with the failure printed in the researcher-facing study description (README, preregistration) and the report. It is **not** shown to participants, because telling them the ranges are miscalibrated would itself change their behaviour |
| G3 | Point accuracy on test | MAE reported for XGBoost, physics ETA and median, with bootstrap CIs | No pass/fail: a negative result is reported as one (as in PortPulse NYC) |
| G4 | Planner correctness | CP-SAT optimum = brute force on every scenario and on 200 random instances | Fix the code; never the test |
| G5 | Scenario pool | ≥ 14 AI-correct and ≥ 6 AI-wrong eligible scenarios | Report; extend the test window under a new SPEC version |
| G6 | App | Every scenario renders in all three conditions; the plans are identical across conditions; a scripted run produces a complete CSV | Fix the app |
| G7 | Analysis | On simulated agents (N = 3,000 per condition) the recovered AAR/AOR are within ±0.03 of the truth | Fix the pipeline |
| G9 | Display–truth consistency (v3.0) | C3's 2,000-draw signal agrees with the 20,000-draw truth in ≥ 95% of selected scenarios | Report; increase display draws (a precision fix, not a design change) |
| G8 | Human pilot | 5 people complete it; median time 20–35 min; no instruction misread twice | Revise wording only, then refreeze |

---

## 5. How NOT to evaluate

1. **MUST NOT** use random (non-chronological) splits, or report any test metric that influenced a modelling choice.
2. **MUST NOT** claim the model "predicts arrivals accurately" without the two baselines beside it.
3. **MUST NOT** treat agreement with the AI as good reliance. Only AAR, AOR and outcomes measure appropriateness.
4. **MUST NOT** make self-reported trust a primary outcome.
5. **MUST NOT** report p-values as confirmatory at pilot size, or test extra contrasts and report only the
   significant ones. All three contrasts are reported, whatever they show.
6. **MUST NOT** exclude participants except by the preregistered rules (failed either instructed-response item,
   incomplete).
7. **MUST NOT** report simulated-agent results as findings about people. They test the code only.
8. **MUST NOT** generalise from students or online participants to professional planners. A practitioner
   think-aloud is qualitative and reported as such.
9. **MUST NOT** compare conditions on different scenario sets, or average over scenarios while ignoring that
   choices are clustered within participants.
10. **MUST NOT** evaluate the interface by whether people "liked" it.

---

## 6. Claims allowed after the pilot

- "In a stylised berth-planning task whose outcomes were simulated from arrival uncertainty calibrated on real AIS
  data (80% coverage on held-out months), condition X was associated with AAR/AOR differences of [estimate,
  95% CI] in a pilot of N participants."
- "Conformal intervals reached [coverage] on a held-out month."

## 7. Claims never allowed

- That any display improves real port operations or planner performance.
- That the model or plans reflect any real terminal.
- That outcomes are real: in v3.0 they are simulated from a calibrated distribution. Real-arrival replays are
  descriptive only. (On real outcomes, the v2.0 build found the displays carried almost no decision-relevant
  signal; that finding is reported alongside any v3.0 result.)
- Any effect claimed as established from this pilot alone.

## 8. Reproducibility

`make all` rebuilds everything from the downloaded data; every random step has a fixed seed; every report is
generated by code (no hand-typed numbers); the downloaded files' MD5s are in `data/manifest/`.

## 10. Simulation study (v4.0): simulated decision-makers instead of people

Recruiting people is not possible for this pilot. The human part is replaced by a **computational experiment**:
simulated decision-makers, defined by explicit models of how a person might use each display, run on the same
20 scenarios with the same ground truth and the same analysis code. The human materials (B5, preregistration,
ethics plan) are kept unchanged for a later human study.

### 10.1 Decision model (fixed)

For each scenario, an agent forms evidence E in hours (positive favours the AI plan) and follows the AI with
probability logistic(b₀ + b·E).

| Condition | Evidence E |
|---|---|
| C1 | d_plan = planned waiting(alt) − planned waiting(AI), the two numbers on screen |
| C2 | w·d_plan + (1 − w)·M. M is the mean over k *mental samples* of W_alt − W_AI, where each ship's arrival is drawn uniformly from its displayed 80% range (a naive reading of a range) and W is total waiting when the plan is replayed |
| C3 | w·d_plan + (1 − w)·(d_exp + ε). d_exp = displayed expected waiting(alt) − displayed expected waiting(AI); ε ~ N(0, σ_read) is reading noise |

- **Heterogeneity:** each agent has b₀ ~ N(B₀, 0.5) and b = B·exp(N(0, 0.3)).
- **Population:** 2,000 agents per condition per cell, each seeing all 20 main scenarios.
- **Seeds:** fixed, derived from 20261203 and the cell index.

### 10.2 Parameter grid (fixed in advance; every cell is reported)

| Parameter | Meaning | Values |
|---|---|---|
| B₀ | Bias towards following the AI (logit) | 0, 1, 2 |
| B | Sensitivity to evidence (per hour) | 0.5, 1, 2, 4 |
| k | Mental samples (C2 only) | 1, 3, 10 |
| σ_read | Reading noise in hours (C3 only) | 0, 1 |
| w | Anchoring on the planned-waiting numbers (C2, C3) | 0, 0.5 |

That gives 144 cells.

### 10.3 Outcomes and pre-specified summaries

- **Per cell and condition:** AAR, AOR, accuracy, and mean expected waiting of the chosen plans.
- **R1:** share of cells where AOR(C3) − AOR(C1) ≥ 0.10 and AAR(C1) − AAR(C3) ≤ 0.10.
- **R2:** the same as R1, for C2.
- **R3:** share of cells where C3 beats C2 on both AOR and accuracy.
- **R4:** share of cells where C2 or C3 has *lower* accuracy than C1 (the displays hurt).
- **R5:** mean expected-waiting difference C3 − C1 and C2 − C1, across cells.
- **R6 (pilot detectability):** in 4 representative cells (B₀ = 1; B ∈ {1, 2}; k = 3; σ_read = 1;
  w ∈ {0, 0.5}), run 200 replications of N = 15 agents per condition through the real analysis code
  (`berthtrust.analysis`, 2,000 bootstrap resamples). Report the share whose 95% CI for AOR(C3) − AOR(C1)
  excludes zero.

### 10.4 Rules

- **MUST NOT** call agents "participants" or "people", or present any number as a finding about humans. Every
  table and figure says *simulated*.
- **MUST NOT** change the model, grid or summaries after seeing results. The full grid is reported, including
  cells where displays hurt.
- **MUST NOT** fit parameters to make an effect appear. No parameter is estimated from any data.
- **Claims allowed:** "Under decision model M with parameters in ranges R, [summary] held in p% of cells."
- **Claims never allowed:** "People / planners / participants did X"; any implied effect size for humans.
- Ethics review and recruitment are not needed for v4.0 (no human participants). The ethics plan applies to the
  later human study.

## 9. Change log

| Version | Date | Change | Reason |
|---|---|---|---|
| 1.0 | 2026-12-03 | Initial freeze | — |
| 1.1 | 2026-12-03 | Visit separation measured from the end of the previous *stationary* berth stay; a visit must be observed arriving from sea within 72 h | v1.0 wording counted ships moving through a berth polygon just before mooring as "already in the berth", rejecting real arrivals, and admitted ships already berthed at data start. Found on the first 12 days, before any model or result existed |
| 1.2 | 2026-12-03 | Outcomes removed from the participant's page; kept in a separate answer key | A static page's source can be read by participants; showing outcomes at the end would have required shipping the answers inside the page |
| 1.3 | 2026-12-03 | Two-stage protocol replaced by one-stage accept-or-switch; RAIR/RSR replaced by AAR/AOR; dominated-plan attention checks replaced by instructed-response items; ideal-reader accuracy reported | The AI plan is optimal under the point predictions that stage 1 shows, so stage-1 choices would almost always agree with the AI, leaving RAIR/RSR undefined. A dominated plan recommended or contrasted by the AI would itself shift trust. Found while designing the app, before any participant |
| 1.4 | 2026-12-03 | Test window extended to May–Jun 2024; bin-wise conformal replaced by normalised (ship-specific) split conformal; precommitment that this is the last uncertainty-model change | (1) G5 failed: May gave 17 of 20 scenarios under the spacing rules; the spec's remedy is a longer test window. (2) On the v1.3 May scenarios, C3's expected-waiting signal favoured the AI plan in every scenario (ideal-reader accuracy 65%, equal to blind acceptance): bin-wise uncertainty is identical for ships at similar horizons, so no display could show *which* ship is risky. **This was observed on test-month scenarios**; the change is structural (uncertainty must depend on the ship), no parameter is chosen on test data, and no further change is allowed |
| 1.5 | 2026-12-03 | Wording only: "the app's study description" in G2's failure rule specified as the researcher-facing description, not the participant screens | v1.4 failed G2 (over-coverage, 0.899). Printing that to participants would confound the manipulation; the rule's intent is disclosure to readers of the study. No model, data or scenario changed |
| 2.0 | 2026-12-03 | Fresh test window Jul–Aug 2024; final split train Jan–Apr / calibration May–Jun / test Jul–Aug; uncertainty method chosen from three named candidates by a frozen rule on development data (fit Jan–Mar, calibrate Apr, evaluate May–Jun); precommitment that Jul–Aug is used once and the method is not changed after it | v1.4 failed G2 on May–Jun after the uncertainty model had already been changed once on those months, so May–Jun could no longer serve as an honest test. They become development data; Jul–Aug, downloaded after this version was frozen, is the new test. The researcher chose to redo the calibration rather than run the study with a disclosed failure |
| 3.0 | 2026-12-03 | Controlled outcomes: correctness = expected waiting under the calibrated M3 distribution (20,000 draws); real-arrival replay descriptive only; participants told plans are judged by average waiting; gate G9 added. Uncertainty method, data splits, planner and scenario rules unchanged | v2.0 met every gate, but on real outcomes the displays carried almost no decision-relevant signal (test pool: C3 signal 59.4% vs always-accept 61.6%). The title's question needs displays that carry signal. The researcher chose controlled outcomes over running as built. Judging by a single random draw was rejected as too noisy; an uncertainty-aware alternative was rejected because it would make the AI wrong in every scenario |
| 3.1 | 2026-12-03 | Scenario window extended to Jul–Oct (Sep–Oct downloaded after this freeze; G2 also reported on Sep–Oct); C3 display draws 2,000 → 20,000 | (1) G5 failed under v3.0: counting uncertainty, the AI plan was the better one on average in 135 of 143 Jul–Aug planning hours, leaving 8 AI-wrong cases, of which the spacing rules admit 4 of 6. The spec's remedy is a longer window. (2) G9 failed narrowly (94% vs 95%) through Monte Carlo noise in one scenario with a 0.55 h gap; G9's rule allows more display draws. Truth, thresholds, quotas and every other rule are unchanged |
| 3.2 | 2026-12-03 | Wording only, after a **simulated** five-persona walkthrough (`reports/walkthrough_simulated.md`): researcher name/contact, purpose, data-use and ethics lines in the consent text (from `experiment/config.json`); time estimate 25 → 25–40 min; "served in the planned order" made explicit; plain-language description of how plans are judged; "waits more than 1 hour *for its berth*"; parallel comprehension options; "Planned waiting (only if every ship arrives exactly as predicted)"; end page says where to send the file; the "busy" label is hidden when too narrow to read. No logic, scenario, measure or display content changed | The walkthrough predicted misreadings (planned vs average waiting; whether late ships keep their slot) and found missing consent elements (who runs the study, contact) and an understated duration. **G8 has not been run**: the walkthrough is not a substitute for five real people |
| 4.0 | 2026-12-03 | Human data collection replaced by a computational experiment with simulated decision-makers (§10): decision models per condition, a fixed 144-cell parameter grid, pre-specified summaries R1–R6, and rules on claims. Scenarios, truth, displays and analysis code unchanged | The researcher cannot recruit participants. Simulation gives an honest, reproducible test of *when* each display could help under explicit assumptions about human cognition. Human validation remains the next study |
