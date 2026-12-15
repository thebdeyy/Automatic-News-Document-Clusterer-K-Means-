"""Evaluation & Export page placeholder."""

from __future__ import annotations

from components.ui import empty_state, notice, page_header

page_header(
    "Evaluation & Export",
    "Measure cluster quality and export results.",
)

notice(
    "Clustering and ground truth required",
    "Purity and Rand Index need cluster assignments plus optional category "
    "metadata. CSV report export will be connected after clustering exists.",
)

empty_state(
    "No evaluation available",
    "Run clustering first. Documents with category metadata can then be scored "
    "against the generated clusters. No scores are fabricated at this stage.",
)
