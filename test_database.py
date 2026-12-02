import el_database as db


def test_size_and_unique_names():
    names = db.names()
    assert len(names) >= 600 and len(names) == len(set(names))


def test_case_insensitive_search_and_find():
    assert db.find("ACYCLOVIR for injection")["name"] == "Acyclovir for Injection"
    assert db.find("  acyclovir   FOR   injection ")["name"] == "Acyclovir for Injection"
    assert {e["name"] for e in db.search("CEFTRIAXONE")} >= {"Ceftriaxone for Injection", "Ceftriaxone Sodium"}
    assert [e["name"] for e in db.search("lidocaine epinephrine")] == ["Lidocaine Hydrochloride and Epinephrine Injection"]
    assert len(db.search("")) == len(db.names())


def _lim(name, i=0):
    return db.find(name)["limits"][i]


def test_values_match_source_list():
    L = _lim("Acyclovir for Injection");           assert (L["value"], L["unit"]) == (0.174, "mg")
    L = _lim("Water for Injection");               assert (L["value"], L["unit"]) == (0.25, "mL")
    L = _lim("Cyanocobalamin Injection");          assert (L["value"], L["unit"]) == (0.4, "mcg")
    L = _lim("Ammonium Chloride Injection");       assert (L["value"], L["unit"]) == (1.72, "mEq")
    L = _lim("Alprostadil Injection");             assert (L["value"], L["unit"]) == (0.05, "mcg")        # 5 EU / 100 ug
    L = _lim("Heparin Sodium Injection");          assert (L["value"], L["unit"]) == (0.03, "Unit")
    L = _lim("Insulin Injection");                 assert (L["value"], L["unit"]) == (0.8, "Unit")        # 80 EU / 100 units
    L = _lim("Penicillin G Sodium");               assert (L["value"], L["unit"]) == (0.0001, "Unit")     # 0.01 EU / 100 units
    L = _lim("Iohexol Injection");                 assert (L["value"], L["unit"]) == (0.004, "mg")        # 0.2 EU / 50 mg iodine
    L = _lim("Capreomycin Sulfate");               assert (L["value"], L["unit"]) == (0.35, "mg")         # ".35 EU/mg"


def test_multiple_limits_and_unfillable_cases():
    a = db.find("Amphotericin B for Injection")["limits"]
    assert [(x["value"], x["unit"]) for x in a] == [(5.0, "mg"), (0.9, "mg")]
    assert len(db.find("Diatrizoate Sodium Injection")["limits"]) == 3
    assert db.find("Technetium 99Tcm Sestamibi Injection")["limits"][0]["reason"] == "radio"
    assert not db.find("Technetium 99Tcm Sestamibi Injection")["limits"][0]["fill"]
    assert db.find("Spectinomycin for Injectable Suspension")["limits"][0]["reason"] == "nolimit"
    assert db.find("Doxorubicin Hydrochloride Injection")["limits"][0]["value"] == 2.2


def test_every_fillable_limit_is_usable():
    for e in db.entries():
        for L in e["limits"]:
            if L["fill"]:
                assert L["value"] and L["value"] > 0 and L["unit"] in {"mg", "mcg", "g", "mL", "mEq", "Unit"}, e["name"]
