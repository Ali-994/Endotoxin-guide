"""Searchable list of endotoxin limits (loaded from usp_el_data.json)."""
import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path

_DATA = Path(__file__).with_name("usp_el_data.json")


def norm(s):
    """Case/punctuation-insensitive form used for matching."""
    s = unicodedata.normalize("NFKD", str(s)).casefold()
    return re.sub(r"[^a-z0-9\u0600-\u06ff]+", " ", s).strip()


@lru_cache(maxsize=1)
def _load():
    data = json.loads(_DATA.read_text(encoding="utf-8"))
    entries = data["entries"]
    for e in entries:
        e["_n"] = norm(e["name"])
    return data["source"], entries, {e["_n"]: e for e in entries}


def source():
    return _load()[0]


def entries():
    return _load()[1]


def names():
    return [e["name"] for e in entries()]


def find(name):
    """Exact match ignoring case/punctuation/extra spaces."""
    if not name:
        return None
    return _load()[2].get(norm(name))


def search(query):
    """All words of the query must appear (in any order, any case) in the name."""
    tokens = norm(query).split()
    if not tokens:
        return entries()
    return [e for e in entries() if all(t in e["_n"] for t in tokens)]
