"""Capability indices and fuzzy inference on the battery voltage case study."""
import os

import numpy as np
import pytest

from spherical_capability import SpecLimits, capability_indices, evaluate_fis

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MU_NU = {"Very Low": (0.001, 0.999), "Low": (0.25, 0.75), "Moderate": (0.5, 0.5),
         "High": (0.75, 0.25), "Very High": (0.999, 0.001)}
PI = {"Very Low": 0.001, "Low": 0.25, "Moderate": 0.5, "High": 0.75, "Very High": 0.999}
SUBGROUP_SIZE = 4


def load_battery_data():
    rows = []
    with open(os.path.join(ROOT, "examples", "battery_case_study.csv"), encoding="utf-8") as f:
        next(f)
        for line in f:
            _, _, L, M, U, muNu, pi = line.strip().split(";")
            mu, nu = MU_NU[muNu]
            p = PI[pi]
            norm = (mu ** 2 + nu ** 2 + p ** 2) ** 0.5
            rows.append([float(L), float(M), float(U), mu / norm, nu / norm, p / norm])
    return np.array(rows)


@pytest.fixture(scope="module")
def data():
    return load_battery_data()


@pytest.fixture(scope="module")
def baseline(data):
    # subgroup 2 removed after the first round
    return np.delete(data, range(4, 8), axis=0)


SPEC = SpecLimits(2.90, 3.50, 3.315)


@pytest.mark.parametrize("name, expected", [
    ("Cp", 44.92), ("Cpk", 28.03), ("Pp", 38.67), ("Ppk", 24.13), ("Cpm", 31.97), ("Cpmk", 19.95),
])
def test_indices_baseline(baseline, name, expected):
    cap = capability_indices(baseline, SUBGROUP_SIZE, SPEC)
    assert cap.crisp(name) == pytest.approx(expected, abs=0.005)


@pytest.mark.parametrize("name, expected", [
    ("Cp", 34.32), ("Cpk", 21.45), ("Pp", 22.28), ("Ppk", 13.92), ("Cpm", 26.00), ("Cpmk", 16.25),
])
def test_indices_all_subgroups(data, name, expected):
    cap = capability_indices(data, SUBGROUP_SIZE, SPEC)
    assert cap.crisp(name) == pytest.approx(expected, abs=0.005)


def test_fuzzy_cpk_and_score(baseline):
    cap = capability_indices(baseline, SUBGROUP_SIZE, SPEC)
    assert cap.indices["Cpk"] == pytest.approx((27.7, 28.0, 28.3), abs=0.05)
    fis = evaluate_fis(cap.indices["Cpk"], cap.N)
    assert fis.lcb == pytest.approx(24.7, abs=0.05)
    assert fis.U == pytest.approx(0.12, abs=0.005)
    assert fis.score == pytest.approx(100.0)


def test_narrow_tolerance(data):
    d = data.copy()
    d[:, 0] = d[:, 1] - 0.001
    d[:, 2] = d[:, 1] + 0.001
    cap = capability_indices(d, SUBGROUP_SIZE, SpecLimits(3.28, 3.33, 3.315))
    assert cap.indices["Cpk"] == pytest.approx((1.77, 2.00, 2.23), abs=0.005)
    assert evaluate_fis(cap.indices["Cpk"], cap.N).score == pytest.approx(87.6, abs=0.06)


@pytest.mark.parametrize("cpk, N, score", [
    (0.5, 1000, 0.0), (2.1, 100000, 100.0), (2.58, 30, 82.6), (2.58, 50, 95.3), (2.58, 96, 100.0),
])
def test_crisp_cpk_scores(cpk, N, score):
    assert evaluate_fis((cpk, cpk, cpk), N).score == pytest.approx(score, abs=0.05)


def test_score_is_unit_invariant(baseline):
    millivolts = baseline.copy()
    millivolts[:, :3] *= 1000
    volts = evaluate_fis(capability_indices(baseline, SUBGROUP_SIZE, SpecLimits(3.28, 3.33, 3.315, 0.002)).indices["Cpk"], 96)
    mv = evaluate_fis(capability_indices(millivolts, SUBGROUP_SIZE, SpecLimits(3280, 3330, 3315, 2.0)).indices["Cpk"], 96)
    assert volts.score == pytest.approx(mv.score, abs=1e-9)


def test_invalid_spec_limits():
    with pytest.raises(ValueError):
        SpecLimits(3.5, 2.9).check()
