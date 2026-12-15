"""Visual identity for DocCluster: dark surfaces with cyan accents."""

from __future__ import annotations

import streamlit as st

PALETTE = {
    "background": "#0B1120",
    "sidebar": "#101827",
    "surface": "#151F30",
    "elevated": "#1C293B",
    "cyan": "#22D3EE",
    "cyan_dark": "#0891B2",
    "text": "#F1F5F9",
    "muted": "#94A3B8",
    "border": "#263449",
    "success": "#22C55E",
    "warning": "#F59E0B",
    "error": "#EF4444",
}

_CSS = """
<style>
:root {
  --dc-bg: #0B1120;
  --dc-sidebar: #101827;
  --dc-surface: #151F30;
  --dc-elevated: #1C293B;
  --dc-cyan: #22D3EE;
  --dc-cyan-dark: #0891B2;
  --dc-text: #F1F5F9;
  --dc-muted: #94A3B8;
  --dc-border: #263449;
  --dc-success: #22C55E;
  --dc-warning: #F59E0B;
  --dc-error: #EF4444;
}

html, body, .stApp,
[data-testid="stAppViewContainer"] {
  background: var(--dc-bg);
  color: var(--dc-text);
}

[data-testid="stHeader"] {
  background: transparent;
}

.stAppDeployButton {
  display: none;
}

[data-testid="stMainBlockContainer"] {
  padding-top: 2.4rem;
  padding-bottom: 4rem;
  max-width: 1400px;
}

/* Sidebar ------------------------------------------------------------- */
section[data-testid="stSidebar"] {
  background: var(--dc-sidebar);
  border-right: 1px solid var(--dc-border);
}

section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {
  padding-top: 1.4rem;
}

section[data-testid="stSidebar"] .stMarkdown p {
  color: var(--dc-muted);
}

/* Branding */
.dc-brand {
  display: flex;
  align-items: center;
  gap: 0.7rem;
  padding: 0.2rem 0.15rem 0.9rem;
}

.dc-brand svg {
  flex: 0 0 auto;
}

.dc-brand-name {
  display: block;
  font-size: 1.18rem;
  font-weight: 650;
  letter-spacing: -0.02em;
  color: var(--dc-text);
  line-height: 1.25;
}

.dc-brand-sub {
  display: block;
  margin-top: 0.1rem;
  font-size: 0.7rem;
  color: var(--dc-muted);
  letter-spacing: 0.01em;
}

/* Sidebar page links */
section[data-testid="stSidebar"] [data-testid="stPageLink"] {
  margin: 0;
}

section[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"] {
  border-radius: 6px;
  padding: 0.44rem 0.65rem;
  margin: 0.1rem 0;
  color: var(--dc-muted);
  font-size: 0.89rem;
  border-left: 2px solid transparent;
  transition: background 120ms ease, color 120ms ease;
}

section[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"]:hover {
  background: rgba(34, 211, 238, 0.07);
  color: var(--dc-text);
}

/* The current page wrapper is keyed as nav-active-<page> in navigation.py. */
section[data-testid="stSidebar"] [class*="st-key-nav-active-"] [data-testid="stPageLink-NavLink"] {
  background: rgba(34, 211, 238, 0.11);
  border-left-color: var(--dc-cyan);
  color: var(--dc-cyan);
}

section[data-testid="stSidebar"] [class*="st-key-nav-active-"] [data-testid="stPageLink-NavLink"] span {
  color: var(--dc-cyan);
}

section[data-testid="stSidebar"] [class*="st-key-nav-active-"] [data-testid="stPageLink-NavLink"] svg {
  color: var(--dc-cyan);
  fill: var(--dc-cyan);
}

section[data-testid="stSidebar"] [class*="st-key-nav-active-"] [data-testid="stIconMaterial"] {
  color: var(--dc-cyan) !important;
}

/* Sidebar footer */
.dc-footer {
  margin-top: 1.6rem;
  padding: 0.85rem 0.15rem 0.2rem;
  border-top: 1px solid var(--dc-border);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
  font-size: 0.72rem;
  color: var(--dc-muted);
}

.dc-footer .dc-status {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
}

.dc-footer .dc-status::before {
  content: "";
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--dc-warning);
}

/* Page header --------------------------------------------------------- */
.dc-page-head {
  margin-bottom: 1.4rem;
}

.dc-page-title {
  margin: 0;
  font-size: 1.9rem;
  line-height: 1.2;
  font-weight: 650;
  letter-spacing: -0.03em;
  color: var(--dc-text);
}

.dc-page-subtitle {
  margin-top: 0.35rem;
  font-size: 0.95rem;
  color: var(--dc-muted);
}

/* Section headings */
.dc-section {
  margin: 1.6rem 0 0.7rem;
  font-size: 0.8rem;
  font-weight: 600;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--dc-muted);
}

/* Empty / notice panels */
.dc-empty {
  border: 1px dashed var(--dc-border);
  background: rgba(21, 31, 48, 0.55);
  border-radius: 8px;
  padding: 2.4rem 1.6rem;
  text-align: center;
}

.dc-empty-title {
  color: var(--dc-text);
  font-size: 1rem;
  font-weight: 600;
  margin-bottom: 0.35rem;
}

.dc-empty-body {
  color: var(--dc-muted);
  font-size: 0.88rem;
  max-width: 540px;
  margin: 0 auto;
  line-height: 1.6;
}

.dc-notice {
  display: flex;
  gap: 0.7rem;
  align-items: flex-start;
  background: rgba(34, 211, 238, 0.06);
  border: 1px solid rgba(34, 211, 238, 0.22);
  border-radius: 8px;
  padding: 0.85rem 1rem;
  margin: 0.4rem 0 1.2rem;
  font-size: 0.88rem;
  color: #C7F5FC;
}

.dc-notice .dc-notice-label {
  color: var(--dc-cyan);
  font-weight: 600;
  white-space: nowrap;
}

/* Metric cards -------------------------------------------------------- */
[data-testid="stMetric"] {
  background: var(--dc-surface);
  border: 1px solid var(--dc-border);
  border-radius: 8px;
  padding: 0.85rem 1rem;
}

[data-testid="stMetricLabel"] {
  color: var(--dc-muted);
}

[data-testid="stMetricLabel"] p {
  font-size: 0.75rem;
  font-weight: 600;
  letter-spacing: 0.06em;
  text-transform: uppercase;
}

[data-testid="stMetricValue"] {
  color: var(--dc-text);
  font-size: 1.6rem;
  font-weight: 650;
}

/* Tabs ---------------------------------------------------------------- */
.stTabs [data-baseweb="tab-list"] {
  gap: 0.35rem;
  border-bottom: 1px solid var(--dc-border);
}

.stTabs [data-baseweb="tab"] {
  height: 2.5rem;
  padding: 0 0.85rem;
  color: var(--dc-muted);
  background: transparent;
  font-size: 0.89rem;
}

.stTabs [aria-selected="true"] {
  color: var(--dc-cyan);
}

.stTabs [data-baseweb="tab-highlight"] {
  background: var(--dc-cyan);
}

.stTabs [data-baseweb="tab-border"] {
  background: var(--dc-border);
}

/* Buttons ------------------------------------------------------------- */
.stButton > button,
.stDownloadButton > button,
[data-testid="stFormSubmitButton"] > button {
  border-radius: 6px;
  border: 1px solid var(--dc-border);
  background: var(--dc-elevated);
  color: var(--dc-text);
  font-weight: 550;
  font-size: 0.86rem;
  min-height: 2.2rem;
  transition: border-color 120ms ease, background 120ms ease;
}

.stButton > button:hover,
[data-testid="stFormSubmitButton"] > button:hover {
  border-color: var(--dc-cyan-dark);
  color: var(--dc-cyan);
  background: #1F2E42;
}

.stButton > button[kind="primary"],
[data-testid="stFormSubmitButton"] > button[kind="primary"],
[data-testid="stBaseButton-primary"] {
  background: var(--dc-cyan);
  border-color: var(--dc-cyan);
  color: #06222A;
}

.stButton > button[kind="primary"]:hover,
[data-testid="stFormSubmitButton"] > button[kind="primary"]:hover {
  background: #67E8F9;
  border-color: #67E8F9;
  color: #041B21;
}

.stButton > button:focus-visible,
[data-testid="stFormSubmitButton"] > button:focus-visible {
  outline: 2px solid var(--dc-cyan);
  outline-offset: 2px;
}

/* Inputs -------------------------------------------------------------- */
[data-baseweb="input"],
[data-baseweb="textarea"],
[data-baseweb="select"] > div {
  background: var(--dc-surface);
  border-color: var(--dc-border);
  border-radius: 6px;
}

[data-baseweb="input"]:focus-within,
[data-baseweb="textarea"]:focus-within,
[data-baseweb="select"] > div:focus-within {
  border-color: var(--dc-cyan) !important;
  box-shadow: 0 0 0 1px var(--dc-cyan) !important;
}

[data-testid="stWidgetLabel"] p {
  color: var(--dc-muted);
  font-size: 0.82rem;
  font-weight: 500;
}

[data-testid="stFileUploaderDropzone"] {
  background: rgba(21, 31, 48, 0.65);
  border: 1px dashed var(--dc-border);
  border-radius: 8px;
}

[data-testid="stFileUploaderDropzone"]:hover {
  border-color: var(--dc-cyan-dark);
}

/* Dataframe ----------------------------------------------------------- */
[data-testid="stDataFrame"] {
  border: 1px solid var(--dc-border);
  border-radius: 8px;
  overflow: hidden;
}

/* Expander / forms ---------------------------------------------------- */
[data-testid="stExpander"] {
  background: var(--dc-surface);
  border: 1px solid var(--dc-border);
  border-radius: 8px;
}

[data-testid="stForm"] {
  border: 1px solid var(--dc-border);
  border-radius: 8px;
  padding: 1rem 1rem 0.6rem;
  background: rgba(21, 31, 48, 0.35);
}

/* Alerts -------------------------------------------------------------- */
[data-testid="stAlert"] {
  border-radius: 8px;
  font-size: 0.88rem;
}

/* Document details */
.dc-detail-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 0.45rem;
  margin: 0.2rem 0 0.8rem;
}

.dc-pill {
  display: inline-flex;
  align-items: center;
  border: 1px solid var(--dc-border);
  background: var(--dc-elevated);
  color: var(--dc-muted);
  border-radius: 999px;
  padding: 0.16rem 0.6rem;
  font-size: 0.72rem;
  letter-spacing: 0.01em;
}

.dc-pill strong {
  color: var(--dc-text);
  font-weight: 550;
  margin-left: 0.3rem;
}

.dc-detail-content {
  background: var(--dc-bg);
  border: 1px solid var(--dc-border);
  border-radius: 6px;
  padding: 0.9rem 1rem;
  color: var(--dc-text);
  font-size: 0.9rem;
  line-height: 1.7;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}

.dc-count {
  color: var(--dc-muted);
  font-size: 0.8rem;
}

a {
  color: var(--dc-cyan);
}

hr {
  border-color: var(--dc-border);
}
</style>
"""


def apply_theme() -> None:
    """Inject the DocCluster stylesheet once per rerun."""
    st.markdown(_CSS, unsafe_allow_html=True)
