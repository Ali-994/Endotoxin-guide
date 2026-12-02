"""Core calculations for the EL & MVD Calculator (pure functions, no UI).

Formulas (USP <85> / Ph. Eur. 2.6.14):
    EL  (EU/unit) = K / M            K = 5 EU/kg/hr (parenteral), 0.2 (intrathecal)
                                     M = max dose per kg in a single hour
    Working limit (EU/mL) = EL x C   C = concentration of the substance per mL
    MVD = Working limit / lambda     lambda = lysate sensitivity (EU/mL)
"""
import math
import re

# ---------------------------------------------------------------- parsing
_AR_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
_NUM_RE = re.compile(r"^[+-]?(\d+(\.\d*)?|\.\d+)([eE][+-]?\d+)?$")


def parse_num(text):
    """Parse a user-typed number. Returns (value, status).

    status: "empty" | "ok" | "invalid".
    Accepts Arabic-Indic digits and the Arabic decimal separator. A single comma
    is read as a decimal point, except when exactly three digits follow it and the
    integer part is not zero ("1,000" is ambiguous, so it is rejected rather than
    guessed; "0,125" is unambiguous and accepted).
    """
    if text is None:
        return None, "empty"
    s = str(text).strip().translate(_AR_DIGITS)
    if not s:
        return None, "empty"
    s = s.replace("٫", ".").replace("٬", "").replace(" ", "")
    if "," in s:
        if "." in s or s.count(",") != 1:
            return None, "invalid"
        whole, frac = s.split(",")
        if len(frac) == 3 and whole.lstrip("+-").strip("0") != "":
            return None, "invalid"
        s = s.replace(",", ".")
    if not _NUM_RE.match(s):
        return None, "invalid"
    v = float(s)
    if not math.isfinite(v):
        return None, "invalid"
    return v, "ok"


# ---------------------------------------------------------------- units
CONC_UNITS = ["mg", "mcg", "g", "Unit", "mEq"]          # concentration units (per mL)
EL_UNITS = CONC_UNITS + ["mL"]                           # EL may also be given per mL (EU/mL)
UNITS = CONC_UNITS                                       # backward compatible name
_TO_MCG = {"g": 1e6, "mg": 1e3, "mcg": 1.0}


def convert(value, from_unit, to_unit):
    """Convert between mass units. 'Unit' (IU/USP units) only matches itself."""
    if from_unit == to_unit:
        return value
    if from_unit in _TO_MCG and to_unit in _TO_MCG:
        return value * _TO_MCG[from_unit] / _TO_MCG[to_unit]
    raise ValueError(f"incompatible units: {from_unit} -> {to_unit}")


# ---------------------------------------------------------------- formatting
def fmt(x, sig=4):
    """Format with significant figures, never scientific notation, never 0 for a non-zero value."""
    if x is None or not math.isfinite(x):
        return "—"
    if x == 0:
        return "0"
    digits = sig - int(math.floor(math.log10(abs(x)))) - 1
    digits = min(max(digits, 0), 15)
    s = f"{x:.{digits}f}"
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return s


# ---------------------------------------------------------------- calculations
def working_limit(el, el_unit, conc, conc_unit):
    """EL (EU/el_unit) x conc (conc_unit/mL) -> (EU/mL, conc converted to el_unit/mL).

    When EL is already per mL (el_unit == "mL") it *is* the working limit; no concentration is needed.
    """
    if el_unit == "mL":
        return el, None
    c = convert(conc, conc_unit, el_unit)
    return el * c, c


def mvd(wl_eu_per_ml, lam):
    return wl_eu_per_ml / lam


def dose_based_el(k, max_dose_per_hr, weight_kg):
    """EL = K / M with M = max dose (per hour) / body weight. Returns (EL, M)."""
    m = max_dose_per_hr / weight_kg
    return k / m, m
