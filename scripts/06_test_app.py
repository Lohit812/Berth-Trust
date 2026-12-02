"""G6: scripted run of experiment/index.html in all three conditions (headless Chrome).

Checks: every scenario renders; the plans shown (planned waiting per plan) are identical across conditions;
condition-specific elements appear only in their condition; the exported CSV is complete and consistent.
Writes screenshots to reports/app_screens/ and the exported CSVs to analysis/app_test_exports/ (TEST DATA).
"""
import csv
import io
import json
import os
import re
import sys

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = "file://" + os.path.join(ROOT, "experiment", "index.html")
SHOTS = os.path.join(ROOT, "reports", "app_screens")
EXPORTS = os.path.join(ROOT, "analysis", "app_test_exports")
CHROME = "/usr/bin/google-chrome"


def run_condition(browser, c):
    data = json.load(open(os.path.join(ROOT, "experiment", "scenarios.json")))
    n_practice = sum(s["practice"] for s in data["scenarios"])
    n_main = len(data["scenarios"]) - n_practice
    page = browser.new_page(viewport={"width": 1200, "height": 900}, accept_downloads=True)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.goto(f"{PAGE}?c={c}&pid=TEST{c}")
    page.check("#consent")
    page.click("#go")
    page.click("#go")                                   # instructions -> comprehension
    for i in range(3):
        page.check(f"input[name=q{i}][value='1']")
    page.click("#go")
    page.click("#go")                                   # practice intro
    seen = {}
    for k in range(n_practice + n_main):
        if page.locator("text=Practice done").count():
            page.click("#go")
        page.wait_for_selector("input[name=choice]")
        if k == 1 + n_practice:
            page.screenshot(path=os.path.join(SHOTS, f"condition{c}_trial.png"), full_page=True)
        body = page.inner_text("main")
        planned = re.findall(r"Planned waiting \(only if every ship arrives exactly as predicted\): ([\d.]+) h", body)
        assert len(planned) == 2, "both plans must show planned waiting"
        has_range = "Arrival range" in body
        has_expected = "Expected total waiting" in body
        assert has_range == (c == 2), f"arrival range shown in C{c}: {has_range}"
        assert has_expected == (c == 3), f"expected waiting shown in C{c}: {has_expected}"
        rec = re.search(r"recommends Plan ([AB])", body).group(1)
        ship_tbl = page.evaluate("""() => [...document.querySelectorAll('tbody tr')].map(tr =>
            [...tr.children].slice(0, 4).map(td => td.textContent).join('|')).join('/')""")
        seen[ship_tbl] = sorted(planned)
        page.check("input[name=choice][value='A']" if k % 2 else "input[name=choice][value='B']")
        instructed = "please select 2" in body
        page.check("input[name=conf][value='2']" if instructed else "input[name=conf][value='5']")
        page.click("#go")
    page.select_option("#exp", "none")
    page.check("input[name=stats][value='3']")
    page.check("input[name=trust][value='4']")
    page.fill("#how", "scripted test run")
    page.click("#go")
    with page.expect_download() as dl:
        page.click("text=Download my answers")
    path = os.path.join(EXPORTS, f"TEST_condition{c}.csv")
    dl.value.save_as(path)
    page.screenshot(path=os.path.join(SHOTS, f"condition{c}_end.png"))
    page.close()
    rows = list(csv.DictReader(open(path)))
    return rows, seen, errors, n_practice, n_main


if __name__ == "__main__":
    os.makedirs(SHOTS, exist_ok=True)
    os.makedirs(EXPORTS, exist_ok=True)
    results, ok = {}, True
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME, headless=True)
        for c in (1, 2, 3):
            results[c] = run_condition(browser, c)
        browser.close()
    lines = ["# G6: scripted app run (TEST DATA, not participants)", ""]
    for c, (rows, seen, errors, n_practice, n_main) in results.items():
        main = [r for r in rows if r["practice"] == "false"]
        ic = [r for r in main if r["instructed_item"] == "true"]
        consistent = all((r["followed_ai"] == "true") == (r["choice"] == r["ai_label"]) for r in rows)
        good = (len(rows) == n_practice + n_main and len(main) == n_main and len(ic) == 2
                and all(r["instructed_pass"] == "true" for r in ic) and consistent and not errors
                and len({r["scenario_id"] for r in main}) == n_main and all(r["condition"] == str(c) for r in rows))
        ok &= good
        lines.append(f"- C{c}: {len(rows)} rows ({len(main)} main), instructed items {len(ic)} passed, "
                     f"choice/followed_ai consistent: {consistent}, page errors: {len(errors)} → **{'pass' if good else 'FAIL'}**")
    same = results[1][1].keys() == results[2][1].keys() == results[3][1].keys() and \
        all(results[1][1][k] == results[2][1][k] == results[3][1][k] for k in results[1][1])
    ok &= same
    lines += ["", f"Plans (planned waiting of both plans, matched by ship table) identical across conditions: **{same}**",
              "", f"**G6: {'PASS' if ok else 'FAIL'}**"]
    open(os.path.join(ROOT, "reports", "g6_app_test.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    sys.exit(0 if ok else 1)
