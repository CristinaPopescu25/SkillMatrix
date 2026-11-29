"""Visual design system and reusable UI components for SkillMatrix."""

from __future__ import annotations

import html
from datetime import date, datetime
from typing import Any, Iterable, Sequence

import altair as alt
import pandas as pd
import streamlit as st

# ---------------------------------------------------------------------------
# Brand
# ---------------------------------------------------------------------------

TEAL = "#0D9488"
TEAL_BRIGHT = "#14B8A6"
TEAL_SOFT = "#5EEAD4"
INDIGO = "#4F46E5"
ROSE = "#FB7185"
INK = "#0B1220"
MUTED = "#64748B"
LINE = "#E6ECF4"

CHART_FONT = "Inter, 'Segoe UI', sans-serif"

_RO_MONTHS = [
    "ianuarie", "februarie", "martie", "aprilie", "mai", "iunie",
    "iulie", "august", "septembrie", "octombrie", "noiembrie", "decembrie",
]
_RO_DAYS = ["luni", "marți", "miercuri", "joi", "vineri", "sâmbătă", "duminică"]


def logo_svg(size: int = 42) -> str:
    """Return the SkillMatrix matrix-mark as inline SVG."""
    return f"""
<svg width="{size}" height="{size}" viewBox="0 0 42 42" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <defs>
    <linearGradient id="smLogoGrad" x1="0" y1="0" x2="42" y2="42" gradientUnits="userSpaceOnUse">
      <stop stop-color="#2DD4BF"/><stop offset="1" stop-color="#6366F1"/>
    </linearGradient>
  </defs>
  <rect width="42" height="42" rx="12" fill="url(#smLogoGrad)"/>
  <rect x="9" y="9" width="7" height="7" rx="2" fill="white" fill-opacity="0.96"/>
  <rect x="18.5" y="9" width="7" height="7" rx="2" fill="white" fill-opacity="0.66"/>
  <rect x="28" y="9" width="5" height="7" rx="2" fill="white" fill-opacity="0.34"/>
  <rect x="9" y="18.5" width="7" height="7" rx="2" fill="white" fill-opacity="0.66"/>
  <rect x="18.5" y="18.5" width="7" height="7" rx="2" fill="white" fill-opacity="0.96"/>
  <rect x="28" y="18.5" width="5" height="7" rx="2" fill="white" fill-opacity="0.54"/>
  <rect x="9" y="28" width="7" height="5" rx="2" fill="white" fill-opacity="0.34"/>
  <rect x="18.5" y="28" width="7" height="5" rx="2" fill="white" fill-opacity="0.54"/>
  <rect x="28" y="28" width="5" height="5" rx="2" fill="white" fill-opacity="0.96"/>
</svg>"""


def initials(name: str) -> str:
    parts = [p for p in str(name or "").replace(".", " ").split() if p]
    if not parts:
        return "SM"
    if len(parts) == 1:
        return parts[0][:2].upper()
    return (parts[0][0] + parts[-1][0]).upper()


def romanian_date(value: datetime | date) -> str:
    day = _RO_DAYS[value.weekday()]
    return f"{day}, {value.day} {_RO_MONTHS[value.month - 1]} {value.year}"


def greeting(value: datetime | None = None) -> str:
    hour = (value or datetime.now()).hour
    if hour < 12:
        return "Bună dimineața"
    if hour < 18:
        return "Bună ziua"
    return "Bună seara"


# ---------------------------------------------------------------------------
# Global stylesheet
# ---------------------------------------------------------------------------

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap');

:root {
  --sm-bg: #F4F7FB;
  --sm-surface: #FFFFFF;
  --sm-ink: #0B1220;
  --sm-text: #334155;
  --sm-muted: #64748B;
  --sm-line: #E6ECF4;
  --sm-teal: #0D9488;
  --sm-teal-bright: #14B8A6;
  --sm-indigo: #4F46E5;
  --sm-rose: #FB7185;
  --sm-shadow: 0 14px 34px -26px rgba(15, 23, 42, 0.45);
}

html, body, [data-testid="stAppViewContainer"], [data-testid="stSidebar"] {
  font-family: 'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif;
}

.stApp {
  background:
    radial-gradient(900px 480px at 8% -8%, rgba(20, 184, 166, 0.10), transparent 60%),
    radial-gradient(820px 420px at 100% 0%, rgba(99, 102, 241, 0.08), transparent 55%),
    var(--sm-bg);
}

[data-testid="stHeader"] { background: transparent; }
[data-testid="stToolbar"] { display: none; }
[data-testid="stDecoration"] { display: none; }
#MainMenu, footer { visibility: hidden; }

[data-testid="stMainBlockContainer"], .block-container {
  padding: 2.1rem 2.6rem 4rem;
  max-width: 1280px;
}

h1, h2, h3, h4, h5 {
  font-family: 'Plus Jakarta Sans', 'Segoe UI', sans-serif;
  color: var(--sm-ink);
  letter-spacing: -0.025em;
}
h1 { font-size: 2rem; font-weight: 800; }
h2 { font-size: 1.45rem; font-weight: 800; }
h3 { font-size: 1.08rem; font-weight: 700; }
p, li { color: var(--sm-text); }
a { color: var(--sm-teal); text-decoration: none; }
a:hover { text-decoration: underline; }

[data-testid="stCaptionContainer"] p {
  color: #7C8BA1;
  font-size: 0.79rem;
}

/* ---------------------------------------------------------------- sidebar */

