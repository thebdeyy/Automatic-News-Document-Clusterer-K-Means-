"""Documents page: import, search, inspect, and manage the working corpus."""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from typing import Any

import streamlit as st

from components.document_table import render_details, render_summary, render_table
from components.ui import empty_state, page_header, section_label
from modules.app_state import (
    FLASH_KEY,
    IMPORTED_UPLOADS_KEY,
    PAGE_KEY,
    PAGE_SIZE_KEY,
    SELECTED_DOCUMENT_KEY,
    documents,
    reset_documents,
    reset_page,
    set_documents,
    upload_fingerprint,
)
from modules.document_manager import (
    DocumentParseError,
    add_documents,
    dataset_summary,
    document_categories,
    filter_documents,
    parse_csv,
    parse_headlines,
    parse_txt,
    remove_document,
)

Parser = Callable[..., list[dict[str, Any]]]
_SELECTED_KEY = SELECTED_DOCUMENT_KEY


def _show_flash() -> None:
    message = st.session_state.pop(FLASH_KEY, None)
    if not message:
        return
    kind, text = message
    renderer = {
        "success": st.success,
        "info": st.info,
        "warning": st.warning,
        "error": st.error,
    }.get(kind, st.info)
    renderer(text)


def _reset_filters() -> None:
    """Reset pagination, selection, and table state when filters change."""
    reset_page()
    st.session_state[_SELECTED_KEY] = None
    st.session_state["doc_filter_epoch"] = st.session_state.get("doc_filter_epoch", 0) + 1


def _ingest_uploads(files: Sequence[Any], parser: Parser) -> None:
    """Parse uploaded files, skipping files already ingested this session."""
    current = list(documents())
    imported: set[str] = st.session_state[IMPORTED_UPLOADS_KEY]
    added = 0
    duplicates = 0
    errors: list[str] = []

    for uploaded in files:
        payload = uploaded.getvalue()
        fingerprint = upload_fingerprint(uploaded.name, payload)
        if fingerprint in imported:
            duplicates += 1
            continue

        try:
            parsed = parser(payload, uploaded.name, existing=current)
        except DocumentParseError as exc:
            errors.append(str(exc))
            continue

        current.extend(parsed)
        imported.add(fingerprint)
        added += len(parsed)

    set_documents(current)

    if added:
        st.success(f"Added {added} document{'s' if added != 1 else ''} to the corpus.")
    if duplicates:
        noun = "file" if duplicates == 1 else "files"
        verb = "was" if duplicates == 1 else "were"
        st.info(f"Skipped {duplicates} {noun} that {verb} already imported.")
    for error in errors:
        st.error(error)
    if not added and not duplicates and not errors:
        st.warning("No documents were found in the selected files.")


def _render_txt_import() -> None:
    st.caption(
        "Each blank-line-separated paragraph becomes one document. Files are read as "
        "UTF-8 with BOM support and a legacy-encoding fallback."
    )
    with st.form("txt_import_form", clear_on_submit=True):
        files = st.file_uploader(
            "Upload TXT files",
            type=["txt"],
            accept_multiple_files=True,
            key="txt_uploader",
        )
        submitted = st.form_submit_button("Import TXT files", type="primary")

    if submitted:
        if not files:
            st.warning("Choose at least one .txt file to import.")
        else:
            _ingest_uploads(files, parse_txt)


def _render_csv_import() -> None:
    st.caption(
        "Supported columns: title/content, title/content/category, or headline. "
        "Category is stored as metadata only, never as document text."
    )
    with st.form("csv_import_form", clear_on_submit=True):
        files = st.file_uploader(
            "Upload CSV files",
            type=["csv"],
            accept_multiple_files=True,
            key="csv_uploader",
        )
        submitted = st.form_submit_button("Import CSV files", type="primary")

    if submitted:
        if not files:
            st.warning("Choose at least one .csv file to import.")
        else:
            _ingest_uploads(files, parse_csv)


def _render_manual_import() -> None:
    st.caption("One document per line. Empty lines are ignored and the input is cleared after adding.")
    with st.form("manual_import_form", clear_on_submit=True):
        st.text_area(
            "Headlines or short documents",
            height=170,
            placeholder="Cambodia announces new economic policies.\nAI is changing education.\nManchester City wins a football match.",
            key="manual_text",
        )
        st.form_submit_button("Add Documents", type="primary", on_click=_add_manual_documents)


def _add_manual_documents() -> None:
    """Add manual lines in a callback so the textarea can be cleared safely."""
    text = st.session_state.get("manual_text", "")
    parsed = parse_headlines(text, existing=documents())
    if not parsed:
        st.session_state[FLASH_KEY] = ("warning", "Enter at least one non-empty line.")
        return

    set_documents(add_documents(documents(), parsed))
    st.session_state["manual_text"] = ""
    st.session_state[FLASH_KEY] = (
        "success",
        f"Added {len(parsed)} document{'s' if len(parsed) != 1 else ''} to the corpus.",
    )


