"""Page registry, sidebar navigation and the shared top bar."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

import streamlit as st

from modules.app_state import (
    PAGE_KEY,
    SELECTED_DOCUMENT_KEY,
    documents,
)
from ui.components import sidebar_footer

ROOT = Path(__file__).resolve().parent.parent
LOGO = ROOT / "assets" / "logo.svg"
WORDMARK = ROOT / "assets" / "wordmark-on-dark.svg"
PREVIEW_KEY = "design_preview"

_PAGE_SPECS = (
    ("pages/1_Overview.py", "Overview", ":material/home:", "overview", True),
    ("pages/2_Documents.py", "Documents", ":material/description:", "documents", False),
    ("pages/3_Clustering.py", "Clustering", ":material/tune:", "clustering", False),
    ("pages/4_Visualization.py", "Visualization", ":material/scatter_plot:", "visualization", False),
    ("pages/5_Explore_Search.py", "Explore & search", ":material/manage_search:", "explore", False),
    (
        "pages/6_Evaluation_Export.py",
        "Evaluation & export",
        ":material/fact_check:",
        "evaluation",
        False,
    ),
)


def build_pages() -> list[st.Page]:
    """Return the six application pages in display order."""
    return [
        st.Page(
            path,
            title=title,
            icon=icon,
            url_path=slug,
            default=is_default,
        )
        for path, title, icon, slug, is_default in _PAGE_SPECS
    ]


def render_sidebar(pages: Sequence[st.Page], current: st.Page) -> None:
    """Render the brand, page links and corpus counter in the sidebar."""
    st.logo(str(WORDMARK), icon_image=str(LOGO), size="large")

    with st.sidebar:
        for page in pages:
            slug = page.url_path or page.title
            active = page.url_path == current.url_path
            key = f"nav-active-{slug}" if active else f"nav-{slug}"
            with st.container(key=key):
                st.page_link(page, label=page.title, width="stretch")

        with st.container(key="sidebar-foot"):
            sidebar_footer(len(documents()))


def render_mobile_navigation(pages: Sequence[st.Page], current: st.Page) -> None:
    """Render a compact page strip for viewports where the sidebar is hidden."""
    with st.container(key="mobile-nav", horizontal=True, gap="small"):
        for page, (_, title, icon, slug, _) in zip(pages, _PAGE_SPECS):
            active = slug == current.url_path
            key = f"mobile-nav-active-{slug}" if active else f"mobile-nav-{slug}"
            with st.container(key=key):
                st.page_link(page, label=title, icon=icon)


def preview_enabled() -> bool:
    """Return whether the approved, labelled sample preview is enabled."""
    return bool(st.session_state.get(PREVIEW_KEY, False))


def render_topbar() -> None:
    """Render global search and the clearly labelled sample preview control."""
    with st.container(key="topbar"):
        search_column, toggle_column = st.columns([5, 2], vertical_alignment="center")

        with search_column:
            with st.form("global-search", border=False, enter_to_submit=True):
                input_column, button_column = st.columns(
                    [1, 0.12], vertical_alignment="center", gap="small"
                )
                with input_column:
                    st.text_input(
                        "Search all documents",
                        placeholder="Search all documents",
                        label_visibility="collapsed",
                        key="global_search",
                    )
                with button_column:
                    submitted = st.form_submit_button(
                        "Search",
                        icon=":material/search:",
                        key="global_search_submit",
                    )

            if submitted:
                _search_everything(st.session_state.get("global_search", ""))

        with toggle_column:
            st.toggle(
                "Design preview",
                key=PREVIEW_KEY,
                help="Show the approved layout with fixed, clearly labelled sample data. Real corpus statistics are never replaced.",
            )


def _search_everything(term: str) -> None:
    """Send a top-bar query to the Documents table."""
    st.session_state["doc_search"] = term.strip()
    st.session_state[PAGE_KEY] = 0
    st.session_state[SELECTED_DOCUMENT_KEY] = None
    st.session_state["doc_filter_epoch"] = st.session_state.get("doc_filter_epoch", 0) + 1
    st.switch_page("pages/2_Documents.py")
