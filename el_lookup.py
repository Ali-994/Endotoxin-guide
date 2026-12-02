"""Glue between the limits list and the calculator forms (UI-independent: works on any dict-like state)."""
import el_database as edb
import elmvd as E


def apply_limit(state, prefix, entry, idx):
    """Write the chosen limit of a list entry into the EL / unit fields of the form `prefix`."""
    L = entry["limits"][idx]
    fs = {"name": entry["name"], "idx": idx, "el": None, "unit": None}
    if L["fill"]:
        el_text = E.fmt(L["value"], 6)
        state[f"{prefix}_el"] = el_text
        state[f"{prefix}_elu"] = L["unit"]
        fs.update(el=el_text, unit=L["unit"])
    else:
        state[f"{prefix}_el"] = ""      # never leave the previous substance's EL behind
    state[f"{prefix}_fill"] = fs


def on_name_change(state, prefix):
    """Name box changed: case-insensitive match in the list → canonical name + auto-fill; otherwise a manual name."""
    val = state.get(f"{prefix}_name")
    state.pop(f"{prefix}_fill", None)
    state[f"{prefix}_var"] = 0
    entry = edb.find(val) if val else None
    if entry:
        state[f"{prefix}_name"] = entry["name"]
        apply_limit(state, prefix, entry, 0)


def on_variant_change(state, prefix):
    """The user picked another limit of a multi-limit substance."""
    fs = state.get(f"{prefix}_fill")
    entry = edb.find(fs["name"]) if fs else None
    if entry:
        apply_limit(state, prefix, entry, state.get(f"{prefix}_var", 0))
