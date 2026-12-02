PY ?= python3
export PYTHONPATH := src

.PHONY: data build test all
data:
	$(PY) scripts/01_download_clip.py 2024-01-01 2024-10-31
build:
	$(PY) scripts/02_events.py
	$(PY) scripts/10_select_method.py
	$(PY) scripts/03_model.py
	$(PY) scripts/04_scenarios.py
	$(PY) scripts/05_build_app.py
	$(PY) scripts/09_precision.py
	$(PY) scripts/13_simulation_study.py
test:
	$(PY) -m pytest -q tests
	$(PY) scripts/06_test_app.py
	$(PY) scripts/07_validate_analysis.py
all: data build test
