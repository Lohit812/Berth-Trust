import json, os, re
from playwright.sync_api import sync_playwright
PAGE = "file://" + os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "experiment", "index.html") + ""
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "reports", "walkthrough_screens"); os.makedirs(OUT, exist_ok=True)
def words(t): return len(re.findall(r"\w+", t))
res = {}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True)
    for c in (1, 2, 3):
        pg = b.new_page(viewport={"width": 1280, "height": 900})
        pg.goto(f"{PAGE}?c={c}")
        screens = {}
        screens["welcome"] = pg.inner_text("main"); pg.check("#consent"); pg.click("#go")
        screens["instructions"] = pg.inner_text("main"); pg.screenshot(path=f"{OUT}/c{c}_instructions.png", full_page=True); pg.click("#go")
        screens["comprehension"] = pg.inner_text("main")
        for i in range(3): pg.check(f"input[name=q{i}][value='1']")
        pg.click("#go"); screens["practice_intro"] = pg.inner_text("main"); pg.click("#go")
        screens["trial_practice1"] = pg.inner_text("main"); pg.screenshot(path=f"{OUT}/c{c}_practice1.png", full_page=True)
        res[c] = {k: {"words": words(v), "text": v} for k, v in screens.items()}
        pg.close()
    b.close()
json.dump(res, open(f"{OUT}/screens.json", "w"), indent=1)
for c in res:
    print(f"C{c}:", {k: v["words"] for k, v in res[c].items()})
print("\n--- C2 INSTRUCTIONS ---\n", res[2]["instructions"]["text"])
print("\n--- C3 INSTRUCTIONS (condition line only) ---\n", [l for l in res[3]["instructions"]["text"].splitlines() if "predicted arrival" in l])
print("\n--- WELCOME ---\n", res[1]["welcome"]["text"])
print("\n--- COMPREHENSION ---\n", res[1]["comprehension"]["text"])
