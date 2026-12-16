"""Load the DocCluster stylesheet and local Figtree fonts."""

from __future__ import annotations

import base64
from functools import lru_cache
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
STYLES = Path(__file__).resolve().parent / "styles"
FONTS = ROOT / "assets" / "fonts"

# Order matters: tokens define the variables the other files consume.
_STYLESHEETS = (
    "tokens.css",
    "layout.css",
    "components.css",
    "animations.css",
    # Internal Streamlit selectors last so they win against the design rules.
    "streamlit-internal.css",
)


def _data_uri(path: Path) -> str:
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:font/woff2;base64,{encoded}"


@lru_cache(maxsize=1)
def stylesheet() -> str:
    """Return the full CSS with the two Figtree files embedded as data URIs.

    Embedding keeps the font local (no CDN request) and lets the app work from
    a single process without serving static files.
    """
    css = "\n".join((STYLES / name).read_text(encoding="utf-8") for name in _STYLESHEETS)
    css = css.replace("__FIGTREE_LATIN__", _data_uri(FONTS / "figtree-latin-wght-normal.woff2"))
    css = css.replace(
        "__FIGTREE_LATIN_EXT__",
        _data_uri(FONTS / "figtree-latin-ext-wght-normal.woff2"),
    )
    return css


def apply_theme() -> None:
    """Inject the stylesheet into the page for the current rerun."""
    # st.html sanitises <style> tags in 1.68, so the stylesheet goes through
    # st.markdown, which is the documented way to inject app-wide CSS.
    st.markdown(f"<style>{stylesheet()}</style>", unsafe_allow_html=True)
