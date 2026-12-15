"""Clustering page placeholder."""

from __future__ import annotations

import streamlit as st

from components.ui import empty_state, notice, page_header
from modules.app_state import documents

page_header(
    "Clustering",
    "Configure and run K-Means over the working corpus.",
)

notice(
    "Not connected",
    "The clustering engine is not implemented yet. This page will host "
    "TF-IDF settings, cluster count, and centroid initialization.",
)

count = len(documents())
empty_state(
    "No clustering run yet",
    (
        f"{count} document{'s are' if count != 1 else ' is'} loaded. "
        if count
        else "The document corpus is empty. "
    )
    + "Once the ML engine is connected, this page will run K-Means and show "
    "iteration details. No results are simulated at this stage.",
)

st.caption(
    "Planned controls: TF-IDF configuration, cluster count, random or "
    "furthest-document initialization, and convergence settings."
)
