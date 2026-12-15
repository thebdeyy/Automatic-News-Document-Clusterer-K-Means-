"""Overview page: product context and current empty state."""

from __future__ import annotations

import streamlit as st

from components.ui import empty_state, notice, page_header, section_label
from modules.app_state import documents

page_header("Overview", "Automatic News & Document Clusterer")

st.markdown(
    "DocCluster imports news articles and text documents, then groups them into "
    "topic-based clusters using TF-IDF vectorization and K-Means. The workspace is "
    "organized around a single working corpus, so every page sees the same documents."
)

notice(
    "Status",
    "Clustering has not been run yet. This page will show corpus and cluster "
    "summaries once the ML engine is connected.",
)

count = len(documents())
if count:
    st.caption(f"Current corpus: {count} document{'s' if count != 1 else ''} ready for clustering.")
    empty_state(
        "No clustering results yet",
        "Your documents are loaded. Clustering is not connected at this stage, so no "
        "cluster labels, centroids, or evaluation scores exist.",
    )
else:
    empty_state(
        "No documents yet",
        "Start on the Documents page to upload TXT or CSV files, or paste headlines "
        "manually. Clustering will become available in the next development stage.",
    )

st.page_link("pages/2_Documents.py", label="Open Documents", icon=":material/arrow_forward:")

section_label("Planned workflow")
st.markdown(
    "1. **Import** — upload TXT/CSV files or paste headlines.\n"
    "2. **Prepare** — clean and vectorize the corpus with TF-IDF.\n"
    "3. **Cluster** — run K-Means with random or furthest-document initialization.\n"
    "4. **Explore** — inspect clusters, keywords, convergence, and quality metrics."
)