def _render_import_section() -> None:
    section_label("Import documents")
    txt_tab, csv_tab, manual_tab = st.tabs(["TXT files", "CSV files", "Manual headlines"])
    with txt_tab:
        _render_txt_import()
    with csv_tab:
        _render_csv_import()
    with manual_tab:
        _render_manual_import()


def _render_library() -> None:
    stored = documents()

    section_label("Dataset")
    render_summary(dataset_summary(stored))

    if not stored:
        empty_state(
            "No documents in the corpus",
            "Import TXT or CSV files above, or paste headlines manually. Imported "
            "documents are kept in this browser session and shared across all pages.",
        )
        return

    search = st.text_input(
        "Search documents",
        placeholder="Search title or content…",
        key="doc_search",
        on_change=_reset_filters,
    )

    sources = sorted({str(document["source"]) for document in stored})
    categories = document_categories(stored)

    filter_columns = st.columns([2, 2, 1])
    with filter_columns[0]:
        source_choice = st.selectbox(
            "Source file",
            ["All sources", *sources],
            key="source_filter",
            on_change=_reset_filters,
        )
    with filter_columns[1]:
        if categories:
            category_choice = st.selectbox(
                "Category",
                ["All categories", *categories],
                key="category_filter",
                on_change=_reset_filters,
            )
        else:
            category_choice = "All categories"
            st.text_input("Category", value="No metadata", disabled=True)
    with filter_columns[2]:
        page_size = st.selectbox(
            "Rows per page",
            [10, 25, 50, 100],
            key=PAGE_SIZE_KEY,
            on_change=_reset_filters,
        )

    filtered = filter_documents(
        stored,
        query=search,
        source=None if source_choice == "All sources" else source_choice,
        category=None if category_choice == "All categories" else category_choice,
    )

    if not filtered:
        st.info("No documents match the current search and filters.")
        return

    total_pages = max(1, math.ceil(len(filtered) / page_size))
    page = min(int(st.session_state.get(PAGE_KEY, 0)), total_pages - 1)
    st.session_state[PAGE_KEY] = page
    start = page * page_size
    page_documents = filtered[start : start + page_size]

    st.caption(f"Showing {start + 1}–{start + len(page_documents)} of {len(filtered)} matching documents.")
    epoch = st.session_state.get("doc_filter_epoch", 0)
    selected_id = render_table(
        page_documents,
        key=f"document_table_{page}_{len(filtered)}_{epoch}",
    )
    if selected_id:
        st.session_state[_SELECTED_KEY] = selected_id

    previous, label, following = st.columns([1, 2, 1])
    if previous.button("Previous", disabled=page == 0, width="stretch"):
        st.session_state[PAGE_KEY] = page - 1
        st.rerun()
    label.markdown(
        f'<div class="dc-count" style="text-align:center;padding-top:0.45rem;">'
        f"Page {page + 1} of {total_pages}</div>",
        unsafe_allow_html=True,
    )
    if following.button("Next", disabled=page >= total_pages - 1, width="stretch"):
        st.session_state[PAGE_KEY] = page + 1
        st.rerun()

    _render_selection(filtered, stored)


def _render_selection(
    filtered: Sequence[dict[str, Any]],
    stored: Sequence[dict[str, Any]],
) -> None:
    selected_id = st.session_state.get(_SELECTED_KEY)
    selected = next((document for document in filtered if document["id"] == selected_id), None)

    section_label("Document details")
    if selected is None:
        st.caption("Select a row in the table to inspect its full text and remove it.")
        return

    st.markdown(f"**{selected['title']}**")
    render_details(selected)
    st.write("")
    if st.button("Remove document", key="remove_selected_document"):
        set_documents(remove_document(stored, str(selected["id"])))
        st.session_state[_SELECTED_KEY] = None
        st.session_state[FLASH_KEY] = (
            "success",
            f"Removed {selected['id']} from the corpus.",
        )
        st.rerun()


def _render_clear_all() -> None:
    with st.expander("Clear dataset"):
        st.caption(
            "This removes every imported document, including ones added from other "
            "files and manual input. The action cannot be undone."
        )
        confirm = st.checkbox(
            "I understand that all documents will be removed.",
            key="confirm_clear_all",
        )
        if st.button("Clear all documents", disabled=not confirm):
            reset_documents()
            st.rerun()


def render() -> None:
    """Render the complete Documents page."""
    page_header(
        "Documents",
        "Import, organize, and review the documents you want to cluster.",
    )
    _show_flash()

    _render_import_section()
    _render_library()
    if documents():
        _render_clear_all()


render()
