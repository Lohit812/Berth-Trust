# BerthTrust

**Does showing arrival uncertainty help people know when to override an AI berth plan?** This is a pilot study
package. The ships, planning situations and uncertainty come from real AIS data for the Port of New York and New
Jersey (Jan–Oct 2024). Each plan's outcome is its expected waiting under that calibrated uncertainty (controlled
outcomes).

The rules for what to build, how to build it, how to evaluate it, and what not to build or evaluate are in
[`SPEC.md`](SPEC.md) (v3.1). Every deviation from v1.0 is in its change log, with the reason. The git history
shows each spec version committed before the data it governs was processed.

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
| G3 point accuracy | Reported: model MAE 7.47 h [6.38, 8.55] vs physics 8.62 h [7.01, 10.23] (ŷ ≤ 24 h). CIs overlap: not clearly better than physics |
| G4 planner | **Pass**: CP-SAT = brute force on 200 random instances and on every scenario |
| G5 scenario pool | **Pass**: 247 eligible planning hours (236 AI-correct, 11 AI-wrong); quotas filled |
| G6 app | **Pass**: scripted run of all three conditions; plans identical across conditions; complete CSV |
| G7 analysis | **Pass**: recovers simulated AAR/AOR within 0.01 of the truth (tolerance 0.03) |
| G9 display–truth consistency | **Pass**: the C3 signal agrees with the truth in 20 of 20 scenarios |
| G8 human pilot | **Not run**: needs 5 real people (your step). A *simulated* five-persona walkthrough led to wording-only fixes (SPEC v3.2, `reports/walkthrough_simulated.md`) |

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

The terminal is stylised and outcomes are simulated from calibrated uncertainty. Nothing here shows that a
display improves real port operations. The model does not beat simple physics with confidence. See SPEC §6–7.

## Data

MarineCadastre AIS 2024 (NOAA Office for Coastal Management / BOEM; USCG NAIS), CC0 1.0. Citation: Martin, D.
R., Brass, J., Dornback, M., Fontenault, J. (2025). *Nationwide Automatic Identification System 2024.* NOAA
Office for Coastal Management. The per-day MD5s are in `data/manifest/`. Geofences: PortPulse NYC
`v0.4.0-enc` (frozen; SHA-256 `e51aad09…f8d74a917036c4d3530564fc1b1607`).
