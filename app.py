"""DocCluster application shell.

Run with: streamlit run app.py
"""

from __future__ import annotations

import streamlit as st

from components.navigation import build_pages, render_sidebar_navigation
from components.sidebar import render_brand, render_footer
from components.theme import apply_theme
from modules.app_state import init_session_state

st.set_page_config(
    page_title="DocCluster",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_session_state()
apply_theme()

pages = build_pages()
navigation = st.navigation(pages, position="hidden")

render_brand()
render_sidebar_navigation(pages, navigation)
render_footer()
navigation.run()
