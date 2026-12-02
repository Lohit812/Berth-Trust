"""Limiting cases of the simulated decision-makers (SPEC v4.0 §10). They test the code, not people."""
import numpy as np
import pytest

from berthtrust import agents as AG

SC = AG.load_scenarios()


def test_twenty_main_scenarios_with_six_ai_wrong():
    assert len(SC) == 20
    assert sum(s["label"] == "ai_wrong" for s in SC) == 6


def test_no_evidence_no_bias_is_a_coin_flip():
    for cond in (1, 2, 3):
        r = AG.score(AG.simulate(cond, SC, 0.0, 0.0, 3, 0.0, 0.0, n=4000), SC)
        assert r["AAR"] == pytest.approx(0.5, abs=0.03) and r["AOR"] == pytest.approx(0.5, abs=0.04)


def test_c1_evidence_always_favours_the_ai():
    assert all(s["d_plan"] > 0 for s in SC)
    r = AG.score(AG.simulate(1, SC, 0.0, 20.0, 1, 0.0, 0.0, n=1000), SC)
    assert r["AAR"] > 0.99 and r["AOR"] < 0.01


def test_c3_perfect_reader_gets_everything_right():
    r = AG.score(AG.simulate(3, SC, 0.0, 50.0, 1, 0.0, 0.0, n=1000), SC)
    assert r["accuracy"] > 0.99


def test_full_anchoring_makes_c3_like_c1():
    a = AG.score(AG.simulate(3, SC, 0.0, 50.0, 1, 0.0, 1.0, n=1000), SC)
    assert a["AOR"] < 0.01


def test_seeded_and_deterministic():
    x = AG.simulate(2, SC, 1.0, 1.0, 3, 0.0, 0.5, n=200, seed_key=(7,))
    y = AG.simulate(2, SC, 1.0, 1.0, 3, 0.0, 0.5, n=200, seed_key=(7,))
    assert np.array_equal(x, y)


def test_grid_has_144_cells():
    assert len(AG.cells()) == 144
