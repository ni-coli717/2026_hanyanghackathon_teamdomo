from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="KoNect 특별 세션 발표", layout="wide", initial_sidebar_state="collapsed")
st.markdown("""
<style>
html, body, .stApp { overflow: hidden !important; background: white !important; }
header, footer, [data-testid="stDecoration"], [data-testid="stToolbar"], [data-testid="stStatusWidget"], [data-testid="stSidebar"] { display: none !important; }
[data-testid="stMainBlockContainer"] { max-width: none; padding: 0 !important; margin: 0 !important; }
[data-testid="stAppViewContainer"], [data-testid="stMain"] { overflow: hidden !important; }
iframe { position: fixed !important; inset: 0 !important; width: 100vw !important; height: 100dvh !important; border: 0 !important; z-index: 99999; }
</style>
""", unsafe_allow_html=True)
components.html(Path(__file__).with_name("poster.html").read_text(encoding="utf-8"), height=720, scrolling=False)
