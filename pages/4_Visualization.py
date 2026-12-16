"""Visualization page: honest empty state until clustering is available."""

from __future__ import annotations

import streamlit as st

from modules.app_state import init_session_state
from ui import preview
from ui.charts import cluster_map_figure, sse_figure
from ui.components import (
    cluster_distribution,
    esc,
    empty_state,
    head_row,
    notice,
    page_enter,
    panel_header,
    preview_notice,
    tag,
)
from ui.navigation import preview_enabled

init_session_state()


def _render_empty() -> None:
    with st.container(key="panel-empty-visualization"):
        empty_state(
            "No clustering result to plot",
            "Run an experiment and each document appears here as a point, with its "
            "cluster centroid.",
            icon_name="chart",
            dots=True,
        )
        with st.container(horizontal=True, horizontal_alignment="center"):
            if st.button(
                "Set up an experiment",
                icon=":material/tune:",
                type="primary",
                key="visualization-setup",
            ):
                st.switch_page("pages/3_Clustering.py")


def _legend() -> None:
    rows = "".join(
        f'<div class="legend-row"><span class="dot" style="--c:var(--c{index + 1})"></span>'
        f"<span>{esc(name)}</span><span class=\"legend-count\">{size}</span></div>"
        for index, (name, size) in enumerate(zip(preview.CLUSTER_NAMES, preview.cluster_sizes()))
    )
    st.html(f'<div class="legend">{rows}</div>')


def _render_preview() -> None:
    sample = preview.documents()
    history = preview.history()
    map_column, aside_column = st.columns([1.55, 0.55], gap="large")
    with map_column:
        with st.container(key="panel-map"):
            panel_header("2D projection", tag_html=tag("Sample data", "warn"))
            st.plotly_chart(
                cluster_map_figure(
                    sample,
                    history,
                    animate=True,
                    height=440,
                    cluster_names=preview.CLUSTER_NAMES,
                ),
                theme=None,
                config={"displayModeBar": False, "responsive": True},
                key="cluster-map",
            )
            st.caption("Press Play or move the iteration slider to watch the sample centroids move.")
    with aside_column:
        with st.container(key="panel-legend"):
            panel_header("Clusters")
            st.caption("Colour identifies the sample cluster.")
            _legend()
        with st.container(key="panel-point"):
            panel_header("Point details")
            st.caption("Hover a point to read its sample title and category.")
    sse_column, distribution_column = st.columns(2, gap="large")
    with sse_column:
        with st.container(key="panel-sse"):
            panel_header("SSE by iteration", note="Lower is tighter")
            st.plotly_chart(
                sse_figure(history, height=240),
                theme=None,
                config={"displayModeBar": False, "responsive": True},
                key="sse-chart",
            )
    with distribution_column:
        with st.container(key="panel-distribution"):
            panel_header("Documents per cluster")
            cluster_distribution(preview.cluster_sizes(), preview.CLUSTER_NAMES)


def render() -> None:
    """Render the Visualization page."""
    with page_enter("visualization"):
        head_row(
            "Cluster map",
            "Documents that sit close together use similar words.",
        )

        if preview_enabled():
            preview_notice("Plotting and convergence tracking are not built for real workspace data yet.")
            _render_preview()
        else:
            notice(
                "No clustering result yet",
                "Cluster visuals and the SSE convergence chart require a completed "
                "K-Means run. Nothing is plotted until the engine exists.",
            )
            _render_empty()


render()
