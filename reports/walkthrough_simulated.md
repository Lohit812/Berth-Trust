# Simulated five-persona walkthrough (before gate G8)

**This is not gate G8 and contains no data from people.** Claude stepped through every screen of
`experiment/index.html` in all three conditions, reading each as five realistic participant types. It recorded
where each would likely stumble, and estimated reading time from word counts. The purpose is to fix obvious
wording problems so that the real five-person pilot (G8) tests a cleaner page. Every prediction below is an
expert estimate to be checked against real people.

## Method

- **What was read:** screen text captured from the built page with headless Chrome (`scripts/12_capture_screens.py`; screenshots in `reports/walkthrough_screens/`).
  - Welcome: 140 words.
  - Instructions: 197 (C1), 211 (C2), 246 (C3) words.
  - Comprehension check: 90 words.
  - One scenario screen: 211–263 words, mostly numbers.
- **Time model:** reading speed per persona, plus a skim of about 25% of each scenario screen, a per-decision
  time, and 2.5 min for exit questions. Assumptions are in the table.

## Personas and predicted experience (before the fixes)

| Persona | Reading (wpm) / decision (s) | Predicted total | Most likely stumble |
|---|---|---|---|
| P1 Logistics master's student, Chennai, English as a second language | 150 / 70 | ~39–41 min | Reads "planned waiting" as the score that decides the bonus; in C1/C2 that number always favours the AI plan |
| P2 Container-terminal planner, 8 years | 200 / 45 | ~27–29 min | Assumes a ship that arrives early can jump the queue, as in real terminals. The rule that plans are followed in order was implied, not stated |
| P3 Online panel, comfortable with statistics | 240 / 40 | ~24–25 min | Third comprehension answer guessable: the correct option was the only long one |
| P4 Online panel, low numeracy, fast | 220 / 25 | ~19–20 min | Skips the instructions on how plans are judged; in C3 unsure whether "% waits" means waiting for the berth or waiting at sea |
| P5 Operations manager, 58, careful reader | 130 / 90 | ~48–50 min | Feels misled by "about 25 minutes"; at the end, does not know where to send the file ("as instructed", with no instructions) |

## Issues found and what was done (SPEC v3.2, wording only)

| # | Issue | Fix applied |
|---|---|---|
| 1 | Consent text did not say who runs the study, its purpose, or how to make contact | Researcher name, purpose and contact added (from `experiment/config.json`) |
| 2 | Consent did not say what data are kept or how they may be shared | Lists exactly what is recorded; says anonymous answers may appear in papers and public data |
| 3 | No ethics line | `__ETHICS__` placeholder in the consent text, filled from `config.json` once review is obtained |
| 4 | "About 25 minutes" understates the time for careful and ESL readers (estimated 40–50 min) | "About 25–40 minutes; take the time you need" |
| 5 | "Planned waiting" could be mistaken for the scoring criterion | "Planned waiting (only if every ship arrives exactly as predicted)" |
| 6 | Order rule not explicit (P2) | New bullet: "Ships are served in the planned order on each berth, even if a later ship happens to arrive first" |
| 7 | How plans are judged was abstract ("generated from how accurate past predictions were") | "We replay it thousands of times with arrival times that vary as much as real ships' do, and take its average total waiting" |
| 8 | C3 "% waits more than 1 hour" ambiguous | "…waits more than 1 hour **for its berth**" (instructions and legend) |
| 9 | Comprehension Q3 guessable by length | Options made parallel: "The one the AI recommends / The one with less waiting on average / The one that uses berth 1 the most" |
| 10 | End page: "send the file to the researcher as instructed" with no instructions | "Email the file to <contact>, or upload it where your study link told you to" |
| 11 | "busy" label clipped to "bus" on narrow bars | Label hidden when the bar is too narrow to fit it |
| 12 | Scenario count said "22 short scenarios" | "20 scenarios (plus 2 practice ones)" |

## Not fixed: these would change the procedure, so they need a decision informed by G8

- **No comprehension question on the condition's display.** A fourth question (for example, "What does the
  arrival range mean?") would show whether C2/C3 participants understood their display. Adding it changes the
  protocol, so it needs a new SPEC version.
- **Gantt text is small on laptops** (11–12 px). Check during G8 whether anyone zooms in or misreads it.
- **The alternative is described as "the best alternative it found"**, which may itself nudge people towards
  the AI. This is the same in all conditions, so it is not a confound, but it is worth noticing in G8
  think-alouds.

## The real G8 (your step)

Who and how:
- **Who:** 5 people outside the project, mixed like the personas: at least 1 non-native English speaker,
  1 person from logistics, and 1 person not comfortable with numbers.
- **Conditions:** give them different conditions (`?c=1`, `?c=2`, `?c=3`, `?c=3`, `?c=2`).
- **Setting:** a video call with screen sharing, or sitting beside them. Say: "Please think aloud as you go. I
  can't help until you finish."

Record:
- start and end times;
- every point where they hesitate, re-read or ask a question;
- how many attempts the comprehension check took;
- in two scenarios, ask afterwards: "Why that plan?"

Pass rule (SPEC G8):
- all 5 finish;
- median time 20–35 min;
- no instruction misread by 2 or more people.

If a misreading repeats, change only the wording, rebuild, and log a new SPEC version. These 5 sessions are
never analysed.
