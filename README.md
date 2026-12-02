# Endotoxin Limit & MVD Calculator

Bilingual (Arabic / English) reference calculator for the Bacterial Endotoxins test — **Gel-clot** method (USP <85> / Ph. Eur. 2.6.14).
Single substance · multi-ingredient product · non-compendial (K ÷ M) · searchable limits list · session log.

Developed and owned by **Ali Al-Moustafa** — ali994moustafa@gmail.com · WhatsApp +963 969 435 400
A non-validated reference aid: verify EL values and results before using them in any GMP record.

## Files
| File | Purpose |
|---|---|
| `app.py` | Streamlit UI and all texts (Arabic / English). Identity constants at the top. |
| `design.py` | CSS and HTML (hero, contact card, About styles). |
| `elmvd.py` | Calculation core (pure functions). |
| `el_database.py` | Loads and searches the limits list (case-insensitive). |
| `el_lookup.py` | Fills EL / unit from the list when a substance is picked. |
| `usp_el_data.json` | The limits list (627 substances) extracted from "USP Endotoxin Limits for Common Injectables". |
| `.streamlit/config.toml` | Light theme, usage stats off. |
| `test_*.py` | Unit tests: `pip install pytest && pytest`. |

Keep the folder layout exactly as is (including `.streamlit/config.toml`).

## Editing the list
`usp_el_data.json` → `entries[]` → `{name, limits:[{raw, value, unit, basis, note, fill, reason}]}`.
`value`/`unit` are the normalised EU per unit used for auto-fill (unit ∈ mg, mcg, g, mL, mEq, Unit);
`fill:false` entries are never auto-filled (`reason`: radio | see | nolimit | unclear).

## Run locally
```
pip install -r requirements.txt
streamlit run app.py
```
`?lang=en` opens the English interface by default.

## Deploy
share.streamlit.io → New app → Deploy a public app from GitHub → repo, branch `main`, main file `app.py`.
