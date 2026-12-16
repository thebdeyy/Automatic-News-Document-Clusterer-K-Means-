"""Clustering page: experiment setup, honestly disabled until the engine exists."""

from __future__ import annotations

import streamlit as st

from modules.app_state import documents, init_session_state
from modules.document_manager import dataset_summary
from ui import preview
from ui.components import (
    empty_state,
    esc,
    head_row,
    notice,
    page_enter,
    panel_header,
    preview_notice,
    steps,
)
from ui.navigation import preview_enabled

init_session_state()

_STEPS = (
    ("Place K starting centroids.", ""),
    ("Assign each document to its nearest centroid.", ""),
    ("Move each centroid to the mean of its documents.", ""),
    ("Repeat until no document changes cluster.", ""),
)


def _dataset_line(count: int, files: int) -> str:
    noun = "document" if count == 1 else "documents"
    file_noun = "source file" if files == 1 else "source files"
    return (
        f"{count} {noun} from {files} {file_noun}. Text is cleaned and weighted with "
        "TF-IDF before clustering."
    )


def _render_empty() -> None:
    with st.container(key="panel-empty-clustering"):
        empty_state(
            "Import documents before clustering",
            "K-Means needs at least as many documents as clusters.",
            icon_name="tune",
            dots=True,
        )
        with st.container(horizontal=True, horizontal_alignment="center"):
            if st.button(
                "Import documents",
                icon=":material/upload:",
                type="primary",
                key="clustering-import",
            ):
                st.switch_page("pages/2_Documents.py")


def _render_setup(
    count: int,
    files: int,
    *,
    enabled: bool,
    sample: bool = False,
) -> None:
    main_column, side_column = st.columns([1, 0.42], gap="large")

    with main_column:
        with st.container(key="panel-dataset"):
            panel_header("Dataset")
            st.html(
                f'<p class="muted">{esc(_dataset_line(count, files))}</p>'
            )

        with st.container(key="panel-k"):
            panel_header("Number of clusters (K)")
            k = st.slider(
                "Number of clusters (K)",
                2,
                8,
                4,
                disabled=not enabled,
                label_visibility="collapsed",
                key="clustering-k",
            )
            st.caption(
                "How many topic groups to create. Too few mixes topics together; "
                "too many splits one topic apart. Range is 2 to 8."
            )

        init_column, iterations_column = st.columns(2, gap="medium")
        with init_column:
            with st.container(key="panel-init"):
                initialization = st.selectbox(
                    "Initialization",
                    ["Furthest-Document", "Random"],
                    disabled=not enabled,
                    key="clustering-init",
                )
                st.caption(
                    "Furthest-Document spreads the first centroids out. "
                    "Random picks documents at random."
                )
        with iterations_column:
            with st.container(key="panel-iterations"):
                iterations = st.number_input(
                    "Maximum iterations",
                    min_value=1,
                    max_value=500,
                    value=100,
                    step=10,
                    disabled=not enabled,
                    key="clustering-iterations",
                )
                st.caption(
                    "Stops the run at this limit if assignments are still changing."
                )

    with side_column:
        with st.container(key="panel-run"):
            panel_header("Run summary")
            st.html(
                '<dl class="summary">'
                f"<dt>Documents</dt><dd>{count}</dd>"
                f"<dt>Clusters</dt><dd>{k}</dd>"
                f"<dt>Start</dt><dd>{esc(initialization)}</dd>"
                f"<dt>Iteration limit</dt><dd>{int(iterations)}</dd>"
                "</dl>"
            )
            st.button(
                "Run clustering",
                icon=":material/play_arrow:",
                type="primary",
                disabled=True,
                width="stretch",
                key="clustering-run",
            )
            if sample:
                st.caption("Preview only — no run is executed.")
                if st.button(
                    "View sample result",
                    icon=":material/arrow_forward:",
                    width="stretch",
                    key="clustering-see-result",
                ):
                    st.switch_page("pages/4_Visualization.py")
            else:
                st.caption("Connect the K-Means engine to run an experiment.")

        with st.container(key="panel-how"):
            panel_header("How a run works")
            st.html(
                '<ol class="steps">'
                + "".join(
                    f"<li><b>{index}</b><span>{esc(text)}</span></li>"
                    for index, (text, _) in enumerate(_STEPS, start=1)
                )
                + "</ol>"
            )


def render() -> None:
    """Render the Clustering page."""
    with page_enter("clustering"):
        head_row(
            "Set up an experiment",
            "Each run splits the collection into K groups of similar documents.",
        )

        if preview_enabled():
            preview_notice("The K-Means engine is not built in the app yet.")
            sample = preview.summary()
            _render_setup(sample["documents"], sample["files"], enabled=True, sample=True)
        else:
            notice(
                "Not built yet",
                "TF-IDF vectorization, K-Means and iteration tracking are not implemented "
                "in this application yet. The controls below show the planned setup.",
            )
            stored = documents()
            if not stored:
                _render_empty()
            else:
                summary = dataset_summary(stored)
                _render_setup(
                    summary["documents"],
                    summary["files"],
                    enabled=False,
                )


render()
