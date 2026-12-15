"""Streamlit session-state keys and small persistence helpers."""

from __future__ import annotations

import hashlib

import streamlit as st

DOCUMENTS_KEY = "documents"
IMPORTED_UPLOADS_KEY = "imported_uploads"
SELECTED_DOCUMENT_KEY = "selected_document_id"
PAGE_KEY = "doc_page"
PAGE_SIZE_KEY = "doc_page_size"
FLASH_KEY = "flash_message"


def init_session_state() -> None:
    """Create the session keys used across pages exactly once."""
    st.session_state.setdefault(DOCUMENTS_KEY, [])
    st.session_state.setdefault(IMPORTED_UPLOADS_KEY, set())
    st.session_state.setdefault(SELECTED_DOCUMENT_KEY, None)
    st.session_state.setdefault(PAGE_KEY, 0)
    st.session_state.setdefault(PAGE_SIZE_KEY, 10)
    st.session_state.setdefault(FLASH_KEY, None)


def documents() -> list[dict[str, object]]:
    """Return the shared document collection."""
    return st.session_state[DOCUMENTS_KEY]


def set_documents(value: list[dict[str, object]]) -> None:
    """Replace the shared document collection."""
    st.session_state[DOCUMENTS_KEY] = value


def reset_documents() -> None:
    """Clear documents and all state derived from them."""
    st.session_state[DOCUMENTS_KEY] = []
    st.session_state[IMPORTED_UPLOADS_KEY] = set()
    st.session_state[SELECTED_DOCUMENT_KEY] = None
    st.session_state[PAGE_KEY] = 0
    st.session_state[FLASH_KEY] = None


def upload_fingerprint(filename: str, payload: bytes) -> str:
    """Build a stable fingerprint so reruns cannot ingest a file twice."""
    digest = hashlib.sha256(payload).hexdigest()
    return f"{filename}:{digest}"


def set_flash(kind: str, message: str) -> None:
    """Queue a message to display after the next rerun."""
    st.session_state[FLASH_KEY] = (kind, message)


def pop_flash() -> tuple[str, str] | None:
    """Return and clear the queued message, if any."""
    message = st.session_state.get(FLASH_KEY)
    st.session_state[FLASH_KEY] = None
    return message


def reset_page() -> None:
    """Return pagination to the first page (used by filter callbacks)."""
    st.session_state[PAGE_KEY] = 0
