"""Reusable page-level presentation helpers."""

from __future__ import annotations

import html

import streamlit as st


def page_header(title: str, subtitle: str = "") -> None:
    """Render the primary page heading and supporting subtitle."""
    subtitle_html = (
        f'<div class="dc-page-subtitle">{html.escape(subtitle)}</div>' if subtitle else ""
    )
    st.markdown(
        f'<div class="dc-page-head">'
        f'<h1 class="dc-page-title">{html.escape(title)}</h1>'
        f"{subtitle_html}</div>",
        unsafe_allow_html=True,
    )


def section_label(text: str) -> None:
    """Render a small uppercase section label."""
    st.markdown(f'<div class="dc-section">{html.escape(text)}</div>', unsafe_allow_html=True)


def empty_state(title: str, body: str) -> None:
    """Render a neutral empty-state panel."""
    st.markdown(
        f'<div class="dc-empty">'
        f'<div class="dc-empty-title">{html.escape(title)}</div>'
        f'<div class="dc-empty-body">{html.escape(body)}</div>'
        f"</div>",
        unsafe_allow_html=True,
    )


def notice(label: str, message: str) -> None:
    """Render an inline informational notice."""
    st.markdown(
        f'<div class="dc-notice">'
        f'<span class="dc-notice-label">{html.escape(label)}</span>'
        f"<span>{html.escape(message)}</span>"
        f"</div>",
        unsafe_allow_html=True,
    )


def detail_meta(items: list[tuple[str, str]]) -> None:
    """Render document metadata as compact pills."""
    pills = "".join(
        f'<span class="dc-pill">{html.escape(label)}<strong>{html.escape(value)}</strong></span>'
        for label, value in items
    )
    st.markdown(f'<div class="dc-detail-meta">{pills}</div>', unsafe_allow_html=True)
