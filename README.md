# Endotoxin Limit & MVD Calculator

Bilingual (Arabic / English) reference calculator for the Bacterial Endotoxins (LAL) test per USP <85> / Ph. Eur. 2.6.14.
Single substance · multi-ingredient product · non-compendial (K ÷ M) · session log.

Developed and owned by **Ali** — Quality Management Consultant, Pharmaceutical Manufacturing.
A non-validated reference aid: verify EL values and results before using them in any GMP record.

## Files
| File | Purpose |
|---|---|
| `app.py` | Streamlit UI. Edit `AUTHOR`, `AUTHOR_TITLE`, `CONTACT_URL` at the top. |
| `elmvd.py` | Calculation core (pure functions, no UI). |
| `test_elmvd.py` | Unit tests: `pip install pytest && pytest`. |
| `requirements.txt` | Dependencies for Streamlit Community Cloud. |

## Run locally
```
pip install -r requirements.txt
streamlit run app.py
```
Open with `?lang=en` for English by default.

## Deploy (Streamlit Community Cloud)
share.streamlit.io → New app → Deploy a public app from GitHub → pick this repo, branch `main`, main file `app.py`.
