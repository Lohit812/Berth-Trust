# BerthTrust

**Does showing arrival uncertainty help people know when to override an AI berth plan?** This is a pilot study
package built on real AIS data from the Port of New York and New Jersey. It goes from raw ship tracks to a
ready-to-run online experiment and its analysis.

The rules for what to build, how to build it, how to evaluate it, and what not to build or evaluate are in
[`SPEC.md`](SPEC.md) (v1.5). Every deviation from v1.0 is in its change log, with the reason.

## What is built

| Part | What it does | Output |
|---|---|---|
| Arrivals | 914 container-terminal arrivals detected from 182 days of MD5-verified AIS (Jan–Jun 2024), using the frozen PortPulse NYC geofences | `reports/data_report.md` |
| Arrival model | XGBoost time-to-arrival with ship-specific conformal 80% intervals; train Jan–Mar, calibrate Apr, test May–Jun | `reports/arrival_model.md` |
| Berth planner | CP-SAT optimum under point predictions (the "AI plan"), runner-up plan, replay with actual arrivals, clash-risk simulation; CP-SAT checked against brute force | `src/berthtrust/planner.py` |
| Scenarios | 20 main (14 AI-correct, 6 AI-wrong) + 2 practice, selected by fixed rules from the test months only | `reports/scenarios.md` |
| Experiment | One offline HTML page: consent, instructions, comprehension check, practice, 20 scenarios, exit questions, CSV export. Conditions C1/C2/C3 | `experiment/index.html` |
| Analysis | AAR/AOR per participant, bootstrap contrasts, mixed model; validated on simulated agents | `scripts/08_analyse.py` |
| Preregistration | Draft with hypotheses, measures, exclusions, sample size and disclosed limitations | `prereg/preregistration.md` |

## Gates (SPEC §4)

| Gate | Result |
|---|---|
| G1 data volume | **Pass**: 914 visits; 304 in the test months |
| G2 interval calibration | **FAIL**: coverage 0.899 for ŷ ≤ 24 h (rule 0.75–0.85); too wide for ships < 12 h out. Disclosed; not retuned (precommitment, SPEC v1.4) |
| G3 point accuracy | Reported: model MAE 6.68 h vs physics 7.52 h (CIs overlap) for ŷ ≤ 24 h. Not clearly better than physics |
| G4 planner | **Pass**: CP-SAT = brute force on 200 random instances and on every scenario |
| G5 scenario pool | **Pass**: 109 eligible planning hours (69 correct, 40 wrong); quotas filled |
| G6 app | **Pass**: scripted run of all three conditions; plans identical across conditions; complete CSV |
| G7 analysis | **Pass**: recovers simulated AAR/AOR within 0.005 of the truth (tolerance 0.03) |
| G8 human pilot | **Not run**: needs 5 real people (your step) |

**Information in the displays** (reported after selection, never used for it): always accepting the AI scores
70%; following C3's expected-waiting signal scores 85%. C3 flags 3 of the 6 bad AI plans and never flags a good
one.

## Study description (researcher-facing; required by G2's failure rule)

On the held-out months, the 80% intervals shown in C2 and used for C3's clash risk covered 89.9% of actual
arrivals for ships predicted within 24 h. Coverage was 96.0% for ships 0–6 h out and 92.0% for 6–12 h, against
a target of 80%. **The displays overstate uncertainty for ships close to port.** Any result from this study must
be read with that in mind. See `prereg/preregistration.md` §8 for all disclosed limitations.

## Run it

```bash
pip install -r requirements.txt
make data        # download + clip 182 AIS days (~47 GB transferred, ~230 MB kept, 1–2 h), MD5-verified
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
beat simple physics with confidence. See SPEC §6–7.

## Data

MarineCadastre AIS 2024 (NOAA Office for Coastal Management / BOEM; USCG NAIS), CC0 1.0. Citation: Martin, D.
R., Brass, J., Dornback, M., Fontenault, J. (2025). *Nationwide Automatic Identification System 2024.* NOAA
Office for Coastal Management. The per-day MD5s are in `data/manifest/`. Geofences: PortPulse NYC
`v0.4.0-enc` (frozen; SHA-256 `e51aad09…f8d74a917036c4d3530564fc1b1607`).
