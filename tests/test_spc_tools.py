import math

import numpy as np
import pytest

from spc_tools import (detectEntryType, entryCentre, infer_resolution, nelson_rules,
                       normalizeGradeLabel, ooc_class, ooc_degree_lower, ooc_degree_upper,
                       repeatability_spread, shapiro_wilk, _shapiro_wilk_own)


def test_ooc_degree_upper():
    assert ooc_degree_upper(1.0, 0.1, 1.2) == 0.0
    assert ooc_degree_upper(1.0, 0.1, 1.0) == pytest.approx(0.5)
    assert ooc_degree_upper(1.0, 0.1, 0.8) == 1.0
    assert ooc_degree_upper(1.0, 0.0, 0.9) == 1.0


def test_ooc_degree_lower_is_mirror_of_upper():
    for x in np.linspace(0.85, 1.15, 13):
        assert ooc_degree_lower(x, 0.1, 1.0) == pytest.approx(ooc_degree_upper(2.0 - x, 0.1, 1.0))


@pytest.mark.parametrize("D, cls", [(0.0, 0), (0.2, 1), (0.5, 2), (0.99, 2), (1.0, 3)])
def test_ooc_class(D, cls):
    assert ooc_class(D) == cls


def test_repeatability_spread():
    table = np.array([[1.0, 2.0], [1.2, 2.2], [1.1, 2.1]])
    rep = repeatability_spread(table, resolution=0.1, k=2.0)
    assert rep['u_rep'] == pytest.approx(0.1)
    assert rep['u_res'] == pytest.approx(0.1 / math.sqrt(12))
    assert rep['s'] == pytest.approx(2.0 * math.hypot(rep['u_rep'], rep['u_res']))


@pytest.mark.parametrize("value, expected", [
    (3.311, ("Approximately", "3.311")),
    ("3,30-3,32", ("Between", "3.3-3.32")),
    ("3.30-3.31-3.32", ("L-M-H", "3.3-3.31-3.32")),
])
def test_detect_entry_type(value, expected):
    assert detectEntryType(value) == expected


def test_detect_entry_type_rejects_decreasing_values():
    with pytest.raises(ValueError):
        detectEntryType("3.32-3.30")


def test_entry_centre():
    assert entryCentre("Between", "3.30-3.32") == pytest.approx(3.31)
    assert entryCentre("L-M-H", "3.30-3.31-3.32") == pytest.approx(3.31)


def test_infer_resolution():
    assert infer_resolution([3.311, 3.3]) == pytest.approx(0.001)


def test_grade_labels():
    assert normalizeGradeLabel("VH") == "Very High"
    assert normalizeGradeLabel("orta") == "Moderate"
    assert normalizeGradeLabel("?") is None


def test_nelson_rule_2():
    values = [1.0] * 9
    assert nelson_rules(values, 0.0, 1.0)[2] == [8]


def test_own_shapiro_wilk_matches_scipy():
    pytest.importorskip("scipy")
    x = np.random.default_rng(3).normal(size=40)
    W1, p1 = shapiro_wilk(x)
    W2, p2 = _shapiro_wilk_own(x)
    assert W1 == pytest.approx(W2, abs=1e-6)
    assert p1 == pytest.approx(p2, abs=1e-3)
