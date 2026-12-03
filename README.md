# BerthTrust

**When could showing arrival uncertainty help people override an AI berth plan that is wrong?** This is a
computational experiment. The ships, planning situations and uncertainty come from real AIS data for the Port
of New York and New Jersey (Jan–Oct 2024), and each plan's outcome is its expected waiting under that calibrated
uncertainty. The human part is **simulated**: decision-makers defined by explicit, pre-specified models of how a
person might use each display (SPEC v4.0 §10). A complete human-study package (app, preregistration, ethics plan)
is included for later validation with real people.

The rules for what to build, how to build it, how to evaluate it, and what not to build or evaluate are in
[`SPEC.md`](SPEC.md) (v4.0). Every deviation from v1.0 is in its change log, with the reason. The git history
shows each spec version committed before the data it governs was processed.

**Start here:** [`notebooks/BerthTrust_end_to_end.ipynb`](notebooks/BerthTrust_end_to_end.ipynb) explains the
whole project in plain language, with charts, for readers with no background in shipping or statistics.

## What is built

| Part | What it does | Output |
|---|---|---|
| Arrivals | 1,519 container-terminal arrivals from 305 days of MD5-verified AIS, using the frozen PortPulse NYC geofences | `reports/data_report.md` |
| Arrival model | XGBoost time-to-arrival plus ship-specific conformal 80% intervals (method M3, chosen on development data only). Train Jan–Apr, calibrate May–Jun, test Jul–Aug, second check Sep–Oct | `reports/method_selection.md`, `reports/arrival_model.md` |
| Berth planner | CP-SAT optimum under point predictions (the "AI plan") and runner-up plan; CP-SAT checked against brute force | `src/berthtrust/planner.py` |
| Ground truth | Each plan's expected total waiting over 20,000 arrival draws from the calibrated distribution. Replays with actual arrivals are descriptive only | `analysis/answer_key.json` |
| Scenarios | 20 main (14 AI-correct, 6 AI-wrong) + 2 practice, selected by fixed rules from Jul–Oct only | `reports/scenarios.md` |
| Experiment | One offline HTML page: consent, instructions, comprehension check, practice, 20 scenarios, exit questions, CSV export. Conditions C1/C2/C3 | `experiment/index.html` |
| Analysis | AAR/AOR per participant, bootstrap contrasts, mixed model; validated on simulated agents | `scripts/08_analyse.py` |
| Preregistration | Draft: hypotheses, measures, exclusions, sample size, disclosed limitations | `prereg/preregistration.md` |

## Gates (SPEC §4)

| Gate | Result |
|---|---|
| G1 data volume | **Pass**: 1,519 visits; 323 in Jul–Aug, 282 in Sep–Oct |
| G2 interval calibration | **Pass** on untouched Jul–Aug: coverage 0.805 [95% CI 0.774, 0.833] for ŷ ≤ 24 h (0.847 / 0.809 / 0.796 by horizon). **Also passes** on a second untouched window, Sep–Oct: 0.768 [0.735, 0.801] |
| G3 point accuracy | Reported: model MAE 7.47 h vs physics 8.62 h (Jul–Aug, ŷ ≤ 24 h). Paired comparison on the same predictions: the model is better by 1.15 h [95% CI 0.57, 1.73] in Jul–Aug and 1.94 h [1.24, 2.62] in Sep–Oct. (An earlier version of this README wrongly called the difference unclear, from overlapping separate CIs; corrected 2026-12-03) |
| G4 planner | **Pass**: CP-SAT = brute force on 200 random instances and on every scenario |
| G5 scenario pool | **Pass**: 247 eligible planning hours (236 AI-correct, 11 AI-wrong); quotas filled |
| G6 app | **Pass**: scripted run of all three conditions; plans identical across conditions; complete CSV |
| G7 analysis | **Pass**: recovers simulated AAR/AOR within 0.01 of the truth (tolerance 0.03) |
| G9 display–truth consistency | **Pass**: the C3 signal agrees with the truth in 20 of 20 scenarios |
| G8 human pilot | **Replaced** by the simulation study (SPEC v4.0). A simulated five-persona walkthrough led to wording-only fixes to the human-study app (v3.2). G8 remains the first step of any later human study |

## Simulation results (SPEC v4.0 §10; simulated decision-makers, not people)

The protocol was frozen in commit `14ee5b8` before any simulation code was written. There are 144 parameter
cells × 3 conditions × 2,000 agents × 20 scenarios. Full results are in `reports/simulation_study.md` and
`reports/simulation_grid.csv`.

| Pre-specified summary | Result |
|---|---|
| R1: clash-risk display (C3) raises appropriate override by ≥ 0.10 over plan-only (C1) while costing ≤ 0.10 appropriate acceptance | 95% of cells |
| R2: the same for arrival ranges (C2) | 46% of cells |
| R3: C3 beats C2 on both override and accuracy | 56% of cells |
| R4: a display *lowers* accuracy below C1 | C2 in 32% of cells; C3 in 0% |
| R5: change in expected waiting of chosen plans vs C1 | C2 −0.04 h; C3 −0.22 h per scenario |
| R6: a 45-person pilot detects the C3 − C1 override gain (4 representative cells) | in 94.5–100% of 200 simulated pilots |

