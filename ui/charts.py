"""Plotly figures for the cluster map and the SSE convergence chart.

``cluster_map_figure`` accepts an iteration history shaped as a list of frames
with ``centroids`` (one ``(x, y)`` per cluster),
``labels`` (one cluster index per document) and ``sse``. The ML engine can
pass its real history without changing this module.
"""

from __future__ import annotations

import html
from collections.abc import Sequence
from typing import Any

import plotly.graph_objects as go

CLUSTER_COLORS = (
    "#5b9bff",
    "#eda23a",
    "#3fbf8f",
    "#e0719f",
    "#a28cf2",
    "#4fc3d9",
    "#d9cf55",
    "#f0805a",
)

_TEXT = "#f2f2f3"
_MUTED = "#98989f"
_GRID = "#343437"
_BG = "#1a1a1b"
_SURFACE = "#222223"


def _color(index: int) -> str:
    return CLUSTER_COLORS[index % len(CLUSTER_COLORS)]


def _base_layout(height: int = 420, *, top: int = 8, bottom: int = 8, left: int = 8) -> dict[str, Any]:
    return dict(
        height=height,
        margin=dict(l=left, r=8, t=top, b=bottom),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor=_BG,
        font=dict(family="Figtree, system-ui, sans-serif", color=_MUTED, size=12),
        hoverlabel=dict(
            bgcolor=_SURFACE,
            bordercolor="#47474b",
            font=dict(family="Figtree, system-ui, sans-serif", color=_TEXT, size=12),
        ),
    )


def _axes(figure: go.Figure) -> None:
    axis = dict(
        showgrid=True,
        gridcolor=_GRID,
        zeroline=False,
        showline=False,
        ticks="",
        showticklabels=False,
        fixedrange=True,
    )
    figure.update_xaxes(**axis)
    figure.update_yaxes(**axis)


def _point_colors(labels: Sequence[int]) -> list[str]:
    return [_color(label) for label in labels]


def _hover_text(document: dict[str, Any], name: str) -> str:
    return (
        f"{html.escape(name)}<br><b>{html.escape(str(document['title']))}</b><br>"
        f"{html.escape(str(document.get('category') or 'No category'))}"
    )


