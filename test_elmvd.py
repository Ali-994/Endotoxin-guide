import math
import pytest
import elmvd as E


def test_parse_basic_and_arabic():
    assert E.parse_num("0.125") == (0.125, "ok")
    assert E.parse_num("٠٫١٢٥") == (0.125, "ok")
    assert E.parse_num("0,125") == (0.125, "ok")
    assert E.parse_num("1e-3") == (0.001, "ok")
    assert E.parse_num("") == (None, "empty")
    assert E.parse_num("   ")[1] == "empty"


@pytest.mark.parametrize("bad", ["abc", "1,000", "1.2.3", "nan", "inf", "--1", "1,2,3", "1,5.5"])
def test_parse_rejects(bad):
    assert E.parse_num(bad)[1] == "invalid"


def test_unit_conversion():
    assert E.convert(75, "mg", "mcg") == 75000
    assert E.convert(5000, "mcg", "mg") == 5
    assert E.convert(1, "g", "mg") == 1000
    with pytest.raises(ValueError):
        E.convert(1, "Unit", "mg")


def test_working_limit_and_mvd():
    wl, c = E.working_limit(2.33, "mg", 75, "mg")
    assert math.isclose(wl, 174.75)
    assert math.isclose(E.mvd(wl, 0.125), 1398.0)
    # unit mismatch must convert, not silently multiply
    wl2, _ = E.working_limit(0.4, "mcg", 5, "mg")      # 5 mg = 5000 mcg
    assert math.isclose(wl2, 2000.0)


def test_dose_based():
    el, m = E.dose_based_el(5, 100, 70)
    assert math.isclose(m, 100 / 70)
    assert math.isclose(el, 3.5)
    el_it, _ = E.dose_based_el(0.2, 100, 70)
    assert math.isclose(el_it, 0.14)


def test_fmt_never_zero_for_small_values():
    assert E.fmt(0.004) == "0.004"
    assert E.fmt(0.4) == "0.4"
    assert E.fmt(1398.4) == "1398"
    assert E.fmt(0.00001234) == "0.00001234"
    assert E.fmt(174.75) == "174.8" or E.fmt(174.75) == "174.7"
    assert E.fmt(float("inf")) == "—"


def test_el_per_ml_needs_no_concentration():
    wl, c = E.working_limit(0.25, "mL", None, "mg")
    assert wl == 0.25 and c is None


def test_meq_only_matches_itself():
    assert E.convert(3, "mEq", "mEq") == 3
    with pytest.raises(ValueError):
        E.convert(3, "mEq", "mg")
