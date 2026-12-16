"""Overview page: workspace summary and the honest pre-engine state."""

from __future__ import annotations

import streamlit as st

from modules.app_state import documents, init_session_state
from modules.document_manager import dataset_summary
from ui import preview
from ui.charts import cluster_map_figure
from ui.components import (
    cluster_distribution,
    empty_state,
    head_row,
    history_table,
    notice,
    page_enter,
    panel_header,
    preview_notice,
    stats,
    steps,
    tag,
)
from ui.navigation import preview_enabled

init_session_state()

_WORKFLOW = (
    ("Import documents", "Upload TXT or CSV files, or paste headlines."),
    ("Choose K and initialization", "Decide how many groups to look for."),
    ("Inspect the clusters", "Read keywords, articles and convergence."),
)


def _open(page: str) -> None:
    st.switch_page(page)


def _actions() -> None:
    if st.button(
        "Import documents",
        icon=":material/upload:",
        key="overview-import",
    ):
        _open("pages/2_Documents.py")
    if st.button(
        "Start an experiment",
        icon=":material/play_arrow:",
        type="primary",
        key="overview-start",
    ):
        _open("pages/3_Clustering.py")


def _render_empty_corpus() -> None:
    with st.container(key="panel-start"):
        st.html(
            "<h2>Start with your first documents</h2>"
            '<p class="muted">Nothing is loaded yet. Three steps take you from raw '
            "text to topic groups.</p>"
        )
        steps(_WORKFLOW)
        if st.button(
            "Import documents",
            icon=":material/upload:",
            type="primary",
            key="overview-empty-import",
        ):
            _open("pages/2_Documents.py")


def _render_loaded_corpus() -> None:
    stored = documents()
    summary = dataset_summary(stored)

    stats(
        [
            {"label": "Documents", "value": summary["documents"], "note": "in this session"},
            {"label": "Source files", "value": summary["files"], "note": "excluding manual input"},
            {
                "label": "With category",
                "value": summary["categorized"],
                "note": "available for evaluation later",
            },
            {"label": "Clusters", "value": "—", "note": "not run yet"},
        ]
    )

    notice(
        "No clustering run yet",
        "Your documents are ready. TF-IDF vectorization, K-Means and evaluation are "
        "not connected, so no cluster labels or scores exist.",
    )

    with st.container(key="panel-workflow"):
        panel_header("Workflow")
        steps(_WORKFLOW, done=1)
        empty_state(
            "No clustering results yet",
            "The corpus is loaded. Once the ML engine is connected this page will show "
            "cluster sizes, the latest run and purity.",
            icon_name="chart",
        )


def _render_preview() -> None:
    sample = preview.summary()
    preview_notice("Clustering history is not built in the app yet.")
    stats(
        [
            {"label": "Documents", "value": sample["documents"], "note": preview.SOURCE_NAME},
            {"label": "Experiments", "value": 3, "note": "sample history"},
            {"label": "Latest run", "value": f"K = {sample['latest_k']}", "note": "furthest-document start"},
            {"label": "Purity", "value": f"{sample['purity']:.1%}", "note": "sample category labels"},
        ]
    )
    map_column, sizes_column = st.columns([1.6, 0.6], gap="large")
    with map_column:
        with st.container(key="panel-mini-map"):
            panel_header("Latest cluster map", note="Sample data")
            st.plotly_chart(
                cluster_map_figure(
                    preview.documents(),
                    preview.history(),
                    animate=False,
                    height=300,
                    cluster_names=preview.CLUSTER_NAMES,
                ),
                theme=None,
                config={"displayModeBar": False, "responsive": True},
                key="overview-mini-map",
            )
    with sizes_column:
        with st.container(key="panel-cluster-sizes"):
            panel_header("Cluster sizes")
            cluster_distribution(preview.cluster_sizes(), preview.CLUSTER_NAMES)
    with st.container(key="panel-history"):
        panel_header("Experiment history", tag_html=tag("Sample", "warn"))
        history_table(preview.experiment_history())


def render() -> None:
    """Render the Overview page."""
    with page_enter("overview"):
        head_row(
            "Your workspace",
            "Group news and documents by topic with TF-IDF and K-Means.",
            _actions,
        )

        if preview_enabled():
            _render_preview()
        elif documents():
            _render_loaded_corpus()
        else:
            _render_empty_corpus()


render()