def cluster_map_figure(
    documents: Sequence[dict[str, Any]],
    history: Sequence[dict[str, Any]],
    *,
    animate: bool = True,
    height: int = 420,
    cluster_names: Sequence[str] | None = None,
) -> go.Figure:
    """Build the cluster map, optionally with play/pause and an iteration slider.

    Autoplay is never enabled: the initial view is iteration 0 and motion only
    starts when the reader presses Play or moves the iteration slider.
    """
    if not documents or not history:
        raise ValueError("A cluster map needs documents and at least one iteration.")

    first = history[0]
    last = history[-1]
    labels = list(first["labels"])
    centroids = list(first["centroids"])

    names = [
        cluster_names[index]
        if cluster_names is not None and index < len(cluster_names)
        else f"Cluster {index + 1}"
        for index in range(len(centroids))
    ]
    point_traces = []
    for index, name in enumerate(names):
        points = [
            (document, label)
            for document, label in zip(documents, labels)
            if label == index
        ]
        point_traces.append(
            go.Scatter(
                x=[document["x"] for document, _ in points],
                y=[document["y"] for document, _ in points],
                mode="markers",
                marker=dict(
                    size=9,
                    color=_color(index),
                    opacity=0.92,
                    line=dict(color=_BG, width=1),
                ),
                text=[_hover_text(document, name) for document, _ in points],
                hovertemplate="%{text}<extra></extra>",
                name=name,
                showlegend=True,
            )
        )

    centroid_traces = [
        go.Scatter(
            x=[centroids[index][0]],
            y=[centroids[index][1]],
            mode="markers",
            marker=dict(
                symbol="circle-cross",
                size=15,
                color=_color(index),
                line=dict(color=_BG, width=2),
            ),
            text=[f"{names[index]} centroid"],
            hovertemplate="%{text}<extra></extra>",
            name=f"Centroid {index + 1}",
            showlegend=False,
        )
        for index in range(len(centroids))
    ]

    figure = go.Figure(data=[*point_traces, *centroid_traces])
    _axes(figure)
    figure.update_layout(
        **_base_layout(
            height,
            top=44 if animate else 8,
            bottom=56 if animate else 8,
        )
    )

    if not animate:
        # Static view: show the converged frame.
        for index, trace in enumerate(point_traces):
            points = [
                (document, label)
                for document, label in zip(documents, last["labels"])
                if label == index
            ]
            trace.x = [document["x"] for document, _ in points]
            trace.y = [document["y"] for document, _ in points]
            trace.text = [_hover_text(document, names[index]) for document, _ in points]
        for index, centre in enumerate(last["centroids"]):
            figure.data[len(point_traces) + index].x = [centre[0]]
            figure.data[len(point_traces) + index].y = [centre[1]]
        return figure

    frames = []
    for step, frame in enumerate(history):
        frame_documents = []
        for index, name in enumerate(names):
            points = [
                (document, label)
                for document, label in zip(documents, frame["labels"])
                if label == index
            ]
            frame_documents.append(
                go.Scatter(
                    x=[document["x"] for document, _ in points],
                    y=[document["y"] for document, _ in points],
                    marker=dict(color=_color(index), size=9),
                    text=[_hover_text(document, name) for document, _ in points],
                )
            )
        frame_centroids = [
            go.Scatter(x=[centre[0]], y=[centre[1]])
            for centre in frame["centroids"]
        ]
        frames.append(
            go.Frame(
                data=[*frame_documents, *frame_centroids],
                name=str(step),
                layout={"title": None},
            )
        )
    figure.frames = frames

    figure.update_layout(
        updatemenus=[
            dict(
                type="buttons",
                direction="right",
                showactive=False,
                x=1,
                y=1.08,
                xanchor="right",
                yanchor="top",
                pad=dict(r=4, t=4),
                bgcolor=_SURFACE,
                bordercolor="#47474b",
                borderwidth=1,
                font=dict(color=_TEXT, size=12),
                buttons=[
                    dict(
                        label="Play",
                        method="animate",
                        args=[
                            None,
                            dict(
                                frame=dict(duration=650, redraw=True),
                                transition=dict(duration=280, easing="cubic-in-out"),
                                fromcurrent=True,
                                mode="immediate",
                            ),
                        ],
                    ),
                    dict(
                        label="Pause",
                        method="animate",
                        args=[
                            [None],
                            dict(
                                frame=dict(duration=0, redraw=False),
                                transition=dict(duration=0),
                                mode="immediate",
                            ),
                        ],
                    ),
                ],
            )
        ],
        sliders=[
            dict(
                active=0,
                currentvalue=dict(
                    prefix="Iteration ",
                    font=dict(color=_TEXT, size=12),
                ),
                steps=[
                    dict(
                        label=str(step),
                        method="animate",
                        args=[
                            [str(step)],
                            dict(
                                mode="immediate",
                                frame=dict(duration=0, redraw=True),
                                transition=dict(duration=0),
                            ),
                        ],
                    )
                    for step in range(len(history))
                ],
                pad=dict(l=4, r=4, t=28, b=0),
                len=0.72,
                x=0.02,
                y=0,
                bgcolor=_GRID,
                bordercolor=_GRID,
                tickcolor=_MUTED,
                font=dict(color=_MUTED, size=11),
            )
        ],
    )
    return figure


def sse_figure(history: Sequence[dict[str, Any]], *, height: int = 260) -> go.Figure:
    """Build the SSE-by-iteration line chart."""
    figure = go.Figure(
        go.Scatter(
            x=list(range(len(history))),
            y=[frame["sse"] for frame in history],
            mode="lines+markers",
            line=dict(color=CLUSTER_COLORS[0], width=2, shape="spline"),
            marker=dict(size=6, color=CLUSTER_COLORS[0]),
            fill="tozeroy",
            fillcolor="rgba(91,155,255,0.12)",
            hovertemplate="Iteration %{x}<br>SSE %{y:.2f}<extra></extra>",
        )
    )
    _axes(figure)
    figure.update_layout(**_base_layout(height, left=44))
    figure.update_xaxes(showgrid=False, showticklabels=True, tickfont=dict(color=_MUTED))
    figure.update_yaxes(
        showgrid=True,
        showticklabels=True,
        tickfont=dict(color=_MUTED),
        tickformat=".0f",
        rangemode="tozero",
    )
    figure.update_layout(hovermode="x unified")
    return figure
