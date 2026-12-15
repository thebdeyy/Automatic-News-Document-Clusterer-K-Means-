"""Visualization page placeholder."""

from __future__ import annotations

from components.ui import empty_state, notice, page_header

page_header(
    "Visualization",
    "Inspect cluster structure and K-Means convergence.",
)

notice(
    "Not connected",
    "Cluster visuals require a clustering result. Interactive cluster plots "
    "and the SSE convergence chart will appear here after the ML engine runs.",
)

empty_state(
    "No clustering results to visualize",
    "Run clustering on the Clustering page first. This stage does not generate "
    "placeholder clusters or convergence data.",
)
