"""B5: inject the public scenario file into the page template -> experiment/index.html (one self-contained file).
Refuses to build if any answer-key field would reach the participant's page (SPEC v1.2)."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FORBIDDEN = {"label", "ai_real", "ru_real", "ai_outcome", "ru_outcome", "ai_actual_descriptive", "ru_actual_descriptive", "actual_arrival_h", "visit_ids", "planning_time_utc", "c3_signal",
             "c3_signal_correct", "y_hours", "mmsi"}


def keys(o):
    if isinstance(o, dict):
        for k, v in o.items():
            yield k
            yield from keys(v)
    elif isinstance(o, list):
        for v in o:
            yield from keys(v)


if __name__ == "__main__":
    data = json.load(open(os.path.join(ROOT, "experiment", "scenarios.json")))
    leaked = FORBIDDEN & set(keys(data))
    if leaked:
        raise SystemExit(f"refusing to build: answer-key fields in public data: {sorted(leaked)}")
    tpl = open(os.path.join(ROOT, "experiment", "template.html")).read()
    cfg = json.load(open(os.path.join(ROOT, "experiment", "config.json")))
    for k in ("researcher", "contact", "ethics"):
        tpl = tpl.replace(f"__{k.upper()}__", cfg[k])
    unfilled = [k for k, v in cfg.items() if v.startswith("[")]
    if unfilled:
        print(f"WARNING: experiment/config.json still has placeholders {unfilled}; fill them before any participant sees the page")
    payload = json.dumps(data, separators=(",", ":")).replace("</", "<\\/")
    open(os.path.join(ROOT, "experiment", "index.html"), "w").write(tpl.replace("__SCENARIOS__", payload))
    print(f"wrote experiment/index.html with {len(data['scenarios'])} scenarios")
