"""Document parsing, normalization, and query helpers for DocCluster.

This module is deliberately free of Streamlit imports so that the machine
learning team can reuse it directly and test it in isolation.

Every parsed document is normalized to a plain dictionary with the keys:

    id       Unique application identifier, e.g. ``"DOC-0001"``.
    title    Display title (never empty).
    content  Full text that will later feed TF-IDF.
    source   Original filename or ``"Manual Input"``.
    category Optional ground-truth label. Never part of the document text.
"""

from __future__ import annotations

import io
import re
from collections.abc import Iterable, Sequence
from typing import Any

import pandas as pd

MANUAL_SOURCE = "Manual Input"

TITLE_COLUMNS = ("title", "headline", "subject")
CONTENT_COLUMNS = ("content", "text", "body", "article")
CATEGORY_COLUMNS = ("category", "label", "ground_truth")
ID_COLUMNS = ("id", "doc_id", "document_id")

_DOCUMENT_ID_PATTERN = re.compile(r"^DOC-(\d+)$")
_SENTENCE_BREAK = re.compile(r"(?<=[.!?])\s+")
_PARAGRAPH_BREAK = re.compile(r"\n\s*\n+")


class DocumentParseError(ValueError):
    """Raised when an uploaded file cannot be turned into documents."""


def decode_text(data: bytes | str) -> str:
    """Decode raw file bytes, tolerating UTF-8 BOMs and legacy encodings.

    UTF-8 (with or without BOM) is preferred. If the payload is not valid
    UTF-8 the function falls back to Windows-1252 and finally Latin-1, which
    can decode any byte sequence, so no uploaded text is silently dropped.
    """
    if isinstance(data, str):
        return data

    for encoding in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="replace")


def _clean_text(value: Any) -> str:
    """Return a single-spaced, stripped string for arbitrary cell values."""
    if value is None:
        return ""
    if isinstance(value, float) and pd.isna(value):
        return ""
    text = str(value)
    if text.strip().casefold() in {"nan", "none", "null", "<na>"}:
        return ""
    return " ".join(text.split())


def derive_title(content: str, max_length: int = 90) -> str:
    """Build a display title from the first sentence of ``content``."""
    cleaned = _clean_text(content)
    if not cleaned:
        return "Untitled document"

    title = _SENTENCE_BREAK.split(cleaned, maxsplit=1)[0].strip()
    if len(title) > max_length:
        shortened = title[:max_length].rsplit(" ", 1)[0].rstrip(" ,;:-")
        title = f"{shortened or title[:max_length].strip()}…"
    return title


def generate_document_id(existing: Iterable[dict[str, Any]]) -> str:
    """Return the next free ``DOC-####`` identifier for the given documents."""
    highest = 0
    for document in existing:
        match = _DOCUMENT_ID_PATTERN.match(str(document.get("id", "")))
        if match:
            highest = max(highest, int(match.group(1)))
    return f"DOC-{highest + 1:04d}"


def make_document(
    content: str,
    *,
    title: str = "",
    source: str,
    category: str | None = None,
    existing: Sequence[dict[str, Any]] = (),
) -> dict[str, Any]:
    """Create one normalized document with a unique identifier."""
    clean_content = _clean_text(content)
    if not clean_content:
        raise DocumentParseError("A document cannot be created from empty text.")

    return {
        "id": generate_document_id(existing),
        "title": _clean_text(title) or derive_title(clean_content),
        "content": clean_content,
        "source": source,
        "category": _clean_text(category) or None,
    }


def split_paragraphs(text: str) -> list[str]:
    """Split text into non-empty paragraphs separated by blank lines."""
    normalized = text.replace("\r\n", "\n").replace("\r", "\n").strip()
    if not normalized:
        return []
    return [paragraph for paragraph in (p.strip() for p in _PARAGRAPH_BREAK.split(normalized)) if paragraph]


def parse_txt(
    data: bytes | str,
    filename: str,
    *,
    existing: Sequence[dict[str, Any]] = (),
) -> list[dict[str, Any]]:
    """Parse a TXT payload into one document per blank-line-separated paragraph."""
    paragraphs = split_paragraphs(decode_text(data))
    if not paragraphs:
        raise DocumentParseError(f"{filename} contains no readable text.")

    documents: list[dict[str, Any]] = []
    pool = list(existing)
    for paragraph in paragraphs:
        document = make_document(
            paragraph,
            source=filename,
            existing=pool,
        )
        documents.append(document)
        pool.append(document)
    return documents


def _column_lookup(frame: pd.DataFrame) -> dict[str, str]:
    """Map normalized column names to their original names."""
    return {str(column).strip().casefold(): column for column in frame.columns}


def _first_present(columns: dict[str, str], candidates: Iterable[str]) -> str | None:
    for candidate in candidates:
        if candidate in columns:
            return columns[candidate]
    return None


