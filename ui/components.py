"""Reusable display components for the DocCluster interface.

Everything here is presentation only: native Streamlit widgets remain native
widgets, and custom HTML is reserved for static display elements. Document
text must always be passed through :func:`esc` before it reaches HTML.
"""

from __future__ import annotations

import html
from collections.abc import Callable, Iterable, Sequence
from typing import Any

import streamlit as st

_ICON_PATHS = {
    "files": (
        '<path d="M15 2h-4a2 2 0 0 0-2 2v11a2 2 0 0 0 2 2h8a2 2 0 0 0 2-2V8"/>'
        '<path d="M16.706 2.706A2.4 2.4 0 0 0 15 2v5a1 1 0 0 0 1 1h5a2.4 2.4 0 0 0-.706-1.706z"/>'
        '<path d="M5 7a2 2 0 0 0-2 2v11a2 2 0 0 0 2 2h8a2 2 0 0 0 1.732-1"/>'
    ),
    "file-text": (
        '<path d="M6 22a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h8a2.4 2.4 0 0 1 1.704.706l3.588 3.588A2.4 2.4 0 0 1 20 8v12a2 2 0 0 1-2 2z"/>'
        '<path d="M14 2v5a1 1 0 0 0 1 1h5"/>'
        '<path d="M10 9H8"/><path d="M16 13H8"/><path d="M16 17H8"/>'
    ),
    "flask": (
        '<path d="M14 2v6a2 2 0 0 0 .245.96l5.51 10.08A2 2 0 0 1 18 22H6a2 2 0 0 1-1.755-2.96l5.51-10.08A2 2 0 0 0 10 8V2"/>'
        '<path d="M6.453 15h11.094"/><path d="M8.5 2h7"/>'
    ),
    "upload": (
        '<path d="M12 3v12"/><path d="m17 8-5-5-5 5"/>'
        '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>'
    ),
    "download": (
        '<path d="M12 15V3"/>'
        '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>'
        '<path d="m7 10 5 5 5-5"/>'
    ),
    "search": '<path d="m21 21-4.34-4.34"/><circle cx="11" cy="11" r="8"/>',
    "house": (
        '<path d="M15 21v-8a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v8"/>'
        '<path d="M3 10a2 2 0 0 1 .709-1.528l7-6a2 2 0 0 1 2.582 0l7 6A2 2 0 0 1 21 10v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>'
    ),
    "lock": (
        '<rect width="18" height="11" x="3" y="11" rx="2" ry="2"/>'
        '<path d="M7 11V7a5 5 0 0 1 10 0v4"/>'
    ),
    "trash": (
        '<path d="M10 11v6"/><path d="M14 11v6"/>'
        '<path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6"/><path d="M3 6h18"/>'
        '<path d="M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/>'
    ),
    "chart": (
        '<circle cx="7.5" cy="7.5" r=".5" fill="currentColor"/>'
        '<circle cx="18.5" cy="5.5" r=".5" fill="currentColor"/>'
        '<circle cx="11.5" cy="11.5" r=".5" fill="currentColor"/>'
        '<circle cx="7.5" cy="16.5" r=".5" fill="currentColor"/>'
        '<circle cx="17.5" cy="14.5" r=".5" fill="currentColor"/>'
        '<path d="M3 3v16a2 2 0 0 0 2 2h16"/>'
    ),
}


def esc(value: Any) -> str:
    """Escape arbitrary text for safe insertion into HTML."""
    return html.escape(str(value), quote=True)


def icon(name: str, size: int = 18) -> str:
    """Return an inline Lucide icon at the design-system stroke weight."""
    paths = _ICON_PATHS.get(name, _ICON_PATHS["files"])
    return (
        f'<svg class="i" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="1.75" stroke-linecap="round" '
        f'stroke-linejoin="round" aria-hidden="true">{paths}</svg>'
    )


def page_enter(page_key: str) -> Any:
    """Return the page container, animating its first render only.

    The key changes after the first render, so later reruns (search, filters,
    pagination) do not replay the entrance animation.
    """
    flag = f"_dc_page_entered_{page_key}"
    first = not st.session_state.get(flag)
    st.session_state[flag] = True
    key = f"page-{page_key}-enter" if first else f"page-{page_key}"
    return st.container(key=key)


def page_head(title: str, subtitle: str = "") -> None:
    """Render the page title block (actions are added by :func:`head_row`)."""
    subtitle_html = f"<p>{esc(subtitle)}</p>" if subtitle else ""
    st.html(f'<div class="page-head"><h1>{esc(title)}</h1>{subtitle_html}</div>')


def head_row(title: str, subtitle: str, actions: Callable[[], None] | None = None) -> None:
    """Render a page header with native action buttons on the right."""
    if actions is None:
        page_head(title, subtitle)
        return

    text_column, action_column = st.columns(
        [3, 2], vertical_alignment="center", gap="medium"
    )
    with text_column:
        page_head(title, subtitle)
    with action_column:
        with st.container(
            key="page-actions",
            horizontal=True,
            horizontal_alignment="right",
            gap="small",
        ):
            actions()


def panel_header(title: str, tag_html: str = "", note: str = "") -> None:
    """Render a panel heading with an optional tag and trailing note."""
    tag = f"<span>{tag_html}</span>" if tag_html else ""
    note_html = f'<span class="muted small">{esc(note)}</span>' if note else ""
    st.html(
        f'<header class="panel-head"><h2>{esc(title)}</h2>{tag}{note_html}</header>'
    )


