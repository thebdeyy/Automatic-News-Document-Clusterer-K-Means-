"""Explore & Search page: honest empty state until clustering is available."""

from __future__ import annotations

import streamlit as st

from modules.app_state import init_session_state
from ui import preview
from ui.components import (
    empty_state,
    esc,
    head_row,
    keyword_rows,
    notice,
    page_enter,
    panel_header,
    preview_notice,
    tag,
)
from ui.navigation import preview_enabled

init_session_state()

_CLUSTER_KEY = "explore_cluster"
_DOCUMENT_KEY = "explore_document"


def _render_preview() -> None:
    cluster_index = st.selectbox(
        "Sample cluster",
        range(len(preview.CLUSTER_NAMES)),
        format_func=lambda index: preview.CLUSTER_NAMES[index],
        key=_CLUSTER_KEY,
    )
    query = st.text_input("Search sample documents", placeholder="Try a title or word")
    matching = [
        row for row in preview.documents()
        if row["cluster"] == cluster_index
        and query.casefold() in f"{row['title']}\n{row['content']}".casefold()
    ]
    current_id = st.session_state.get(_DOCUMENT_KEY)
    current = next((row for row in matching if row["id"] == current_id), None)
    left, middle, right = st.columns([0.75, 1.1, 1], gap="large")
    with left:
        with st.container(key="panel-cluster-list"):
            panel_header("Sample clusters")
            for index, name in enumerate(preview.CLUSTER_NAMES):
                st.caption(f"{name} · {preview.cluster_sizes()[index]} documents")
    with middle:
        with st.container(key="panel-keywords"):
            panel_header(
                preview.CLUSTER_NAMES[cluster_index],
                tag_html=tag("Sample data", "warn"),
            )
            keyword_rows(preview.CLUSTER_KEYWORDS[cluster_index], cluster_index)
        with st.container(key="panel-articles"):
            panel_header("Documents", note=f"{len(matching)} matching sample records")
            for row in matching:
                if st.button(row["title"], key=f"preview-doc-{row['id']}", width="stretch"):
                    st.session_state[_DOCUMENT_KEY] = row["id"]
                    st.rerun()
    with right:
        with st.container(key="panel-reader"):
            panel_header("Reader")
            if current is None:
                st.caption("Choose a sample document to read its text and metadata.")
            else:
                st.html(
                    f'<h2>{esc(current["title"])}</h2>'
                    f'<div class="reader-meta"><span class="tag">{esc(current["category"])}</span>'
                    f'<span class="tag">{esc(current["source"])}</span></div>'
                    f'<p>{esc(current["content"])}</p>'
                )

def _render_empty() -> None:
    with st.container(key="panel-empty-explore"):
        empty_state(
            "Nothing to explore yet",
            "Clusters, keywords and ranked search results appear after a clustering run.",
            icon_name="search",
            dots=True,
        )
        with st.container(horizontal=True, horizontal_alignment="center"):
            if st.button(
                "Set up an experiment",
                icon=":material/tune:",
                type="primary",
                key="explore-setup",
            ):
                st.switch_page("pages/3_Clustering.py")


def render() -> None:
    """Render the Explore & Search page."""
    with page_enter("explore"):
        head_row(
            "Explore clusters",
            "Move between groups, read their keywords and open any article.",
        )

        if preview_enabled():
            preview_notice("Cluster search and retrieval use illustrative sample records.")
            _render_preview()
        else:
            notice(
                "Clustering required",
                "Cluster exploration and retrieval become available after the corpus "
                "has been clustered. Keyword extraction is not connected yet.",
            )
            _render_empty()


render()
