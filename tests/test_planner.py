"""G4: CP-SAT optimum equals the brute-force optimum; replay and runner-up rules behave as specified."""
import numpy as np
import pytest

from berthtrust import planner as P


def random_instance(rng):
    arrivals = np.round(rng.uniform(0, 24, 5), 2)
    handling = [P.handling_hours(L) for L in rng.uniform(150, 400, 5)]
    free = rng.integers(0, 13, 3).astype(float)
    return arrivals, handling, free


def test_plan_count():
    assert len(P.all_plans(5)) == 2520
    assert len(set(P.all_plans(5))) == 2520


@pytest.mark.parametrize("seed", range(200))
def test_cp_sat_matches_brute_force(seed):
    a, h, f = random_instance(np.random.default_rng(seed))
    plan, obj = P.cp_sat_plan(a, h, f)
    _, objs, _ = P.brute_force(a, h, f)
    # CP-SAT works in whole minutes; allow rounding of 5 ships x 0.5 min
    assert obj == pytest.approx(objs.min(), abs=5 * 0.5 / 60)
    assert P.total_wait(plan, a, h, f) == pytest.approx(objs.min(), abs=5 * 0.5 / 60)


def test_schedule_by_hand():
    plan = ((0, 1), (2,), ())
    a = np.array([1.0, 2.0, 5.0])
    h = [12.0, 16.0, 20.0]
    f = [0.0, 3.0, 0.0]
    s = P.schedule(plan, a, h, f)
    assert s.tolist() == [1.0, 13.0, 5.0]          # ship 1 waits for ship 0 to finish at 13
    assert P.total_wait(plan, a, h, f) == pytest.approx(11.0)


def test_schedule_vectorised_matches_loop():
    rng = np.random.default_rng(1)
    a, h, f = random_instance(rng)
    plan = P.all_plans(5)[777]
    samples = a + rng.normal(0, 3, (50, 5))
    vec = P.schedule(plan, samples, h, f)
    loop = np.array([P.schedule(plan, row, h, f) for row in samples])
    assert np.allclose(vec, loop)


def test_runner_up_differs_and_is_not_better():
    for seed in range(30):
        a, h, f = random_instance(np.random.default_rng(seed))
        ai, ai_obj = P.cp_sat_plan(a, h, f)
        ru, ru_obj = P.runner_up(ai, a, h, f)
        if ru is None:
            continue
        diff = np.abs(P.schedule(ru, a, h, f) - P.schedule(ai, a, h, f))
        assert diff.max() >= P.MIN_START_DIFF_H - 1e-9
        assert ru_obj >= ai_obj - 5 * 0.5 / 60
