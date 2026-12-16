"""Documents page: import, search, inspect, and manage the working corpus."""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from typing import Any

import streamlit as st

from modules.app_state import (
    FLASH_KEY,
    IMPORTED_UPLOADS_KEY,
    PAGE_KEY,
    PAGE_SIZE_KEY,
    SELECTED_DOCUMENT_KEY,
    documents,
    init_session_state,
    reset_documents,
    reset_page,
    set_documents,
    set_flash,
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
from ui import preview
from ui.components import (
    empty_state,
    esc,
    head_row,
    page_enter,
    panel_header,
    preview_notice,
    tag,
)
from ui.documents import render_details, render_table
from ui.navigation import preview_enabled

init_session_state()

Parser = Callable[..., list[dict[str, Any]]]
_SELECTED_KEY = SELECTED_DOCUMENT_KEY
_DETAILS_OPEN_KEY = "doc_details_open"
_CONFIRM_REMOVE_KEY = "doc_confirm_remove"
_CLEAR_OPEN_KEY = "doc_clear_open"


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
    st.session_state[_DETAILS_OPEN_KEY] = False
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


def _render_file_import(
    *,
    key: str,
    label: str,
    file_type: str,
    parser: Parser,
    note: str,
    help_text: str,
) -> None:
    """Render a native uploader and its count-aware import action."""
    st.caption(note)
    files = st.file_uploader(
        label,
        type=[file_type],
        accept_multiple_files=True,
        key=key,
        help=help_text,
    ) or []

    count = len(files)
    noun = "file" if count == 1 else "files"
    with st.container(horizontal=True, horizontal_alignment="right"):
        if st.button(
            f"Import {count} {noun}",
            type="primary",
            disabled=count == 0,
            key=f"{key}-import",
        ):
            _ingest_uploads(files, parser)


def _render_txt_import() -> None:
    _render_file_import(
        key="txt_uploader",
        label="Upload TXT files",
        file_type="txt",
        parser=parse_txt,
        note="Each paragraph separated by a blank line becomes one document.",
        help_text="Text is read as UTF-8 with BOM support and a legacy-encoding fallback.",
    )


def _render_csv_import() -> None:
    _render_file_import(
        key="csv_uploader",
        label="Upload CSV files",
        file_type="csv",
        parser=parse_csv,
        note="Use title/content or headline columns. An optional category column is stored as metadata.",
        help_text="CSV text is read as UTF-8 with BOM support and a legacy-encoding fallback.",
    )


def _render_manual_import() -> None:
    st.caption("One document per line. Empty lines are ignored.")
    st.text_area(
        "Headlines or text, one document per line",
        height=170,
        placeholder="Cambodia announces new economic policies.\nAI is changing education.\nManchester City wins a football match.",
        key="manual_text",
    )
    with st.container(horizontal=True, horizontal_alignment="right"):
        st.button(
            "Add documents",
            type="primary",
            key="add-manual-documents",
            on_click=_add_manual_documents,
        )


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


def _render_import_panel() -> None:
    with st.container(key="panel-import"):
        txt_tab, csv_tab, manual_tab = st.tabs(["TXT files", "CSV files", "Manual entry"])
        with txt_tab:
            _render_txt_import()
        with csv_tab:
            _render_csv_import()
        with manual_tab:
            _render_manual_import()


def _render_filters(stored: Sequence[dict[str, Any]]) -> tuple[str, str, int]:
    sources = sorted({str(document["source"]) for document in stored})
    categories = document_categories(stored)

    search_column, source_column, category_column, size_column = st.columns(
        [2, 2, 2, 1.2], gap="medium"
    )
    with search_column:
        st.text_input(
            "Search title or content",
            placeholder="Search title or content…",
            key="doc_search",
            on_change=_reset_filters,
        )
    with source_column:
        source_choice = st.selectbox(
            "Source file",
            ["All sources", *sources],
            key="source_filter",
            on_change=_reset_filters,
        )
    with category_column:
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
    with size_column:
        page_size = st.selectbox(
            "Rows per page",
            [10, 25, 50, 100],
            key=PAGE_SIZE_KEY,
            on_change=_reset_filters,
        )

    return source_choice, category_choice, page_size


def _render_preview_library() -> None:
    sample = preview.documents()
    preview_notice("These fixed sample rows are read-only and are not part of your workspace.")
    with st.container(key="panel-dataset"):
        panel_header(
            f"{len(sample)} documents",
            note="Fixed sample rows · read-only",
            tag_html=tag("Sample", "warn"),
        )
        source_choice, category_choice, page_size = _render_filters(sample)
        filtered = filter_documents(
            sample,
            query=st.session_state.get("doc_search", ""),
            source=None if source_choice == "All sources" else source_choice,
            category=None if category_choice == "All categories" else category_choice,
        )
        if not filtered:
            st.info("No sample documents match the current search and filters.")
            return
        total_pages = max(1, math.ceil(len(filtered) / page_size))
        page = min(int(st.session_state.get(PAGE_KEY, 0)), total_pages - 1)
        start = page * page_size
        page_documents = filtered[start : start + page_size]
        st.html(
            f'<div class="table-meta"><span>Showing <strong>{start + 1}–{start + len(page_documents)}</strong> '
            f'of <strong>{len(filtered)}</strong> matching documents</span>'
            "<span>Sample data · actions disabled</span></div>"
        )
        render_table(page_documents, key=f"preview-table-{page}-{len(filtered)}", selectable=False)
        previous, label, following = st.columns([1, 2, 1], vertical_alignment="center")
        if previous.button("Previous", disabled=page == 0, key="preview-previous", width="stretch"):
            st.session_state[PAGE_KEY] = page - 1
            st.rerun()
        label.html(f'<div class="page-count">Page {page + 1} of {total_pages}</div>')
        if following.button("Next", disabled=page >= total_pages - 1, key="preview-next", width="stretch"):
            st.session_state[PAGE_KEY] = page + 1
            st.rerun()


def _render_library() -> None:
    if preview_enabled():
        _render_preview_library()
        return

    stored = documents()

    if not stored:
        with st.container(key="panel-empty-documents"):
            empty_state(
                "No documents yet",
                "Import a TXT or CSV file above, or add text manually. Documents stay "
                "in this browser session and are shared across every page.",
                icon_name="files",
                dots=True,
            )
        return

    summary = dataset_summary(stored)
    with st.container(key="panel-dataset"):
        note = (
            f"{summary['files']} source file{'s' if summary['files'] != 1 else ''} · "
            f"{summary['categorized']} with category metadata"
        )
        panel_header(f"{len(stored)} documents", note=note)

        source_choice, category_choice, page_size = _render_filters(stored)
        search = st.session_state.get("doc_search", "")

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

        st.html(
            f'<div class="table-meta"><span>Showing <strong>{start + 1}–{start + len(page_documents)}</strong> '
            f"of <strong>{len(filtered)}</strong> matching documents</span>"
            f"<span>Click a record to open its details</span></div>"
        )

        epoch = st.session_state.get("doc_filter_epoch", 0)
        selected_id = render_table(
            page_documents,
            key=f"document_table_{page}_{len(filtered)}_{epoch}",
        )
        if selected_id:
            st.session_state[_SELECTED_KEY] = selected_id
            st.session_state[_DETAILS_OPEN_KEY] = True

        previous, label, following = st.columns([1, 2, 1], vertical_alignment="center")
        if previous.button(
            "Previous",
            icon=":material/chevron_left:",
            disabled=page == 0,
            key="previous-page",
            width="stretch",
        ):
            st.session_state[PAGE_KEY] = page - 1
            st.rerun()
        label.html(f'<div class="page-count">Page {page + 1} of {total_pages}</div>')
        if following.button(
            "Next",
            icon=":material/chevron_right:",
            disabled=page >= total_pages - 1,
            key="next-page",
            icon_position="right",
            width="stretch",
        ):
            st.session_state[PAGE_KEY] = page + 1
            st.rerun()

        selected_id = st.session_state.get(_SELECTED_KEY)
        if selected_id:
            if st.button(
                "View document details",
                icon=":material/open_in_new:",
                key="open-document-details",
            ):
                st.session_state[_DETAILS_OPEN_KEY] = True
                st.rerun()
        else:
            st.caption("Click a record to open its details")


def _close_details() -> None:
    st.session_state[_DETAILS_OPEN_KEY] = False
    st.session_state[_CONFIRM_REMOVE_KEY] = None
    st.session_state["doc_filter_epoch"] = st.session_state.get("doc_filter_epoch", 0) + 1


def _close_clear() -> None:
    st.session_state[_CLEAR_OPEN_KEY] = False


@st.dialog("Document details", width="large", on_dismiss=_close_details)
def _document_dialog(document: dict[str, Any]) -> None:
    st.html(f'<h2 class="dialog-title">{esc(document["title"])}</h2>')
    render_details(document)

    if st.session_state.get(_CONFIRM_REMOVE_KEY) == document["id"]:
        st.warning("Remove this document from the corpus? This cannot be undone.")
        cancel, remove = st.columns(2)
        if cancel.button("Cancel", key="cancel-remove", width="stretch"):
            st.session_state[_CONFIRM_REMOVE_KEY] = None
            st.rerun()
        if remove.button(
            "Remove document",
            key="danger-confirm-remove",
            width="stretch",
        ):
            set_documents(remove_document(documents(), str(document["id"])))
            st.session_state[_SELECTED_KEY] = None
            st.session_state[_DETAILS_OPEN_KEY] = False
            st.session_state[_CONFIRM_REMOVE_KEY] = None
            set_flash("success", f"Removed {document['id']} from the corpus.")
            st.rerun()
    else:
        if st.button(
            "Remove document",
            icon=":material/delete:",
            key="danger-remove-document",
        ):
            st.session_state[_CONFIRM_REMOVE_KEY] = document["id"]
            st.rerun()


@st.dialog("Clear collection", on_dismiss=_close_clear)
def _clear_dialog() -> None:
    count = len(documents())
    st.write(
        f"This removes all {count} document{'s' if count != 1 else ''}, including files "
        "imported from different sources and manual entries. The action cannot be undone."
    )
    cancel, clear = st.columns(2)
    if cancel.button("Cancel", key="cancel-clear", width="stretch"):
        st.session_state[_CLEAR_OPEN_KEY] = False
        st.rerun()
    if clear.button(
        "Clear all documents",
        key="danger-confirm-clear",
        width="stretch",
    ):
        reset_documents()
        set_flash("success", "Cleared the document collection.")
        st.session_state[_CLEAR_OPEN_KEY] = False
        st.rerun()


def _render_details_dialog() -> None:
    selected_id = st.session_state.get(_SELECTED_KEY)
    if not selected_id or not st.session_state.get(_DETAILS_OPEN_KEY):
        return
    selected = next(
        (document for document in documents() if document["id"] == selected_id),
        None,
    )
    if selected is None:
        _close_details()
        return
    _document_dialog(selected)


def render() -> None:
    """Render the complete Documents page."""
    with page_enter("documents"):
        def actions() -> None:
            if st.button(
            "Clear collection",
                icon=":material/delete:",
                key="danger-clear-collection",
                disabled=len(documents()) == 0,
            ):
                st.session_state[_CLEAR_OPEN_KEY] = True

        head_row(
            "Documents",
            "Import, search and review the collection you want to cluster.",
            actions,
        )
        _show_flash()
        _render_import_panel()
        _render_library()
        _render_details_dialog()

    if st.session_state.get(_CLEAR_OPEN_KEY):
        _clear_dialog()


render()
