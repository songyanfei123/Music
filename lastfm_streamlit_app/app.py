
import streamlit as st
import requests
import pandas as pd

st.set_page_config(page_title="Last.fm Explorer — Streamlit", page_icon="🎧", layout="wide")

# Load custom CSS
try:
    with open("styles.css", "r", encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
except Exception:
    pass

BASE_URL = "https://ws.audioscrobbler.com/2.0/"

def call_lastfm(method: str, api_key: str, **params):
    q = dict(method=method, api_key=api_key, format="json", **params)
    try:
        r = requests.get(BASE_URL, params=q, timeout=12)
        r.raise_for_status()
        data = r.json()
        if "error" in data:
            st.error(f"Last.fm error {data.get('error')}: {data.get('message')}")
            return {}
        return data
    except Exception as e:
        st.error(f"Request failed: {e}")
        return {}

def image_from(item, default="https://lastfm.freetls.fastly.net/i/u/300x300/2a96cbd8b46e442fc41c2b86b821562f.png"):
    imgs = item.get("image", []) if isinstance(item, dict) else []
    for choice in ("extralarge", "mega", "large", "medium", "small"):
        for im in imgs:
            if im.get("size") == choice and im.get("#text"):
                return im.get("#text")
    return default

def card(title, subtitle, img, href=None, extra=None):
    btn_html = f'<a class="btn" href="{href}" target="_blank">Open on Last.fm</a>' if href else ""
    extra_html = extra or ""
    st.markdown(
        f"""
        <div class="card">
            <div class="card-img" style="background-image:url('{img}')"></div>
            <div class="card-body">
                <div class="card-title">{title}</div>
                <div class="card-sub">{subtitle}</div>
                <div class="card-actions">{btn_html}</div>
                {extra_html}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# Sidebar
st.sidebar.markdown("## 🔑 API Credentials")
hide = st.sidebar.checkbox("Hide API Key", value=True)
api_key_input_type = "password" if hide else "default"
api_key = st.sidebar.text_input("Last.fm API Key", type=api_key_input_type, placeholder="YOUR_LASTFM_KEY", key="api_key_field")
started = st.sidebar.button("Start")

if started and api_key:
    st.session_state["api_key"] = api_key

st.sidebar.markdown("## 🔎 Query Settings")
keyword = st.sidebar.text_input("Keyword (artist / track / tag)", placeholder="e.g., Taylor Swift, lo-fi, jazz")
country = st.sidebar.text_input("Country (for geo charts)", placeholder="e.g., Korea, United States, Japan")
limit = st.sidebar.slider("Results to fetch", 10, 100, 30, step=5)

st.markdown("# Week 10 Open API — Last.fm Explorer  \n**• wang xinru**")

if "api_key" not in st.session_state:
    st.info("👉 Please enter your Last.fm API key in the left sidebar, then click **Start**.")
    st.stop()
API_KEY = st.session_state["api_key"]

tab1, tab2, tab3, tab4, tab5 = st.tabs(["✨ Discover", "👩‍🎤 Artist", "🎵 Track", "📈 Charts", "ℹ️ About"])

with tab1:
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Top Artists (Global)")
        data = call_lastfm("chart.gettopartists", API_KEY, limit=limit)
        artists = data.get("artists", {}).get("artist", [])
        for a in artists:
            card(
                title=a.get("name","(unknown)"),
                subtitle=f"Listeners: {a.get('listeners','-')} | Playcount: {a.get('playcount','-')}",
                img=image_from(a),
                href=a.get("url"),
            )
    with c2:
        st.subheader("Top Tracks (Global)")
        data = call_lastfm("chart.gettoptracks", API_KEY, limit=limit)
        tracks = data.get("tracks", {}).get("track", [])
        for t in tracks:
            artist_name = t.get("artist", {}).get("name", "")
            card(
                title=t.get("name","(unknown)"),
                subtitle=f"Artist: {artist_name} | Listeners: {t.get('listeners','-')}",
                img=image_from(t),
                href=t.get("url"),
            )

with tab2:
    st.subheader("Search Artist")
    q = st.text_input("Artist name", value=keyword or "")
    if st.button("Search Artist") and q:
        data = call_lastfm("artist.search", API_KEY, artist=q, limit=limit)
        matches = data.get("results", {}).get("artistmatches", {}).get("artist", [])
        if isinstance(matches, dict):
            matches = [matches]
        for a in matches:
            card(
                title=a.get("name","(unknown)"),
                subtitle=f"Listeners: {a.get('listeners','-')}",
                img=image_from(a),
                href=a.get("url"),
            )
    st.markdown("---")
    st.subheader("Artist Top Albums / Tracks")
    a_name = st.text_input("Exact artist name", placeholder="e.g., Taylor Swift, IU, BTS")
    c1, c2 = st.columns(2)
    with c1:
        if st.button("Get Top Albums") and a_name:
            data = call_lastfm("artist.gettopalbums", API_KEY, artist=a_name, limit=limit)
            albums = data.get("topalbums", {}).get("album", [])
            for al in albums:
                card(
                    title=al.get("name","(unknown)"),
                    subtitle=f"Playcount: {al.get('playcount','-')}",
                    img=image_from(al),
                    href=al.get("url"),
                )
    with c2:
        if st.button("Get Top Tracks") and a_name:
            data = call_lastfm("artist.gettoptracks", API_KEY, artist=a_name, limit=limit)
            tks = data.get("toptracks", {}).get("track", [])
            for t in tks:
                card(
                    title=t.get("name","(unknown)"),
                    subtitle=f"Listeners: {t.get('listeners','-')} | Playcount: {t.get('playcount','-')}",
                    img=image_from(t),
                    href=t.get("url"),
                )

with tab3:
    st.subheader("Search Track")
    tq = st.text_input("Track keyword", value=keyword or "")
    if st.button("Search Track") and tq:
        data = call_lastfm("track.search", API_KEY, track=tq, limit=limit)
        matches = data.get("results", {}).get("trackmatches", {}).get("track", [])
        if isinstance(matches, dict):
            matches = [matches]
        for t in matches:
            card(
                title=t.get("name","(unknown)"),
                subtitle=f"Artist: {t.get('artist','')}",
                img=image_from(t),
                href=t.get("url"),
            )

with tab4:
    st.subheader("Charts by Tag / Country")
    c11, c22 = st.columns(2)
    with c11:
        tag = st.text_input("Music tag (genre/mood)", placeholder="e.g., k-pop, jazz, lo-fi, indie")
        if st.button("Top Tracks by Tag") and tag:
            data = call_lastfm("tag.gettoptracks", API_KEY, tag=tag, limit=limit)
            tks = data.get("tracks", {}).get("track", [])
            for t in tks:
                card(
                    title=t.get("name","(unknown)"),
                    subtitle=f"Artist: {t.get('artist', {}).get('name','')}",
                    img=image_from(t),
                    href=t.get("url"),
                )
    with c22:
        geo = st.text_input("Country for Geo Charts", value=country or "", placeholder="e.g., Korea, United States")
        if st.button("Top Tracks by Country") and geo:
            data = call_lastfm("geo.gettoptracks", API_KEY, country=geo, limit=limit)
            tks = data.get("tracks", {}).get("track", [])
            for t in tks:
                card(
                    title=t.get("name","(unknown)"),
                    subtitle=f"Artist: {t.get('artist', {}).get('name','')} | Listeners: {t.get('listeners','-')}",
                    img=image_from(t),
                    href=t.get("url"),
                )

with tab5:
    st.markdown("""
    ### About this App
    - **Stack**: Streamlit + Last.fm Web API  
    - **How it works**: Enter your **Last.fm API Key** in the sidebar and click **Start**.  
    - **Features**: Global charts, artist search, artist top albums/tracks, tag-based charts, and country charts.  
    - **Privacy**: Your API key is kept in your browser session only (Streamlit `session_state`).  
    """)
    st.code("https://www.last.fm/api", language="text")
