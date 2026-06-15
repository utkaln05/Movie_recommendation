# Movie Recommender UI

This workspace contains a simple content-based movie recommender and a Streamlit UI.

Prerequisites
- Python 3.8+

Install dependencies (recommended inside a virtualenv):

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Run the Streamlit UI:

```powershell
streamlit run app.py
```

Notes
- The app expects `tmdb_5000_movies.csv` and `tmdb_5000_credits.csv` to be in the same folder as `app.py`.
- If you prefer Flask or another UI, I can adapt the code.