[data-testid="stSidebar"] {
  background:
    radial-gradient(520px 280px at 0% 0%, rgba(20, 184, 166, 0.16), transparent 62%),
    radial-gradient(420px 300px at 100% 100%, rgba(99, 102, 241, 0.14), transparent 60%),
    linear-gradient(180deg, #0A1120 0%, #0C1626 48%, #0A2023 100%);
  border-right: 1px solid rgba(148, 163, 184, 0.14);
  color: #D7E3F0;
}
[data-testid="stSidebar"] [data-testid="stSidebarContent"] { padding: 0.5rem 0.45rem 0.8rem; }
[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] { padding-top: 1.1rem; }
[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] button { color: #94A3B8; }
[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] button:hover { color: #F8FAFC; }

.sm-side-brand { display: flex; align-items: center; gap: 12px; padding: 4px 8px 18px; }
.sm-side-brand svg { filter: drop-shadow(0 6px 14px rgba(45, 212, 191, 0.28)); }
.sm-side-brand-name {
  font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 800; font-size: 1.13rem;
  color: #F8FAFC; letter-spacing: -0.02em; line-height: 1.1;
}
.sm-side-brand-sub {
  font-size: 0.62rem; color: #7C93A8; letter-spacing: 0.17em;
  text-transform: uppercase; font-weight: 600; margin-top: 2px;
}

.sm-side-user {
  display: flex; align-items: center; gap: 10px; padding: 11px 12px;
  border-radius: 14px; background: rgba(255, 255, 255, 0.055);
  border: 1px solid rgba(148, 163, 184, 0.14); margin: 0 2px 18px;
}
.sm-avatar {
  width: 38px; height: 38px; border-radius: 11px; display: grid; place-items: center;
  background: linear-gradient(135deg, #2DD4BF, #6366F1); color: #04121A;
  font-weight: 800; font-size: 0.8rem; letter-spacing: 0.02em; flex: none;
}
.sm-side-user-name { font-weight: 700; color: #F1F5F9; font-size: 0.86rem; line-height: 1.15; }
.sm-side-user-role { font-size: 0.7rem; color: #8FA6BC; margin-top: 1px; }
.sm-online {
  width: 8px; height: 8px; border-radius: 50%; background: #34D399;
  box-shadow: 0 0 0 3px rgba(52, 211, 153, 0.16); margin-left: auto; flex: none;
}
.sm-nav-label {
  font-size: 0.62rem; letter-spacing: 0.18em; text-transform: uppercase;
  color: #6F8599; font-weight: 700; margin: 0 12px 8px;
}

[data-testid="stSidebar"] [data-testid="stRadio"] > label { display: none; }
[data-testid="stSidebar"] [role="radiogroup"] { gap: 3px; }
[data-testid="stSidebar"] [role="radiogroup"] > div { width: 100%; }
[data-testid="stSidebar"] [role="radiogroup"] label[data-testid="stRadioOption"] {
  width: 100%; padding: 9px 12px; border-radius: 11px; cursor: pointer;
  border: 1px solid transparent; transition: background 0.15s ease, border-color 0.15s ease;
}
[data-testid="stSidebar"] [role="radiogroup"] label[data-testid="stRadioOption"]:hover {
  background: rgba(255, 255, 255, 0.06);
}
[data-testid="stSidebar"] [role="radiogroup"] label[data-testid="stRadioOption"] > div > div:first-child {
  display: none;
}
[data-testid="stSidebar"] [role="radiogroup"] label[data-testid="stRadioOption"] p {
  font-size: 0.86rem; font-weight: 500; color: #C7D5E3; line-height: 1.2; margin: 0;
}
[data-testid="stSidebar"] [role="radiogroup"] label[data-testid="stRadioOption"]:has(input:checked) {
  background: linear-gradient(90deg, rgba(20, 184, 166, 0.22), rgba(99, 102, 241, 0.10));
  border-color: rgba(45, 212, 191, 0.32);
  box-shadow: inset 3px 0 0 #2DD4BF;
}
[data-testid="stSidebar"] [role="radiogroup"] label[data-testid="stRadioOption"]:has(input:checked) p {
  color: #F8FAFC; font-weight: 700;
}

[data-testid="stSidebar"] .stButton button {
  width: 100%; justify-content: flex-start; background: rgba(255, 255, 255, 0.04);
  color: #C7D5E3; border: 1px solid rgba(148, 163, 184, 0.16);
  border-radius: 11px; font-weight: 600; box-shadow: none;
}
[data-testid="stSidebar"] .stButton button:hover {
  background: rgba(244, 63, 94, 0.12); border-color: rgba(244, 63, 94, 0.32);
  color: #FECDD3; transform: none;
}
[data-testid="stSidebar"] [data-testid="stAlert"] {
  background: rgba(20, 184, 166, 0.10);
  border: 1px solid rgba(45, 212, 191, 0.22);
  border-radius: 12px;
}
[data-testid="stSidebar"] [data-testid="stAlert"] p { color: #A7F3D0; font-size: 0.78rem; }
[data-testid="stSidebar"] [data-testid="stAlert"] svg { color: #2DD4BF; }
.sm-side-foot {
  margin-top: 18px; padding-top: 14px; border-top: 1px solid rgba(148, 163, 184, 0.12);
  color: #5F7689; font-size: 0.66rem; letter-spacing: 0.08em; text-transform: uppercase;
  text-align: center;
}

/* ------------------------------------------------------------- page header */

.sm-page-head { padding: 2px 0 16px; }
.sm-eyebrow {
  display: flex; align-items: center; gap: 8px; color: var(--sm-teal);
  font-size: 0.68rem; letter-spacing: 0.16em; text-transform: uppercase;
  font-weight: 700; margin-bottom: 8px;
}
.sm-eyebrow::before {
  content: ""; width: 18px; height: 2px; border-radius: 2px;
  background: linear-gradient(90deg, #14B8A6, #6366F1);
}
.sm-page-head h1 {
  margin: 0; font-size: 2rem; font-weight: 800; color: var(--sm-ink);
  letter-spacing: -0.035em; line-height: 1.1;
}
.sm-page-head p { margin: 8px 0 0; color: var(--sm-muted); font-size: 0.9rem; max-width: 78ch; }

.sm-section {
  display: flex; align-items: baseline; justify-content: space-between; gap: 16px;
  margin: 26px 0 10px;
}
.sm-section-title {
  font-family: 'Plus Jakarta Sans', sans-serif; font-size: 1.02rem; font-weight: 700;
  color: var(--sm-ink); letter-spacing: -0.01em;
}
.sm-section-sub { color: #94A3B8; font-size: 0.76rem; }

/* ------------------------------------------------------------------- hero */

.sm-hero {
  position: relative; overflow: hidden; border-radius: 22px; padding: 28px 30px;
  background:
    radial-gradient(520px 260px at 88% 0%, rgba(99, 102, 241, 0.30), transparent 60%),
    radial-gradient(480px 280px at 6% 110%, rgba(20, 184, 166, 0.26), transparent 62%),
    linear-gradient(120deg, #0A1120 0%, #0C1B2B 55%, #0A2B2A 100%);
  color: #F8FAFC; display: flex; justify-content: space-between; align-items: center;
  gap: 24px; box-shadow: 0 26px 60px -32px rgba(8, 15, 30, 0.65);
  border: 1px solid rgba(148, 163, 184, 0.14); margin-bottom: 6px;
}
.sm-hero::after {
  content: ""; position: absolute; right: -60px; bottom: -90px; width: 260px; height: 260px;
  border-radius: 50%; border: 1px solid rgba(94, 234, 212, 0.16);
  box-shadow: 0 0 0 28px rgba(94, 234, 212, 0.05), 0 0 0 58px rgba(94, 234, 212, 0.03);
  pointer-events: none;
}
.sm-hero-kicker {
  color: #5EEAD4; font-size: 0.68rem; letter-spacing: 0.16em;
  text-transform: uppercase; font-weight: 700;
}
.sm-hero h1 {
  color: #FFFFFF; margin: 6px 0 7px; font-size: 1.78rem; font-weight: 800;
  letter-spacing: -0.035em; line-height: 1.12;
}
.sm-hero p { color: #A9BACD; margin: 0; max-width: 62ch; font-size: 0.88rem; line-height: 1.5; }
.sm-hero-user {
  display: flex; align-items: center; gap: 12px; padding: 10px 14px; flex: none;
  background: rgba(255, 255, 255, 0.06); border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: 14px; backdrop-filter: blur(6px);
}
.sm-hero-avatar {
  width: 42px; height: 42px; border-radius: 12px; display: grid; place-items: center;
  background: linear-gradient(135deg, #2DD4BF, #6366F1); color: #04121A;
  font-weight: 800; font-size: 0.86rem;
}
.sm-hero-user strong { display: block; color: #F8FAFC; font-size: 0.86rem; line-height: 1.2; }
.sm-hero-user span { display: block; color: #8FA6BC; font-size: 0.72rem; margin-top: 1px; }

/* ---------------------------------------------------------------- metrics */

[data-testid="stMetric"] {
  background: var(--sm-surface); border: 1px solid var(--sm-line);
  border-radius: 16px; padding: 17px 19px 15px; position: relative; overflow: hidden;
  box-shadow: var(--sm-shadow); transition: transform 0.16s ease, box-shadow 0.16s ease;
}
[data-testid="stMetric"]::before {
  content: ""; position: absolute; inset: 0 0 auto 0; height: 3px;
  background: linear-gradient(90deg, #14B8A6, #6366F1);
}
[data-testid="stMetric"]:hover {
  transform: translateY(-2px);
  box-shadow: 0 20px 40px -26px rgba(15, 23, 42, 0.55);
}
[data-testid="stMetricLabel"], [data-testid="stMetricLabel"] p {
  color: #7C8BA1 !important; text-transform: uppercase; font-size: 0.68rem !important;
  letter-spacing: 0.09em; font-weight: 700 !important;
}
[data-testid="stMetricValue"] {
  font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 800;
  font-size: 1.85rem; letter-spacing: -0.03em; color: var(--sm-ink);
  line-height: 1.15; margin-top: 4px;
}
[data-testid="stMetricDelta"] { font-size: 0.74rem; }

/* -------------------------------------------------------- forms / widgets */

[data-testid="stForm"] {
  background: var(--sm-surface); border: 1px solid var(--sm-line);
  border-radius: 18px; padding: 1.15rem 1.3rem 1.05rem;
  box-shadow: var(--sm-shadow);
}
[data-testid="stExpander"] {
  background: var(--sm-surface); border: 1px solid var(--sm-line);
  border-radius: 16px; box-shadow: var(--sm-shadow); overflow: hidden;
}
[data-testid="stExpander"] summary { padding: 0.85rem 1.1rem; font-weight: 600; }
[data-testid="stExpander"] summary:hover { background: #F8FAFC; }
[data-testid="stExpander"] [data-testid="stExpanderDetails"] { padding: 0 1.1rem 1.1rem; }
[data-testid="stExpander"] [data-testid="stForm"] {
  border: 0; box-shadow: none; padding: 0; background: transparent;
}

[data-testid="stVerticalBlockBorderWrapper"] {
  background: var(--sm-surface); border: 1px solid var(--sm-line) !important;
  border-radius: 18px; box-shadow: var(--sm-shadow);
}

.stButton > button, .stFormSubmitButton > button, .stDownloadButton > button {
  border-radius: 11px; font-weight: 600; border: 1px solid #DCE4EE;
  background: #FFFFFF; color: var(--sm-ink); box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
  transition: transform 0.12s ease, box-shadow 0.12s ease, border-color 0.12s ease, color 0.12s ease;
}
.stButton > button:hover, .stFormSubmitButton > button:hover, .stDownloadButton > button:hover {
  border-color: #14B8A6; color: #0F766E; transform: translateY(-1px);
  box-shadow: 0 8px 18px -10px rgba(13, 148, 136, 0.5);
}
button[kind="primary"], button[kind="primaryFormSubmit"],
button[data-testid="stBaseButton-primary"], button[data-testid="stBaseButton-primaryFormSubmit"] {
  background: linear-gradient(135deg, #0F766E 0%, #0D9488 58%, #14B8A6 100%) !important;
  color: #FFFFFF !important; border: none !important;
  box-shadow: 0 10px 22px -12px rgba(13, 148, 136, 0.75) !important;
}
button[kind="primary"]:hover, button[kind="primaryFormSubmit"]:hover,
button[data-testid="stBaseButton-primary"]:hover, button[data-testid="stBaseButton-primaryFormSubmit"]:hover {
  filter: brightness(1.06); transform: translateY(-1px); color: #FFFFFF !important;
}
button:focus-visible, a:focus-visible {
  outline: 2px solid #14B8A6 !important; outline-offset: 2px;
}
[data-testid="InputInstructions"] { display: none; }

[data-testid="stWidgetLabel"] p {
  font-size: 0.79rem; font-weight: 600; color: #3F4F63; letter-spacing: 0.01em;
}
[data-baseweb="input"], [data-baseweb="textarea"], [data-baseweb="select"] > div {
  border-radius: 10px !important;
}
.stTextInput [data-baseweb="input"], .stNumberInput [data-baseweb="input"],
.stDateInput [data-baseweb="input"] {
  background: #F8FAFC; border: 1px solid #E3EAF3;
}
.stTextInput [data-baseweb="input"]:focus-within, .stNumberInput [data-baseweb="input"]:focus-within,
.stDateInput [data-baseweb="input"]:focus-within {
  border-color: #14B8A6; box-shadow: 0 0 0 3px rgba(20, 184, 166, 0.13); background: #FFFFFF;
}
.stTextArea textarea { background: #F8FAFC; border-color: #E3EAF3; border-radius: 10px; }
.stTextArea textarea:focus { border-color: #14B8A6; box-shadow: 0 0 0 3px rgba(20, 184, 166, 0.13); }

[data-testid="stFileUploaderDropzone"] {
  border-radius: 16px; border: 1.5px dashed #CBD5E1; background: #F8FAFC;
  transition: border-color 0.15s ease, background 0.15s ease;
}
[data-testid="stFileUploaderDropzone"]:hover { border-color: #14B8A6; background: #F0FDFA; }

/* ------------------------------------------------------------------- tabs */

[data-testid="stTabs"] [data-baseweb="tab-list"] {
  gap: 5px; background: #EBF0F7; padding: 5px; border-radius: 13px; width: fit-content;
}
[data-testid="stTabs"] button[data-baseweb="tab"] {
  border-radius: 9px; padding: 7px 14px; font-weight: 600; font-size: 0.84rem;
  color: #5B6B80; background: transparent;
}
[data-testid="stTabs"] button[data-baseweb="tab"]:hover { color: var(--sm-ink); }
[data-testid="stTabs"] button[data-baseweb="tab"][aria-selected="true"] {
  background: #FFFFFF; color: var(--sm-ink); box-shadow: 0 2px 8px rgba(15, 23, 42, 0.09);
}
[data-testid="stTabs"] [data-baseweb="tab-highlight"],
[data-testid="stTabs"] [data-baseweb="tab-border"] { display: none; }

/* -------------------------------------------------------------- dataframes */

[data-testid="stDataFrame"] {
  border: 1px solid var(--sm-line); border-radius: 14px; overflow: hidden;
  box-shadow: 0 8px 24px -22px rgba(15, 23, 42, 0.5);
}

/* ------------------------------------------------------------------ cards */

.sm-card-head { padding: 2px 2px 10px; }
.sm-card-title {
  font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 700; font-size: 1rem;
  color: var(--sm-ink); letter-spacing: -0.01em;
}
.sm-card-sub { font-size: 0.77rem; color: #7C8BA1; margin-top: 2px; }

/* ------------------------------------------------------------------ table */

.sm-table-wrap {
  border: 1px solid var(--sm-line); border-radius: 16px; overflow: auto;
  background: #FFFFFF; box-shadow: var(--sm-shadow); margin: 4px 0 12px;
}
table.sm-table { width: 100%; border-collapse: collapse; font-size: 0.84rem; }
.sm-table thead th {
  text-align: left; padding: 11px 14px; background: #F8FAFC; color: #64748B;
  font-size: 0.68rem; text-transform: uppercase; letter-spacing: 0.06em;
  font-weight: 700; border-bottom: 1px solid #E9EEF5; white-space: nowrap;
}
.sm-table tbody td {
  padding: 12px 14px; border-bottom: 1px solid #F1F5F9; color: #334155;
  vertical-align: middle;
}
.sm-table tbody tr:last-child td { border-bottom: none; }
.sm-table tbody tr:hover td { background: #F8FAFC; }
.sm-table .sm-cell-strong { font-weight: 600; color: var(--sm-ink); }
.sm-table .sm-cell-muted { color: #94A3B8; }

/* ------------------------------------------------------------------ badges */

.sm-badge {
  display: inline-flex; align-items: center; gap: 5px; padding: 3px 9px;
  border-radius: 999px; font-size: 0.69rem; font-weight: 700;
  letter-spacing: 0.01em; white-space: nowrap; line-height: 1.4;
}
.sm-badge::before {
  content: ""; width: 5px; height: 5px; border-radius: 50%;
  background: currentColor; opacity: 0.85; flex: none;
}
.sm-badge-success { background: #ECFDF5; color: #047857; }
.sm-badge-warning { background: #FFFBEB; color: #B45309; }
.sm-badge-danger { background: #FFF1F2; color: #BE123C; }
.sm-badge-info { background: #EFF6FF; color: #1D4ED8; }
.sm-badge-neutral { background: #F1F5F9; color: #64748B; }
.sm-badge-teal { background: #CCFBF1; color: #0F766E; }
.sm-badge-indigo { background: #EEF2FF; color: #4338CA; }

/* ------------------------------------------------------------- empty state */

.sm-empty {
  border: 1px dashed #D7E0EC; border-radius: 16px; background: rgba(255, 255, 255, 0.65);
  padding: 26px 20px; text-align: center; margin: 6px 0 14px;
}
.sm-empty-icon {
  width: 44px; height: 44px; margin: 0 auto 10px; border-radius: 13px;
  background: #EEF7F6; display: grid; place-items: center; color: var(--sm-teal);
}
.sm-empty-icon svg { width: 22px; height: 22px; }
.sm-empty-title { font-weight: 700; color: #334155; font-size: 0.9rem; }
.sm-empty-text { color: #94A3B8; font-size: 0.8rem; margin-top: 3px; }

/* ----------------------------------------------------------- skill matrix */

.sm-mx-wrap {
  overflow: auto; max-height: 620px; border: 1px solid var(--sm-line);
  border-radius: 16px; background: #FFFFFF;
  box-shadow: 0 16px 36px -30px rgba(15, 23, 42, 0.5); margin: 4px 0 10px;
}
table.sm-mx { border-collapse: separate; border-spacing: 0; width: 100%; font-size: 0.8rem; }
.sm-mx thead th {
  position: sticky; top: 0; z-index: 2; background: #F8FAFC; color: #64748B;
  font-size: 0.67rem; text-transform: uppercase; letter-spacing: 0.06em;
  font-weight: 700; padding: 10px 8px; border-bottom: 1px solid #E9EEF5;
  text-align: center; white-space: nowrap;
}
.sm-mx thead th.sm-mx-corner {
  text-align: left; padding-left: 16px; left: 0; z-index: 3;
}
.sm-mx tbody td {
  padding: 7px 8px; border-bottom: 1px solid #F1F5F9; text-align: center;
}
.sm-mx tbody tr:last-child td { border-bottom: none; }
.sm-mx tbody tr:hover td { background: #FAFCFE; }
.sm-mx-emp {
  text-align: left !important; font-weight: 600; color: #334155;
  padding-left: 16px !important; white-space: nowrap;
  position: sticky; left: 0; background: #FFFFFF; z-index: 1;
}
.sm-mx tbody tr:hover .sm-mx-emp { background: #FAFCFE; }
.sm-mx-cell {
  display: inline-flex; align-items: center; justify-content: center;
  width: 30px; height: 26px; border-radius: 8px; font-weight: 700; font-size: 0.76rem;
}
.sm-mx-cell.is-empty { color: #CBD5E1; background: #F8FAFC; font-weight: 500; }
.sm-mx-cell.lvl-0 { background: #F1F5F9; color: #64748B; }
.sm-mx-cell.lvl-1 { background: #FEF3C7; color: #B45309; }
.sm-mx-cell.lvl-2 { background: #CCFBF1; color: #0F766E; }
.sm-mx-cell.lvl-3 { background: #5EEAD4; color: #064E45; }
.sm-mx-cell.lvl-4 { background: linear-gradient(135deg, #0D9488, #4338CA); color: #FFFFFF; }
.sm-legend {
  display: flex; flex-wrap: wrap; gap: 10px; align-items: center;
  color: #94A3B8; font-size: 0.72rem; margin: 0 0 14px;
}
.sm-legend-item { display: inline-flex; align-items: center; gap: 5px; }
.sm-legend .sm-mx-cell { width: 22px; height: 20px; border-radius: 6px; font-size: 0.66rem; }

/* ------------------------------------------------------------------ login */

.st-key-login_brand {
  background:
    radial-gradient(700px 400px at 15% 0%, rgba(45, 212, 191, 0.22), transparent 55%),
    radial-gradient(600px 400px at 100% 100%, rgba(99, 102, 241, 0.22), transparent 55%),
    linear-gradient(150deg, #0A1120 0%, #0C1B2B 55%, #0A2626 100%);
  border-radius: 26px; padding: 34px 36px 28px; min-height: 600px;
  box-shadow: 0 30px 70px -35px rgba(8, 15, 30, 0.7);
  border: 1px solid rgba(148, 163, 184, 0.14);
  display: flex;
}
.st-key-login_brand [data-testid="stMarkdownContainer"] { width: 100%; }
.st-key-login_card {
  background: #FFFFFF; border-radius: 24px; padding: 34px 32px 26px;
  border: 1px solid var(--sm-line);
  box-shadow: 0 30px 60px -38px rgba(15, 23, 42, 0.45);
}
.st-key-login_card [data-testid="stForm"] {
  border: 0; box-shadow: none; padding: 0; background: transparent;
}
.st-key-login_card .stFormSubmitButton { width: 100%; }
.st-key-login_card [data-testid="stElementContainer"] { width: 100% !important; }
.st-key-login_card .stFormSubmitButton button { width: 100%; padding: 0.62rem 1rem; font-size: 0.9rem; }

.sm-login-inner { display: flex; flex-direction: column; justify-content: space-between; min-height: 536px; gap: 34px; }
.sm-login-top { display: flex; align-items: center; justify-content: space-between; gap: 16px; }
.sm-login-logo {
  display: flex; align-items: center; gap: 12px; color: #FFFFFF;
  font-family: 'Plus Jakarta Sans', sans-serif; font-weight: 800;
  font-size: 1.16rem; letter-spacing: -0.02em;
}
.sm-login-tag {
  font-size: 0.6rem; letter-spacing: 0.16em; text-transform: uppercase; color: #8FB6C9;
  border: 1px solid rgba(148, 163, 184, 0.22); padding: 5px 10px;
  border-radius: 999px; background: rgba(255, 255, 255, 0.04); white-space: nowrap;
}
.sm-login-eyebrow {
  color: #5EEAD4; font-size: 0.68rem; letter-spacing: 0.18em;
  text-transform: uppercase; font-weight: 700; margin-bottom: 12px;
}
.sm-login-hero h1 {
  color: #F8FAFC; font-size: 2.1rem; line-height: 1.13; margin: 0 0 14px;
  font-weight: 800; letter-spacing: -0.035em; max-width: 15ch;
}
.sm-login-hero p {
  color: #A9BACD; font-size: 0.9rem; line-height: 1.55; max-width: 48ch; margin: 0;
}
.sm-login-features { display: flex; flex-direction: column; gap: 12px; margin-top: 26px; }
.sm-feature { display: flex; gap: 12px; align-items: flex-start; }
.sm-feature-icon {
  width: 30px; height: 30px; border-radius: 9px; background: rgba(45, 212, 191, 0.14);
  border: 1px solid rgba(45, 212, 191, 0.24); display: grid; place-items: center; flex: none;
}
.sm-feature-icon svg { width: 16px; height: 16px; color: #5EEAD4; }
.sm-feature strong { display: block; color: #EAF2FA; font-size: 0.84rem; font-weight: 600; }
.sm-feature span { display: block; color: #8FA6BC; font-size: 0.76rem; line-height: 1.4; }
.sm-login-foot {
  display: flex; flex-wrap: wrap; gap: 18px; color: #6F8599; font-size: 0.72rem;
  border-top: 1px solid rgba(148, 163, 184, 0.12); padding-top: 16px;
}
.sm-login-card-kicker {
  color: var(--sm-teal); font-size: 0.67rem; letter-spacing: 0.16em;
  text-transform: uppercase; font-weight: 700; margin-bottom: 8px;
}
.sm-login-card-title {
  font-family: 'Plus Jakarta Sans', sans-serif; font-size: 1.62rem; font-weight: 800;
  letter-spacing: -0.03em; color: var(--sm-ink); line-height: 1.1;
}
.sm-login-card-sub { color: #7C8BA1; font-size: 0.85rem; margin: 5px 0 18px; }
.sm-demo-hint {
  display: flex; align-items: center; gap: 8px; flex-wrap: wrap; margin-top: 14px;
  padding: 10px 12px; border-radius: 11px; background: #F8FAFC;
  border: 1px dashed #DCE4EE; font-size: 0.76rem; color: #64748B;
}
.sm-demo-hint code {
  background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 6px;
  padding: 2px 6px; font-size: 0.74rem; color: #0F766E;
}
.sm-demo-label {
  font-weight: 700; color: #475569; text-transform: uppercase;
  letter-spacing: 0.08em; font-size: 0.63rem;
}
.sm-login-note { text-align: center; color: #94A3B8; font-size: 0.74rem; margin-top: 16px; }

/* ----------------------------------------------------------------- footer */

.sm-footer {
  margin-top: 46px; padding-top: 18px; border-top: 1px solid var(--sm-line);
  display: flex; justify-content: space-between; flex-wrap: wrap; gap: 10px;
  color: #94A3B8; font-size: 0.72rem;
}
.sm-footer strong { color: #64748B; font-weight: 600; }

/* -------------------------------------------------------------- scrollbar */

::-webkit-scrollbar { width: 10px; height: 10px; }
::-webkit-scrollbar-thumb {
  background: #CBD5E1; border-radius: 8px;
  border: 2px solid transparent; background-clip: content-box;
}
::-webkit-scrollbar-track { background: transparent; }

/* ------------------------------------------------------------- responsive */

@media (max-width: 980px) {
  [data-testid="stMainBlockContainer"], .block-container { padding: 1.3rem 1rem 3rem; }
  .sm-page-head h1 { font-size: 1.62rem; }
  .sm-login-hero h1 { font-size: 1.6rem; }
  .st-key-login_brand { min-height: auto; padding: 26px 24px; }
  .st-key-login_card { padding: 26px 22px; }
  .sm-login-inner { min-height: auto; gap: 26px; }
  .sm-hero { flex-direction: column; align-items: flex-start; }
  .sm-hero-user { align-self: stretch; }
}
"""


def inject_styles() -> None:
    """Inject the global SkillMatrix stylesheet (idempotent per rerun)."""
    st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Shell components
# ---------------------------------------------------------------------------


def sidebar_brand() -> None:
    st.sidebar.markdown(
        f"""
        <div class="sm-side-brand">
          {logo_svg(40)}
          <div>
            <div class="sm-side-brand-name">SkillMatrix</div>
            <div class="sm-side-brand-sub">Qualification suite</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def sidebar_user(user: dict[str, Any]) -> None:
    username = str(user.get("username", "utilizator"))
    role = str(user.get("role", "Operator"))
    st.sidebar.markdown(
        f"""
        <div class="sm-side-user">
          <div class="sm-avatar">{html.escape(initials(username))}</div>
          <div>
            <div class="sm-side-user-name">{html.escape(username)}</div>
            <div class="sm-side-user-role">{html.escape(role)}</div>
          </div>
          <span class="sm-online" title="Sesiune activă"></span>
        </div>
        <div class="sm-nav-label">Navigare</div>
        """,
        unsafe_allow_html=True,
    )


def sidebar_footer() -> None:
    st.sidebar.markdown('<div class="sm-side-foot">SkillMatrix · MVP</div>', unsafe_allow_html=True)


def page_header(title: str, subtitle: str = "", eyebrow: str = "SkillMatrix") -> None:
    st.markdown(
        f"""
        <div class="sm-page-head">
          <div class="sm-eyebrow">{html.escape(eyebrow)}</div>
          <h1>{html.escape(title)}</h1>
          {f"<p>{html.escape(subtitle)}</p>" if subtitle else ""}
        </div>
        """,
        unsafe_allow_html=True,
    )


def welcome_hero(user: dict[str, Any], title: str, subtitle: str) -> None:
    username = str(user.get("username", "utilizator"))
    role = str(user.get("role", "Operator"))
    st.markdown(
        f"""
        <div class="sm-hero">
          <div>
            <div class="sm-hero-kicker">{html.escape(romanian_date(datetime.now()))}</div>
            <h1>{html.escape(title)}</h1>
            <p>{html.escape(subtitle)}</p>
          </div>
          <div class="sm-hero-user">
            <div class="sm-hero-avatar">{html.escape(initials(username))}</div>
            <div>
              <strong>{html.escape(username)}</strong>
              <span>{html.escape(role)}</span>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section_title(title: str, subtitle: str = "") -> None:
    st.markdown(
        f"""
        <div class="sm-section">
          <div class="sm-section-title">{html.escape(title)}</div>
          {f'<div class="sm-section-sub">{html.escape(subtitle)}</div>' if subtitle else ""}
        </div>
        """,
        unsafe_allow_html=True,
    )


def card_head(title: str, subtitle: str = "") -> None:
    st.markdown(
        f"""
        <div class="sm-card-head">
          <div class="sm-card-title">{html.escape(title)}</div>
          {f'<div class="sm-card-sub">{html.escape(subtitle)}</div>' if subtitle else ""}
        </div>
        """,
        unsafe_allow_html=True,
    )


def empty_state(title: str, message: str = "") -> None:
    st.markdown(
        f"""
        <div class="sm-empty">
          <div class="sm-empty-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"
                 stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <path d="M4 7.5A2.5 2.5 0 0 1 6.5 5h11A2.5 2.5 0 0 1 20 7.5v9a2.5 2.5 0 0 1-2.5 2.5h-11A2.5 2.5 0 0 1 4 16.5z"/>
              <path d="M4 13h4l1.5 2h5L16 13h4"/>
            </svg>
          </div>
          <div class="sm-empty-title">{html.escape(title)}</div>
          {f'<div class="sm-empty-text">{html.escape(message)}</div>' if message else ""}
        </div>
        """,
        unsafe_allow_html=True,
    )


def badge(text: str, tone: str = "neutral") -> str:
    safe_tone = tone if tone in {"success", "warning", "danger", "info", "neutral", "teal", "indigo"} else "neutral"
    return f'<span class="sm-badge sm-badge-{safe_tone}">{html.escape(str(text))}</span>'


def table(headers: Sequence[str], rows: Iterable[Sequence[str]]) -> str:
    """Render a styled HTML table. Cell content is treated as safe HTML."""
    head = "".join(f"<th>{html.escape(str(h))}</th>" for h in headers)
    body = "".join(
        "<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>" for row in rows
    )
    return f'<div class="sm-table-wrap"><table class="sm-table"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def skill_matrix_html(pivot: pd.DataFrame) -> str:
    skills = [str(c) for c in pivot.columns]
    head = "".join(f"<th>{html.escape(skill)}</th>" for skill in skills)
    body_rows = []
    for employee, row in pivot.iterrows():
        cells = []
        for skill in pivot.columns:
            value = row[skill]
            if pd.isna(value):
                cells.append('<td><span class="sm-mx-cell is-empty" title="Neevaluat">–</span></td>')
            else:
                level = int(value)
                cells.append(
                    f'<td><span class="sm-mx-cell lvl-{level}" title="Nivel {level}">{level}</span></td>'
                )
        body_rows.append(
            f'<tr><td class="sm-mx-emp">{html.escape(str(employee))}</td>{"".join(cells)}</tr>'
        )
    legend = (
        '<div class="sm-legend">'
        '<span class="sm-legend-item">Legendă:</span>'
        + "".join(
            f'<span class="sm-legend-item"><span class="sm-mx-cell lvl-{level}">{level}</span>{html.escape(label)}</span>'
            for level, label in (
                (0, "Neinstruit"),
                (1, "În instruire"),
                (2, "Autonom"),
                (3, "Avansat"),
                (4, "Expert / Trainer"),
            )
        )
        + "</div>"
    )
    return (
        f'<div class="sm-mx-wrap"><table class="sm-mx"><thead><tr>'
        f'<th class="sm-mx-corner">Angajat</th>{head}</tr></thead>'
        f'<tbody>{"".join(body_rows)}</tbody></table></div>{legend}'
    )


# ---------------------------------------------------------------------------
# Charts
# ---------------------------------------------------------------------------


def _styled(chart: alt.Chart) -> alt.Chart:
    return (
        chart.configure_view(strokeOpacity=0)
        .configure_axis(
            grid=True,
            gridColor="#EEF2F7",
            gridDash=[3, 4],
            domain=False,
            tickColor="#E6ECF4",
            labelColor="#7C8BA1",
            titleColor="#94A3B8",
            labelFont=CHART_FONT,
            titleFont=CHART_FONT,
            labelFontSize=11,
            titleFontSize=11,
            titleFontWeight=600,
        )
        .configure_legend(
            labelColor="#64748B",
            titleColor="#64748B",
            labelFont=CHART_FONT,
            titleFont=CHART_FONT,
            labelFontSize=11,
            symbolType="circle",
            symbolSize=90,
            orient="top",
            direction="horizontal",
            offset=8,
        )
        .configure(background="transparent", font=CHART_FONT)
    )


def output_scrap_chart(by_date: pd.DataFrame) -> alt.Chart:
    data = by_date.reset_index()
    date_col = data.columns[0]
    data = data.rename(columns={date_col: "data"})
    data["data"] = pd.to_datetime(data["data"])
    long = data.melt(
        id_vars="data", value_vars=["output_qty", "scrap_qty"],
        var_name="serie", value_name="valoare",
    )
    long["serie"] = long["serie"].map({"output_qty": "Output", "scrap_qty": "Rebuturi"})
    chart = (
        alt.Chart(long)
        .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4, size=13)
        .encode(
            x=alt.X("data:T", title=None, axis=alt.Axis(format="%d.%m", labelAngle=0, tickCount=8)),
            xOffset=alt.XOffset("serie:N", sort=["Output", "Rebuturi"]),
            y=alt.Y("valoare:Q", title=None, axis=alt.Axis(tickCount=5)),
            color=alt.Color(
                "serie:N",
                scale=alt.Scale(domain=["Output", "Rebuturi"], range=[TEAL_BRIGHT, ROSE]),
                legend=alt.Legend(orient="top", title=None),
            ),
            tooltip=[
                alt.Tooltip("data:T", title="Data", format="%d.%m.%Y"),
                alt.Tooltip("serie:N", title="Serie"),
                alt.Tooltip("valoare:Q", title="Cantitate", format=",.0f"),
            ],
        )
        .properties(height=250)
    )
    return _styled(chart)


def productivity_chart(by_date: pd.DataFrame) -> alt.Chart:
    data = by_date.reset_index()
    date_col = data.columns[0]
    data = data.rename(columns={date_col: "data"})
    data["data"] = pd.to_datetime(data["data"])
    base = alt.Chart(data).encode(
        x=alt.X("data:T", title=None, axis=alt.Axis(format="%d.%m", labelAngle=0, tickCount=8)),
        y=alt.Y("productivity:Q", title=None, axis=alt.Axis(tickCount=5)),
    )
    area = base.mark_area(
        line={"color": "#6366F1", "strokeWidth": 2.4},
        color=alt.Gradient(
            gradient="linear",
            stops=[
                alt.GradientStop(color="rgba(99,102,241,0.30)", offset=0),
                alt.GradientStop(color="rgba(99,102,241,0.02)", offset=1),
            ],
            x1=1, x2=1, y1=1, y2=0,
        ),
    )
    points = base.mark_circle(size=38, color="#6366F1", opacity=0.9)
    chart = (
        (area + points)
        .encode(
            tooltip=[
                alt.Tooltip("data:T", title="Data", format="%d.%m.%Y"),
                alt.Tooltip("productivity:Q", title="Productivitate", format=".2f"),
            ]
        )
        .properties(height=250)
    )
    return _styled(chart)


def employee_productivity_chart(by_emp: pd.DataFrame) -> alt.Chart:
    data = by_emp.copy()
    chart = (
        alt.Chart(data)
        .mark_bar(cornerRadiusEnd=6, height=20)
        .encode(
            y=alt.Y("employee_name:N", sort="-x", title=None),
            x=alt.X("productivity:Q", title=None, axis=alt.Axis(tickCount=5)),
            color=alt.Color(
                "productivity:Q",
                scale=alt.Scale(range=["#99F6E4", "#14B8A6", "#4338CA"]),
                legend=None,
            ),
            tooltip=[
                alt.Tooltip("employee_name:N", title="Angajat"),
                alt.Tooltip("productivity:Q", title="Productivitate", format=".2f"),
                alt.Tooltip("output_qty:Q", title="Output", format=",.0f"),
            ],
        )
        .properties(height=alt.Step(34))
    )
    return _styled(chart)


def chart_card(title: str, subtitle: str, chart: alt.Chart) -> None:
    with st.container(border=True):
        card_head(title, subtitle)
        st.altair_chart(chart, use_container_width=True)


def footer() -> None:
    st.markdown(
        """
        <div class="sm-footer">
          <span><strong>SkillMatrix</strong> · Employee Qualification &amp; Performance Management</span>
          <span>MVP · date locale · acces securizat</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