def parse_csv(
    data: bytes | str,
    filename: str,
    *,
    existing: Sequence[dict[str, Any]] = (),
) -> list[dict[str, Any]]:
    """Parse a CSV payload into normalized documents.

    Supported layouts include ``id,title,content,category``, ``title,content``,
    and ``headline``. Only title/headline/content columns contribute text;
    ``category`` is kept as optional metadata.
    """
    text = decode_text(data)
    try:
        frame = pd.read_csv(
            io.StringIO(text),
            dtype=str,
            keep_default_na=False,
            skip_blank_lines=True,
        )
    except (pd.errors.ParserError, pd.errors.EmptyDataError, UnicodeError) as exc:
        raise DocumentParseError(f"Could not parse {filename}: {exc}") from exc

    if frame.empty:
        raise DocumentParseError(f"{filename} contains no rows.")

    columns = _column_lookup(frame)
    title_column = _first_present(columns, TITLE_COLUMNS)
    content_column = _first_present(columns, CONTENT_COLUMNS)
    category_column = _first_present(columns, CATEGORY_COLUMNS)

    if title_column is None and content_column is None:
        available = ", ".join(str(column) for column in frame.columns) or "none"
        raise DocumentParseError(
            f"{filename} has no usable text columns. Expected a title, headline, "
            f"or content column; found: {available}."
        )

    documents: list[dict[str, Any]] = []
    pool = list(existing)
    for _, row in frame.iterrows():
        title = _clean_text(row[title_column]) if title_column else ""
        content = _clean_text(row[content_column]) if content_column else ""
        category = _clean_text(row[category_column]) if category_column else ""

        if not content and not title:
            continue
        # A title-only row (e.g. the ``headline`` format) becomes the content.
        if not content:
            content = title

        document = make_document(
            content,
            title=title,
            source=filename,
            category=category,
            existing=pool,
        )
        documents.append(document)
        pool.append(document)

    if not documents:
        raise DocumentParseError(f"{filename} does not contain any usable document text.")
    return documents


def parse_headlines(
    text: str,
    *,
    source: str = MANUAL_SOURCE,
    existing: Sequence[dict[str, Any]] = (),
) -> list[dict[str, Any]]:
    """Turn each non-empty line of manual input into one document."""
    documents: list[dict[str, Any]] = []
    pool = list(existing)
    for line in text.splitlines():
        headline = _clean_text(line)
        if not headline:
            continue
        document = make_document(
            headline,
            title=headline,
            source=source,
            existing=pool,
        )
        documents.append(document)
        pool.append(document)
    return documents


def add_documents(
    documents: Sequence[dict[str, Any]],
    new_documents: Sequence[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Append ``new_documents`` without mutating the existing collection."""
    return [*documents, *new_documents]


def remove_document(
    documents: Sequence[dict[str, Any]],
    document_id: str,
) -> list[dict[str, Any]]:
    """Return the collection without the document matching ``document_id``."""
    return [document for document in documents if document["id"] != document_id]


def filter_documents(
    documents: Sequence[dict[str, Any]],
    *,
    query: str = "",
    source: str | None = None,
    category: str | None = None,
) -> list[dict[str, Any]]:
    """Filter documents by free-text query, source file, and category."""
    needle = query.strip().casefold()
    results = []
    for document in documents:
        if source and document.get("source") != source:
            continue
        if category and document.get("category") != category:
            continue
        if needle:
            haystack = f"{document.get('title', '')}\n{document.get('content', '')}".casefold()
            if needle not in haystack:
                continue
        results.append(document)
    return results


def document_sources(documents: Iterable[dict[str, Any]]) -> list[str]:
    """Return sorted unique source labels, excluding manual input."""
    return sorted(
        {
            str(document.get("source", "")).strip()
            for document in documents
            if document.get("source") and document.get("source") != MANUAL_SOURCE
        }
    )


def document_categories(documents: Iterable[dict[str, Any]]) -> list[str]:
    """Return sorted unique category metadata values."""
    return sorted(
        {
            str(document["category"]).strip()
            for document in documents
            if document.get("category")
        }
    )


def dataset_summary(documents: Sequence[dict[str, Any]]) -> dict[str, int]:
    """Return counts used by the Documents page summary cards."""
    return {
        "documents": len(documents),
        "files": len(document_sources(documents)),
        "categorized": sum(1 for document in documents if document.get("category")),
    }


def content_preview(content: str, limit: int = 140) -> str:
    """Return a shortened, single-line preview of document content."""
    cleaned = _clean_text(content)
    if len(cleaned) <= limit:
        return cleaned
    shortened = cleaned[:limit].rsplit(" ", 1)[0].rstrip(" ,;:-")
    return f"{shortened or cleaned[:limit].strip()}…"
