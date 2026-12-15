"""Document summary, table, and detail rendering components."""

from __future__ import annotations

import html
from collections.abc import Sequence
from typing import Any

import pandas as pd
import streamlit as st

from modules.document_manager import content_preview

_EMPTY = "—"


def render_summary(summary: dict[str, int]) -> None:
    """Render dataset counts as three metric cards."""
    total, files, categorized = st.columns(3)
    total.metric("Total documents", summary["documents"])
    files.metric("Source files", summary["files"])
    categorized.metric("With category", summary["categorized"])


def build_table_frame(documents: Sequence[dict[str, Any]]) -> pd.DataFrame:
    """Convert normalized documents into the display table."""
    return pd.DataFrame(
        [
            {
                "ID": document["id"],
                "Title": document["title"],
                "Source": document["source"],
                "Category": document.get("category") or _EMPTY,
                "Content Preview": content_preview(document["content"]),
            }
            for document in documents
        ]
    )


def render_table(documents: Sequence[dict[str, Any]], *, key: str) -> str | None:
    """Render a selectable dataframe and return the selected document id."""
    if not documents:
        return None

    event = st.dataframe(
        build_table_frame(documents),
        key=key,
        hide_index=True,
        width="stretch",
        on_select="rerun",
        selection_mode="single-row",
        column_config={
            "ID": st.column_config.TextColumn("ID", width="small"),
            "Title": st.column_config.TextColumn("Title", width="medium"),
            "Source": st.column_config.TextColumn("Source", width="small"),
            "Category": st.column_config.TextColumn("Category", width="small"),
            "Content Preview": st.column_config.TextColumn(
                "Content Preview", width="large"
            ),
        },
    )

    selected_rows = getattr(getattr(event, "selection", None), "rows", [])
    if selected_rows:
        index = selected_rows[0]
        if 0 <= index < len(documents):
            return str(documents[index]["id"])
    return None


def render_details(document: dict[str, Any]) -> None:
    """Render the full content and metadata for one document."""
    meta = [
        ("ID", str(document["id"])),
        ("Source", str(document["source"])),
        ("Category", str(document.get("category") or "Not provided")),
    ]
    pills = "".join(
        f'<span class="dc-pill">{html.escape(label)}'
        f"<strong>{html.escape(value)}</strong></span>"
        for label, value in meta
    )
    st.markdown(
        f'<div class="dc-detail-meta">{pills}</div>'
        f'<div class="dc-detail-content">{html.escape(str(document["content"]))}</div>',
        unsafe_allow_html=True,
    )
