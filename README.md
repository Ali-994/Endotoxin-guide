# Endotoxin Limit & MVD Calculator

Bilingual (Arabic / English) reference calculator for the Bacterial Endotoxins test — **Gel-clot** method (USP <85> / Ph. Eur. 2.6.14).
Single substance · multi-ingredient product · non-compendial (K ÷ M) · session log.

Developed and owned by **Ali Al-Moustafa** — ali994moustafa@gmail.com · WhatsApp +963 969 435 400
A non-validated reference aid: verify EL values and results before using them in any GMP record.

## Files
| File | Purpose |
|---|---|
| `app.py` | Streamlit UI and all texts (Arabic / English). Identity constants at the top. |
| `design.py` | CSS and HTML (hero, contact card). |
| `elmvd.py` | Calculation core (pure functions). |
| `test_elmvd.py` | Unit tests: `pip install pytest && pytest`. |
| `.streamlit/config.toml` | Light theme, usage stats off. |
| `requirements.txt` | Dependencies. |

Keep the folder layout exactly as is (including `.streamlit/config.toml`).

## Run locally
```
pip install -r requirements.txt
streamlit run app.py
```
`?lang=en` opens the English interface by default.

## Deploy
share.streamlit.io → New app → Deploy a public app from GitHub → repo, branch `main`, main file `app.py`.
