"""B6: analyse real exported CSVs. Usage: python scripts/08_analyse.py <folder with participant CSVs>

Writes reports/pilot_results.md. Reports every preregistered contrast whatever it shows (SPEC §5.5).
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
from berthtrust import analysis as A  # noqa: E402

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    key = A.load_key(os.path.join(ROOT, "analysis", "answer_key.json"))
    trials = A.load_trials(sys.argv[1])
    main, excl = A.prepare(trials, key, n_main=len(key))
    pp = A.per_participant(main)
    con = A.bootstrap_contrasts(pp)
    lines = ["# Pilot results", "",
             "Pilot. Estimates with 95% bootstrap CIs (participants resampled within condition, 10,000 resamples).",
             "No contrast is confirmatory (SPEC §5.5).", "",
             f"Sessions: {len(excl)}; excluded: {int((~excl['included']).sum())} "
             f"(incomplete {int((~excl['complete']).sum())}, failed instructed item {int((~excl['passed_checks']).sum())}).",
             "", "## Per-condition means", "", A.condition_means(pp).to_markdown(), "",
             "## Contrasts (all preregistered contrasts, reported regardless of result)", "",
             con.round(3).to_markdown(index=False)]
    try:
        fit = A.mixed_model(main)
        lines += ["", "## Supplementary: Bayesian mixed logistic regression (correct ~ condition × AI correctness)", "",
                  "```", str(fit.summary()), "```"]
    except Exception as e:  # small pilots can fail to fit; say so rather than hide it
        lines += ["", f"Supplementary mixed model did not fit: {e!r}"]
    os.makedirs(os.path.join(ROOT, "reports"), exist_ok=True)
    open(os.path.join(ROOT, "reports", "pilot_results.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
