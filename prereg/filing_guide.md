# Filing guide

> **Status (SPEC v4.0):** this guide is for the later human study. The simulation study is not preregistered
> retrospectively. Its protocol's timestamp is the git commit `14ee5b8` (frozen before running). Cite that commit,
> and publish the repository so the history is visible.


## Order of steps (do not swap these)

1. **Ethics review** (`prereg/ethics_plan.md`). Put the approval line into `experiment/config.json` → `ethics`,
   add your email to `contact`, then run `make build`. The build warns while any placeholder is unfilled.
2. **G8 wording check with 5 people** (`reports/walkthrough_simulated.md`, last section). If two or more misread
   the same thing, change only the wording, rebuild, and log a new SPEC version.
3. **Publish the repository** (GitHub, public) and put its link into §0 of the preregistration.
4. **File the preregistration.** Fill the remaining ⟨…⟩ items: email, ethics line, repository link.
5. **Only then:** launch the three Prolific studies (`?c=1`, `?c=2`, `?c=3`, each with `&pid={{%PROLIFIC_PID%}}`
   and `&cc=<completion code>`).

## Where to file: OSF (recommended) or AsPredicted

**OSF Registries.**
- A registration can be public immediately or private under an embargo of up to four years.
- DOIs are assigned only to public registrations.
- For a PhD application you want a citable DOI, so choose **public immediately**.

Steps on OSF:
1. Sign in at osf.io and create a project named after the title, then upload the repository zip, or link the
   GitHub repository as an add-on.
2. Choose Registrations → New registration → template **"Preregistration Template from AsPredicted.org"**. It
   has the same headings as `preregistration.md`, so paste sections 1–9 as they are.
3. Add the three supporting files: `SPEC.md`, `prereg/ethics_plan.md`, `reports/scenarios.md`.
4. Submit → "Make registration public immediately" → copy the DOI into the README and your CV.

**AsPredicted.**
- It produces a PDF from a short nine-question form, which you can share anonymously or make public.
- It is quicker, but OSF links materials and data in one place.

| AsPredicted question | Paste from `preregistration.md` |
|---|---|
| 1. Data collection | §1 |
| 2. Hypothesis | §2 |
| 3. Dependent variable | §4 |
| 4. Conditions | §5, plus the task description from §3 |
| 5. Analyses | §6 |
| 6. Outliers and exclusions | §7 |
| 7. Sample size | §8 |
| 8. Other | §9 (limitations), plus the materials link |
| 9. Name / title | Title |

## After filing

- **Freeze:** nothing in `experiment/`, `analysis/answer_key.json` or `scripts/08_analyse.py` changes.
- **Report deviations:** if something must change, say so in the paper as a deviation from the preregistration.
- **Analyse:** put all CSVs in one folder and run `python scripts/08_analyse.py <folder>`, which writes
  `reports/pilot_results.md`.
