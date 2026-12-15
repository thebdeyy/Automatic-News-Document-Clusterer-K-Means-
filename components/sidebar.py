"""Persistent sidebar branding and footer for DocCluster."""

from __future__ import annotations

import streamlit as st

_BRAND_HTML = """
<div class="dc-brand">
  <svg width="32" height="32" viewBox="0 0 32 32" fill="none" aria-hidden="true">
    <path d="M9 10.5L16 16L23 8.5M16 16L9.5 23.5M16 16L24 23"
          stroke="#22D3EE" stroke-opacity="0.5" stroke-width="1.4"/>
    <circle cx="8" cy="10" r="3" fill="#101827" stroke="#22D3EE" stroke-width="1.5"/>
    <circle cx="24" cy="8" r="2.4" fill="#101827" stroke="#22D3EE" stroke-width="1.4"/>
    <circle cx="9" cy="24" r="2.4" fill="#101827" stroke="#22D3EE" stroke-width="1.4"/>
    <circle cx="24" cy="23" r="2.4" fill="#101827" stroke="#0891B2" stroke-width="1.4"/>
    <circle cx="16" cy="16" r="3.2" fill="#22D3EE"/>
  </svg>
  <div>
    <span class="dc-brand-name">DocCluster</span>
    <span class="dc-brand-sub">Automatic News &amp; Document Clusterer</span>
  </div>
</div>
"""

_FOOTER_HTML = """
<div class="dc-footer">
  <span>v0.1.0</span>
  <span class="dc-status">Development</span>
</div>
"""


def render_brand() -> None:
    """Render the application mark, name, and subtitle in the sidebar."""
    with st.sidebar:
        st.markdown(_BRAND_HTML, unsafe_allow_html=True)


def render_footer() -> None:
    """Render the project version and development status in the sidebar."""
    with st.sidebar:
        st.markdown(_FOOTER_HTML, unsafe_allow_html=True)
