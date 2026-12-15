"""Explore & Search page placeholder."""

from __future__ import annotations

from components.ui import empty_state, notice, page_header

page_header(
    "Explore & Search",
    "Browse clusters, keywords, and matching documents.",
)

notice(
    "Clustering required",
    "Cluster exploration and retrieval become available after the corpus has "
    "been clustered. Keyword extraction will be connected in a later stage.",
)

empty_state(
    "Nothing to explore yet",
    "Import documents on the Documents page and run clustering when the ML "
    "engine is available.",
)
