# BerthTrust

**Does showing arrival uncertainty help people know when to override an AI berth plan?** This is a pilot study
package built on real AIS data from the Port of New York and New Jersey. It goes from raw ship tracks to a
ready-to-run online experiment and its analysis.

The rules for what to build, how to build it, how to evaluate it, and what not to build or evaluate are in
[`SPEC.md`](SPEC.md) (v2.0). Every deviation from v1.0 is in its change log, with the reason. The git history
shows that v2.0 and the method choice were committed before any July–August data was processed.

## What is built

| Part | What it does | Output |
|---|---|---|
| Arrivals | 1,237 container-terminal arrivals detected from 244 days of MD5-verified AIS (Jan–Aug 2024), using the frozen PortPulse NYC geofences | `reports/data_report.md` |
| Arrival model | XGBoost time-to-arrival with ship-specific conformal 80% intervals (method M3, chosen on development data only). Train Jan–Apr, calibrate May–Jun, test Jul–Aug (used once) | `reports/method_selection.md`, `reports/arrival_model.md` |
| Berth planner | CP-SAT optimum under point predictions (the "AI plan"), runner-up plan, replay with actual arrivals, clash-risk simulation; CP-SAT checked against brute force | `src/berthtrust/planner.py` |
| Scenarios | 20 main (14 AI-correct, 6 AI-wrong) + 2 practice, selected by fixed rules from Jul–Aug only | `reports/scenarios.md` |
| Experiment | One offline HTML page: consent, instructions, comprehension check, practice, 20 scenarios, exit questions, CSV export. Conditions C1/C2/C3 | `experiment/index.html` |
| Analysis | AAR/AOR per participant, bootstrap contrasts, mixed model; validated on simulated agents | `scripts/08_analyse.py` |
| Preregistration | Draft with hypotheses, measures, exclusions, sample size and disclosed limitations | `prereg/preregistration.md` |

## Gates (SPEC §4), on the untouched July–August test months

| Gate | Result |
|---|---|
| G1 data volume | **Pass**: 1,237 visits; 323 in the test months |
| G2 interval calibration | **Pass**: coverage 0.805 [95% CI 0.774, 0.833] for ŷ ≤ 24 h; by horizon 0.847 (0–6 h), 0.809 (6–12 h), 0.796 (12–24 h) |
| G3 point accuracy | Reported: model MAE 7.47 h [6.38, 8.55] vs physics 8.62 h [7.01, 10.23] for ŷ ≤ 24 h. CIs overlap: not clearly better than physics |
| G4 planner | **Pass**: CP-SAT = brute force on 200 random instances and on every scenario |
| G5 scenario pool | **Pass**: 138 eligible planning hours (85 AI-correct, 53 AI-wrong); quotas filled |
| G6 app | **Pass**: scripted run of all three conditions; plans identical across conditions; complete CSV |
| G7 analysis | **Pass**: recovers simulated AAR/AOR within 0.01 of the truth (tolerance 0.03) |
| G8 human pilot | **Not run**: needs 5 real people (your step) |

## Main finding of the build: calibrated arrival uncertainty barely discriminates between plans

These numbers are reported after selection and were never used for it.

| Data | Always accept the AI | Follow C3's lower-expected-waiting signal |
|---|---|---|
| Development pool (May–Jun, 109 planning hours) | 63.3% | 64.2% |
| Test pool (Jul–Aug, 138 planning hours) | 61.6% | 59.4% |
| The 20 main scenarios | 70% | 65% |

- **On the test pool, the C3 signal can't tell good plans from bad ones.** It flags 11 of 53 bad AI plans (21%)
  and wrongly flags 14 of 85 good ones (16%).
- **A development-only probe** (`scripts/11_dev_robust_probe.py`) made the alternative the uncertainty-aware
  plan (minimum expected waiting). It was realised-better in only 53.5% of 101 decisive cases, with a mean gain
  of −0.32 h.
- **The likely reason:** the calibrated intervals are honest but wide (mean 15.7 h at 6–12 h out; 30.7 h at
  12–24 h) and similar across ships. They say *how much* uncertainty there is, not *which* ship will deviate.

**What this means for the study:** as built, it tests whether uncertainty displays change reliance when they
carry almost no decision-relevant signal. That is a legitimate question, but not the one the title promises. See
`prereg/preregistration.md` §2.

## Run it

```bash
pip install -r requirements.txt
make data        # download + clip 244 AIS days (~66 GB transferred, ~320 MB kept, 1.5–3 h), MD5-verified
make build       # arrivals -> model -> scenarios -> app (gates G1-G5 reports)
make test        # unit tests, leakage test, app run (G6), analysis validation (G7)
```

### Running the study

1. Host `experiment/index.html` anywhere static (GitHub Pages, a university server), or send the file.
2. Give each participant a link with a condition, for example `index.html?c=2&pid=<id>`. Rotate `c=1,2,3`, or
   leave it out to randomise in the browser. Optional parameters:
   - `&cc=<completion code>` for Prolific;
   - `&bonus=<text>` to describe the bonus;
   - `&sink=<URL>` to POST the CSV to a collection endpoint you control (for example a Google Apps Script web
     app).
3. Participants download a CSV at the end. Put all CSVs in one folder and run
   `python scripts/08_analyse.py <folder>`, which writes `reports/pilot_results.md`.
4. Bonuses: join each CSV to `analysis/answer_key.json`. A scenario earns the bonus when the chosen plan's
   realised waiting is the lower one.

Before the first participant:
- file `prereg/preregistration.md`;
- check ethics requirements for your venue;
- run 5 people as gate G8 and change wording only.

## Not claimed

The terminal is stylised. Nothing here shows that a display improves real port operations. The model does not
beat simple physics with confidence. With this data the displays carry almost no decision-relevant signal (see
above). See SPEC §6–7.

## Data

MarineCadastre AIS 2024 (NOAA Office for Coastal Management / BOEM; USCG NAIS), CC0 1.0. Citation: Martin, D.
R., Brass, J., Dornback, M., Fontenault, J. (2025). *Nationwide Automatic Identification System 2024.* NOAA
Office for Coastal Management. The per-day MD5s are in `data/manifest/`. Geofences: PortPulse NYC
`v0.4.0-enc` (frozen; SHA-256 `e51aad09…f8d74a917036c4d3530564fc1b1607`).