def tag(text: str, kind: str = "", color: str | None = None) -> str:
    """Return a small tag as HTML (escaped)."""
    classes = f"tag {kind}".strip()
    style = f' style="--c:{color}"' if color else ""
    dot = '<span class="dot"></span>' if color else ""
    return f'<span class="{classes}"{style}>{dot}{esc(text)}</span>'


def notice(title: str, message: str) -> None:
    """Render an inline informational notice."""
    st.html(
        f'<div class="notice" role="note">{icon("flask")}'
        f"<div><b>{esc(title)}.</b> {esc(message)}</div></div>"
    )


def preview_notice(detail: str) -> None:
    """Mark every illustrative-data screen with the same explicit warning."""
    st.html(
        f'<div class="notice" role="note">{icon("flask")}'
        f"<div><b>Design preview with sample data.</b> {esc(detail)}</div></div>"
    )


def stats(items: Iterable[dict[str, Any]], *, animate: bool = True) -> None:
    """Render a divided statistic strip.

    ``items`` holds dicts with ``label``, ``value`` and an optional ``note``.
    """
    cells = []
    for item in items:
        note = item.get("note")
        note_html = f'<span class="stat-note">{esc(note)}</span>' if note else ""
        cells.append(
            f'<div class="stat"><span>{esc(item["label"])}</span>'
            f'<strong>{esc(item["value"])}</strong>{note_html}</div>'
        )
    classes = "stats stats-enter" if animate else "stats"
    st.html(f'<div class="{classes}">{"".join(cells)}</div>')


def empty_state(
    title: str,
    body: str,
    *,
    icon_name: str = "files",
    dots: bool = False,
) -> None:
    """Render a neutral empty state. Native actions follow inside the panel."""
    classes = "empty cluster-dots" if dots else "empty"
    st.html(
        f'<div class="{classes}"><div class="ring">{icon(icon_name, 22)}</div>'
        f"<h2>{esc(title)}</h2><p>{esc(body)}</p></div>"
    )


def steps(items: Sequence[tuple[str, str]], done: int = 0) -> None:
    """Render the numbered workflow list.

    ``items`` holds ``(heading, description)`` pairs; ``done`` marks the first
    N entries as completed.
    """
    rows = []
    for index, (heading, description) in enumerate(items, start=1):
        state = " class=\"done\"" if index <= done else ""
        rows.append(
            f"<li{state}><b>{index}</b><div><h3>{esc(heading)}</h3>"
            f"<span>{esc(description)}</span></div></li>"
        )
    st.html(f'<ol class="steps">{"".join(rows)}</ol>')


def keyword_rows(keywords: Iterable[tuple[str, float]], cluster: int) -> None:
    """Render weighted sample keyword bars."""
    rows = []
    for word, weight in keywords:
        width = max(4, round(float(weight) / 0.5 * 100))
        rows.append(
            f'<div class="kw"><span>{esc(word)}</span>'
            f'<span class="bar" style="--c:var(--c{cluster + 1})"><i style="--w:{width}%"></i></span>'
            f'<span class="kw-value">{float(weight):.2f}</span></div>'
        )
    st.html(f'<div class="stack-tight">{"".join(rows)}</div>')


def cluster_distribution(sizes: Sequence[int], names: Sequence[str]) -> None:
    """Render the sample document counts for each cluster."""
    total = max(1, sum(sizes))
    rows = []
    for index, (name, size) in enumerate(zip(names, sizes)):
        percent = round(size / total * 100)
        rows.append(
            f'<div class="kw"><span>{esc(name)}</span>'
            f'<span class="bar" style="--c:var(--c{index + 1})"><i style="--w:{percent}%"></i></span>'
            f'<span class="kw-value">{size}</span></div>'
        )
    st.html(f'<div class="stack-tight">{"".join(rows)}</div>')


def history_table(rows: Iterable[dict[str, Any]]) -> None:
    """Render the explicitly illustrative sample run table."""
    body = "".join(
        f"<tr><td>{esc(row['run'])}</td><td>{esc(row['k'])}</td>"
        f"<td>{esc(row['initialization'])}</td><td>{esc(row['iterations'])}</td>"
        f"<td>{float(row['sse']):.2f}</td></tr>"
        for row in rows
    )
    st.html(
        '<div class="table-wrap"><table class="dc-table"><thead><tr>'
        "<th>Run</th><th>K</th><th>Initialization</th><th>Iterations</th><th>Final SSE</th>"
        f"</tr></thead><tbody>{body}</tbody></table></div>"
    )


def matrix_table(categories: Sequence[str], matrix: Sequence[Sequence[int]]) -> None:
    """Render the sample cluster/category contingency matrix."""
    head = "".join(f"<th>{esc(category)}</th>" for category in categories)
    rows = []
    for index, row in enumerate(matrix):
        cells = []
        for value in row:
            cls = "is-main" if value and value == max(row) else ("is-empty" if not value else "")
            cells.append(f'<td class="{cls}">{value}</td>')
        rows.append(f"<tr><th>Cluster {index + 1}</th>{''.join(cells)}</tr>")
    st.html(
        '<div class="table-wrap"><table class="dc-table matrix"><thead><tr>'
        f"<th>Cluster</th>{head}</tr></thead><tbody>{''.join(rows)}</tbody></table></div>"
    )


def sidebar_footer(count: int) -> None:
    """Render the corpus counter and version line at the bottom of the sidebar."""
    noun = "document" if count == 1 else "documents"
    st.html(
        f'<div class="corpus"><strong>{count}</strong>'
        f'<span>{noun} in workspace</span>'
        f'<span class="corpus-version">DocCluster v0.1.0 · development</span></div>'
    )
