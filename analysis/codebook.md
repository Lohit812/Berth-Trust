# Codebook: exported trial CSV (one row per scenario shown)

Written by `experiment/index.html`. One file per session, named `berthtrust_<session>.csv`.

| Column | Type | Meaning |
|---|---|---|
| `session` | text | Random 16-hex-digit ID created in the browser. Not linked to any person |
| `pid` | text | Optional participant ID passed as `?pid=` (for example a Prolific ID); empty otherwise |
| `condition` | 1, 2, 3 | C1 plan only; C2 + arrival intervals; C3 + clash risk |
| `condition_source` | `url` or `random` | Whether the condition came from `?c=` or was drawn in the browser |
| `version` | text | Scenario-set version (`berthtrust-3.0`) |
| `trial_index` | integer | Position in the session (practice trials first) |
| `scenario_id` | text | `P01`–`P02` practice, `S01`–`S20` main. Joins to `answer_key.json` |
| `practice` | true/false | Practice trials are excluded from analysis |
| `ai_label` | A/B | Which label the AI-recommended plan had on screen (randomised per trial) |
| `ai_position` | left/right | Where the AI plan was shown |
| `choice` | A/B | Plan the participant committed to |
| `followed_ai` | true/false | `choice == ai_label` |
| `confidence` | 1–7, empty | Confidence in the choice; empty on instructed-response trials |
| `instructed_item` | true/false | This trial's confidence question was an instructed-response item ("select 2") |
| `instructed_pass` | true/false, empty | Selected 2 on an instructed-response item |
| `rt_choice_ms` | integer | Time from screen display to first plan selection |
| `rt_total_ms` | integer | Time from screen display to pressing Next |
| `timestamp` | ISO time | When the trial was submitted |
| `comprehension_attempts` | integer | Attempts needed to pass the 3-question check |
| `started` | ISO time | Session start |
| `experience` | text | Port, shipping or logistics planning experience (4 levels) |
| `stats_comfort` | 1–5 | Comfort with probabilities and statistics |
| `trust_overall` | 1–7 | Overall trust in the AI planner (secondary, never primary) |
| `how_decided` | text | Optional free text |

## Derived in analysis (from `answer_key.json`)

| Variable | Definition |
|---|---|
| `label` | `ai_correct` if the AI plan's expected waiting (20,000 draws from the calibrated arrival distribution) is ≥ 0.5 h lower than the alternative's, `ai_wrong` if ≥ 0.5 h higher (SPEC v3.0) |
| `correct` | Followed the AI when `ai_correct`, or switched when `ai_wrong` |
| `outcome_wait_h` | Expected total waiting of the chosen plan (the ground truth). Replays with actual AIS arrivals are in the answer key as `*_actual_descriptive`, never used for scoring |
| **AAR** | Per participant: share of AI-correct scenarios where they followed the AI |
| **AOR** | Per participant: share of AI-wrong scenarios where they switched |