**What the model implies.** These are conditional statements, to be tested with people:

1. **Showing consequences (C3) is the robust choice.** In this model it never lowers accuracy and usually raises
   appropriate override substantially (mean AOR 0.51 vs 0.09 in C1).
2. **Showing arrival ranges (C2) is risky.** It raises overrides, but also overrides of *good* plans (mean AAR
   0.80 vs 0.92). Its accuracy gain depends on how many outcomes a person mentally simulates: −0.03 with one,
   +0.08 with ten.
3. **Anchoring on the planned-waiting numbers decides the size of the effect.** With anchoring w = 0.5, C3's
   override gain falls by more than half (55–60%). C2 then slightly beats it on override at every sensitivity
   level, though not on accuracy.
4. **The outcome gains are small** (under 0.25 h per scenario), because the AI's errors in this task are small
   (0.8–2.3 h). The value lies in reliance, not in hours saved.

So a human study should *measure* anchoring and mental-simulation depth, not just compare conditions. That is a
concrete design for the first PhD study.

## What the displays can and cannot tell people

These numbers are reported after selection and were never used for it.

- **Main scenarios:** always accepting the AI scores 70%; following C3's lower-expected-waiting signal scores
  100%. C2 holds the same information, but people must work out the consequences themselves (RQ2).
- **Bad AI plans are rare:** across the whole Jul–Oct pool, the AI plan is the better one on average in 95.5% of
  planning hours. The study over-samples AI errors to 30% so that overrides can be measured.
- **The AI-wrong gaps are small:** 0.8–2.3 h of expected waiting, on totals of 16–38 h.
- **On real outcomes the displays barely help.** In the v2.0 build, scored on real arrivals, following the
  display scored 59.4% against 61.6% for always accepting (Jul–Aug pool). On the 20 v3.1 scenarios, the truth
  label agrees with the better plan on actual arrivals only 40% of the time. Calibrated ranges from public AIS
  are honest but wide, so they say *how much* uncertainty there is, not *which* ship will deviate. That is why
  the study uses controlled outcomes, and why its claims are about people's use of calibrated uncertainty, not
  about real port performance.

## Run it

```bash
pip install -r requirements.txt
make data        # download + clip 305 AIS days (~83 GB transferred, ~400 MB kept, 2–4 h), MD5-verified
make build       # arrivals -> model -> scenarios -> app -> simulation study (gate reports)
make test        # unit tests, leakage test, app run (G6), analysis validation (G7)
```

### Running the later human study

1. Host `experiment/index.html` anywhere static (GitHub Pages, a university server), or send the file.
2. Give each participant a link with a condition, for example `index.html?c=2&pid=<id>`. Rotate `c=1,2,3`, or
   leave it out to randomise in the browser. Optional parameters:
   - `&cc=<completion code>` for Prolific;
   - `&bonus=<text>` to describe the bonus;
   - `&sink=<URL>` to POST the CSV to a collection endpoint you control (for example a Google Apps Script web
     app).
3. Participants download a CSV at the end. Put all CSVs in one folder and run
   `python scripts/08_analyse.py <folder>`, which writes `reports/pilot_results.md`.
4. Bonuses: join each CSV to `analysis/answer_key.json`. A scenario earns the bonus when the chosen plan has the
   lower expected waiting (`ai_outcome` vs `ru_outcome`).

Before the first participant, follow `prereg/filing_guide.md` in order:
1. Get ethics review (`prereg/ethics_plan.md`) and fill `experiment/config.json` (your email and the ethics
   line).
2. Run the five-person check G8.
3. Publish the repository.
4. File `prereg/preregistration.md`.
5. Launch.

## Not claimed

- **Decision-makers are simulated.** No result is a finding about people: each is a consequence of decision
  model M under stated parameter ranges (SPEC §10.4).
- **The terminal is stylised**, and outcomes are simulated from calibrated uncertainty.
- **Nothing here shows that a display improves real port operations.**
- **The arrival model beats simple physics only modestly** (by 1–2 h of average error), and the study does not depend on it.

See SPEC §6–7 and §10.4.

## Data

MarineCadastre AIS 2024 (NOAA Office for Coastal Management / BOEM; USCG NAIS), CC0 1.0. Citation: Martin, D.
R., Brass, J., Dornback, M., Fontenault, J. (2025). *Nationwide Automatic Identification System 2024.* NOAA
Office for Coastal Management. The per-day MD5s are in `data/manifest/`. Geofences: PortPulse NYC
`v0.4.0-enc` (frozen; SHA-256 `e51aad09…f8d74a917036c4d3530564fc1b1607`).
