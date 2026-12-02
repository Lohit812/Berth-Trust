# Ethics plan: BerthTrust pilot

> **Status (SPEC v4.0):** the current study uses simulated decision-makers only, so ethics review is not needed.
> This plan applies to the later human validation study.


*Researched 2026-12-03. This is not legal advice; requirements change, so confirm with the venue and the review
body before collecting data.*

## The situation

- **Who and where:** an independent researcher in India with no current university affiliation.
- **The study:** an anonymous online decision task with adults (about 25–40 minutes; choices, confidence,
  timings and four exit questions; no names, contact details or sensitive topics).
- **Risk level:** minimal by any common definition.
- **Why do it properly:** the results are meant for a PhD application, a preprint and possibly a later paper.
  Retroactive ethics approval is generally not possible, so the review route has to be settled **before** the
  first real participant.

## What the likely venues require

| Venue | Requirement |
|---|---|
| arXiv preprint | No formal ethics requirement; include an ethics statement anyway (see the end of this file) |
| ACM CHI 2027 Posters (4 pages, non-archival; deadline 21 Jan 2027 AoE) | Research with human participants must comply with the ethics review requirements of the authors' own research environment, and authors must submit a short note to reviewers explaining that context |
| Journals in operations, transport and HCI | Commonly require either a statement that an IRB or equivalent body oversaw the work, or an explanation of why no review was done, plus a statement on consent |
| Prolific (recruitment) | Prolific supplies information for IRB applications, but the researcher's own ethics committee decides what is required. Pay: minimum £6 / $8 per hour, £9 / $12 recommended; a bonus cannot be used to reach the minimum, and the rate is judged on actual median completion time |

## Options, in order of preference

1. **A faculty collaborator's institutional review.** This is the strongest route. Approach either a target PhD
   supervisor (TUM–Oxford, NTNU, Chalmers, PolyU, TU Delft) or your UMich-Dearborn project supervisor as a
   co-investigator.
   - They submit the protocol to their board, usually as exempt or minimal-risk review.
   - This also gives you a referee who has seen your research work.
   - Note that many universities do not review studies by alumni or other unaffiliated people, so an inside
     collaborator is normally required.
2. **An independent registered review board in India.** The Centre for Media Studies IRB (New Delhi) reviews
   non-clinical research and evaluation protocols. It is registered under international registration number
   IRB00006230 (organisation IORG005178), and its published fee is INR 25,000 + 18% GST for institutions and
   professionals.
   - Expect to submit the protocol, the consent text and the data-protection plan.
   - Confirm the current fee and turnaround with them first.
3. **No formal review: preprint only.** Possible for arXiv, but it limits where results can later appear, and
   reviewers may question it. If used, state plainly that no review was obtained and why, and keep the study
   exactly as preregistered.

**Recommendation:** start with option 1 this week. A short email to your UMich-Dearborn supervisor or one target
professor, with the README and this plan attached, also counts as outreach. If no collaborator agrees within
about two weeks, use option 2.

## What any reviewer will ask for (already in the repo)

| Item | Where |
|---|---|
| Protocol and procedures | `SPEC.md`, `prereg/preregistration.md` |
| Consent text | Welcome screen of `experiment/index.html` (researcher, purpose, duration, data kept, voluntary participation, withdrawal, contact, ethics line) |
| Materials | `experiment/index.html` (the actual page) |
| Data protection | No identifiers collected; a random session ID; an optional Prolific ID is kept only to pay bonuses and is removed before data are shared; files are stored encrypted on your laptop; public data are anonymous |
| Risk assessment | Minimal: no deception about the task, no sensitive topics, no vulnerable groups (18+ only) |
| Payment | Prolific: base £4.50 for a 30-minute estimated median (£9/h), plus up to £1.00 bonus (£0.05 per main scenario where the chosen plan has less average waiting). Adjust the base if the G8 median time is higher |

## Draft ethics statement (for the preprint or paper)

> The study was a minimal-risk online decision task with adults. [It was reviewed and approved by <board>,
> reference <number>.] Participants gave informed consent on the first screen, could stop at any time, and
> were paid at least £9 per hour, plus a performance bonus. No personally identifying information was
> collected. The materials, preregistration and analysis code are public at <link>.

**Before the first participant:** put the review body's name and approval number into
`experiment/config.json` (the `ethics` field), then rebuild with `make build`.
