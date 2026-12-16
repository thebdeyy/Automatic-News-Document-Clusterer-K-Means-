"""DocCluster entry point: theme, navigation shell and the current page."""

from __future__ import annotations

import streamlit as st

from modules.app_state import init_session_state
from ui.navigation import (
    build_pages,
    render_mobile_navigation,
    render_sidebar,
    render_topbar,
)
from ui.theme import apply_theme

st.set_page_config(
    page_title="DocCluster",
    page_icon="assets/favicon.svg",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_session_state()
apply_theme()

pages = build_pages()
current = st.navigation(pages, position="hidden")

render_sidebar(pages, current)
render_mobile_navigation(pages, current)
render_topbar()

current.run()
