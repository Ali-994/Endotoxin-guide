import el_lookup as lk


def test_case_insensitive_pick_fills_canonical_name_value_unit():
    st = {"s_name": "CEFTRIAXONE FOR   injection"}
    lk.on_name_change(st, "s")
    assert st["s_name"] == "Ceftriaxone for Injection"
    assert (st["s_el"], st["s_elu"]) == ("0.2", "mg")
    assert st["s_fill"]["name"] == "Ceftriaxone for Injection" and st["s_var"] == 0


def test_manual_name_does_not_fill_and_drops_old_link():
    st = {"s_name": "Ceftriaxone for Injection"}
    lk.on_name_change(st, "s")
    st["s_name"] = "My own API"
    lk.on_name_change(st, "s")
    assert "s_fill" not in st and st["s_name"] == "My own API"
    assert st["s_el"] == "0.2"          # the user may keep or change it; the link/warning logic is gone


def test_clearing_the_name_drops_the_link():
    st = {"s_name": "Acyclovir for Injection"}
    lk.on_name_change(st, "s")
    st["s_name"] = None
    lk.on_name_change(st, "s")
    assert "s_fill" not in st


def test_unfillable_entry_clears_previous_el():
    st = {"s_name": "Acyclovir for Injection"}
    lk.on_name_change(st, "s")
    assert st["s_el"] == "0.174"
    st["s_name"] = "Technetium 99Tcm Sestamibi Injection"
    lk.on_name_change(st, "s")
    assert st["s_el"] == ""             # radiopharmaceutical: never keep the previous substance's value


def test_variants():
    st = {"c1_name": "amphotericin b for injection"}
    lk.on_name_change(st, "c1")
    assert (st["c1_el"], st["c1_elu"]) == ("5", "mg")
    st["c1_var"] = 1
    lk.on_variant_change(st, "c1")
    assert st["c1_el"] == "0.9"
    st["c1_name"] = "Mannitol Injection"; lk.on_name_change(st, "c1")
    assert st["c1_var"] == 0 and st["c1_el"] == "0.04"
    st["c1_var"] = 1; lk.on_variant_change(st, "c1")
    assert (st["c1_el"], st["c1_elu"]) == ("2.5", "g")


def test_small_values_are_not_rounded_away():
    st = {"s_name": "Penicillin G Sodium"}
    lk.on_name_change(st, "s")
    assert (st["s_el"], st["s_elu"]) == ("0.0001", "Unit")
