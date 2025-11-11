
# Last.fm Explorer — Streamlit App

A sleek Streamlit app that requires users to **enter their Last.fm API key** in the sidebar before browsing charts and doing searches.

## Features
- Sidebar **API key gate** (like your reference screenshot)
- Global charts: top artists & top tracks
- Artist search + top albums/tracks
- Tag-based charts (e.g., `lo-fi`, `k-pop`)
- Country charts (e.g., `Korea`, `United States`)

## Run locally
```
pip install -r requirements.txt
streamlit run app.py
```

## Deploy to Streamlit Community Cloud
1. Create a new GitHub repo and upload these files.
2. In Streamlit Cloud, click **New app**, select the repo & branch, and set `app.py` as the entry point.
3. No secrets required (the app asks the user for a key per session).
