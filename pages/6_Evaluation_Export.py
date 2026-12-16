"""Evaluation and export page: honest empty state until those features exist."""

from __future__ import annotations

import csv
import io

import streamlit as st

from modules.app_state import init_session_state
from ui import preview
from ui.components import (
    empty_state,
    head_row,
    matrix_table,
    notice,
    page_enter,
    panel_header,
    preview_notice,
    stats,
    tag,
)
from ui.navigation import preview_enabled

init_session_state()


def _actions() -> None:
    if preview_enabled():
        st.download_button(
            "Download sample CSV",
            data=_sample_csv(),
            file_name="doccluster-sample.csv",
            mime="text/csv",
            icon=":material/download:",
            type="primary",
            key="download-sample-csv",
        )
        return
    st.download_button(
        "Export CSV (not built)",
        data=b"",
        file_name="doccluster.csv",
        mime="text/csv",
        icon=":material/download:",
        disabled=True,
        key="download-real-csv",
    )


def _sample_csv() -> bytes:
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["id", "title", "source", "cluster", "distance"])
    for document in preview.documents():
        writer.writerow(
            [document["id"], document["title"], document["source"], document["cluster"] + 1, document["distance"]]
        )
    return buffer.getvalue().encode("utf-8")


def _render_preview() -> None:
    preview_notice("Evaluation and CSV export are not connected to real clustering results.")
    sample = preview.summary()
    stats(
        [
            {"label": "Purity", "value": f"{sample['purity']:.1%}", "note": "sample labels"},
            {"label": "Rand Index", "value": f"{sample['rand']:.1%}", "note": "sample labels"},
            {"label": "Labelled documents", "value": sample["documents"], "note": "sample records"},
            {"label": "Clusters", "value": sample["clusters"], "note": f"K = {sample['latest_k']}"},
        ]
    )
    with st.container(key="panel-matrix"):
        panel_header("Clusters against categories", tag_html=tag("Sample data", "warn"))
        matrix_table(preview.CATEGORIES, preview.MATRIX)
    with st.container(key="panel-export"):
        panel_header("Sample export")
        st.caption("The download contains illustrative sample rows, not this workspace’s documents.")


def render() -> None:
    """Render the Evaluation & Export page."""
    with page_enter("evaluation"):
        head_row(
            "Evaluation and export",
            "Check clusters against known categories, then download the results.",
            _actions,
        )
        if preview_enabled():
            _render_preview()
        else:
            notice(
                "Clustering and ground truth required",
                "Purity and Rand Index need cluster assignments plus optional category "
                "metadata. CSV report export is not connected yet.",
            )
            with st.container(key="panel-ground-truth"):
                panel_header("Ground truth", tag_html=tag("Labels not supplied", "warn"))
                st.html(
                    '<p class="muted">Scores compare each document’s cluster with its true '
                    "category. Without labels they cannot be calculated. A future version will "
                    'accept a CSV with <b>id</b> and <b>category</b> columns.</p>'
                )
                st.button(
                    "Upload labels (not built)",
                    icon=":material/upload:",
                    disabled=True,
                    key="upload-labels",
                )
            with st.container(key="panel-empty-evaluation"):
                empty_state(
                    "Evaluation needs a clustering result",
                    "Run an experiment first. Scores also need a known category for each document.",
                    icon_name="lock",
                    dots=True,
                )
                with st.container(horizontal=True, horizontal_alignment="center"):
                    if st.button(
                        "Set up an experiment",
                        icon=":material/tune:",
                        type="primary",
                        key="evaluation-setup",
                    ):
                        st.switch_page("pages/3_Clustering.py")


render()
