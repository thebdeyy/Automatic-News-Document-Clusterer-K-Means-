"""Page registry and sidebar navigation for DocCluster."""

from __future__ import annotations

from collections.abc import Sequence

import streamlit as st


def build_pages() -> list[st.Page]:
    """Return the six application pages in display order."""
    return [
        st.Page(
            "pages/1_Overview.py",
            title="Overview",
            icon=":material/dashboard:",
            default=True,
        ),
        st.Page(
            "pages/2_Documents.py",
            title="Documents",
            icon=":material/description:",
        ),
        st.Page(
            "pages/3_Clustering.py",
            title="Clustering",
            icon=":material/hub:",
        ),
        st.Page(
            "pages/4_Visualization.py",
            title="Visualization",
            icon=":material/scatter_plot:",
        ),
        st.Page(
            "pages/5_Explore_Search.py",
            title="Explore & Search",
            icon=":material/search:",
        ),
        st.Page(
            "pages/6_Evaluation_Export.py",
            title="Evaluation & Export",
            icon=":material/assessment:",
        ),
    ]


def render_sidebar_navigation(
    pages: Sequence[st.Page],
    current_page: st.Page,
) -> None:
    """Render page links below the brand.

    Routing is handled by ``st.navigation(position="hidden")`` in the
    entrypoint. Each link is wrapped in a keyed container so the theme can
    highlight the current page, since ``st.page_link`` does not expose an
    active-state class itself.
    """
    with st.sidebar:
        for page in pages:
            is_active = page.title == current_page.title
            wrapper_key = (
                f"nav-active-{page.title.lower().replace(' ', '-').replace('&', 'and')}"
                if is_active
                else f"nav-{page.title.lower().replace(' ', '-').replace('&', 'and')}"
            )
            with st.container(key=wrapper_key):
                st.page_link(page, width="stretch")
