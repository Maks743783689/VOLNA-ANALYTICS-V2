import html
import json
import sqlite3
from datetime import datetime
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Volna Monitor",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "reviews.db"
DAILY_REVIEWS_PATH = BASE_DIR / "daily_reviews.json"

TABLE_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Plus+Jakarta+Sans:wght@700;800&display=swap');
    * { box-sizing: border-box; }
    body {
        margin: 0;
        padding: 0;
        background: transparent;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        color: #e2e8f0;
    }
    .volna-table-wrap {
        background: rgba(15, 28, 56, 0.85);
        border: 1px solid rgba(56, 189, 248, 0.25);
        border-radius: 16px;
        overflow: hidden;
        box-shadow: 0 10px 28px rgba(2, 6, 23, 0.45);
    }
    .volna-table-scroll {
        max-height: 430px;
        overflow-y: auto;
    }
    .volna-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 13.5px;
    }
    .volna-table thead th {
        position: sticky;
        top: 0;
        z-index: 2;
        background: linear-gradient(90deg, #0d1d3d 0%, #132852 100%);
        color: #7dd3fc;
        font-size: 11px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.07em;
        padding: 12px 14px;
        text-align: left;
        border-bottom: 1px solid rgba(56, 189, 248, 0.28);
    }
    .volna-table tbody tr {
        border-bottom: 1px solid rgba(148, 163, 184, 0.12);
    }
    .volna-table tbody tr:nth-child(even) {
        background: rgba(255, 255, 255, 0.02);
    }
    .volna-table tbody tr:hover {
        background: rgba(56, 189, 248, 0.12);
    }
    .volna-table td {
        padding: 11px 14px;
        color: #e2e8f0;
        vertical-align: middle;
    }
    .cell-main { font-weight: 700; color: #ffffff; }
    .cell-num { font-variant-numeric: tabular-nums; font-weight: 700; color: #f1f5f9; white-space: nowrap; }
    .badge {
        display: inline-flex;
        align-items: center;
        gap: 4px;
        padding: 3px 9px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 700;
        white-space: nowrap;
    }
    .badge-good { background: rgba(16, 185, 129, 0.16); color: #34d399; border: 1px solid rgba(52, 211, 153, 0.35); }
    .badge-warn { background: rgba(245, 158, 11, 0.16); color: #fbbf24; border: 1px solid rgba(251, 191, 36, 0.35); }
    .badge-bad  { background: rgba(244, 63, 94, 0.16);  color: #fb7185; border: 1px solid rgba(251, 113, 133, 0.35); }
    .badge-zone { background: rgba(99, 102, 241, 0.18); color: #c7d2fe; border: 1px solid rgba(129, 140, 248, 0.3); }
    .bar-track {
        width: 76px;
        height: 7px;
        background: rgba(148, 163, 184, 0.18);
        border-radius: 999px;
        overflow: hidden;
        display: inline-block;
        vertical-align: middle;
        margin-right: 7px;
    }
    .bar-fill {
        height: 100%;
        border-radius: 999px;
        background: linear-gradient(90deg, #38bdf8, #818cf8);
    }
</style>
"""

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Plus+Jakarta+Sans:wght@700;800&display=swap');

    :root {
        --bg-deep: #060d1f;
        --card-bg: rgba(15, 28, 56, 0.78);
        --card-border: rgba(56, 189, 248, 0.22);
        --card-border-hover: rgba(56, 189, 248, 0.55);
        --ink: #f8fafc;
        --muted: #94a3b8;
        --cyan: #38bdf8;
        --blue: #3b82f6;
        --indigo: #6366f1;
        --good: #34d399;
        --good-bg: rgba(16, 185, 129, 0.16);
        --warn: #fbbf24;
        --warn-bg: rgba(245, 158, 11, 0.16);
        --bad: #fb7185;
        --bad-bg: rgba(244, 63, 94, 0.16);
    }

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
        color: var(--ink) !important;
    }

    .stApp {
        background:
            radial-gradient(circle at 12% 10%, rgba(14, 165, 233, 0.22) 0%, transparent 38%),
            radial-gradient(circle at 88% 15%, rgba(99, 102, 241, 0.24) 0%, transparent 42%),
            radial-gradient(circle at 50% 92%, rgba(6, 182, 212, 0.16) 0%, transparent 45%),
            linear-gradient(160deg, #050b1a 0%, #0a1631 48%, #071226 100%) !important;
        background-attachment: fixed !important;
    }

    .block-container {
        max-width: 1580px;
        padding-top: 1.5rem;
        padding-bottom: 3rem;
    }

    h1, h2, h3 {
        font-family: 'Plus Jakarta Sans', 'Inter', sans-serif !important;
        letter-spacing: -0.02em;
    }

    h1 {
        font-size: 32px !important;
        font-weight: 800 !important;
        background: linear-gradient(90deg, #ffffff 0%, #7dd3fc 55%, #a5b4fc 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.15rem !important;
    }

    h2 {
        color: #f1f5f9 !important;
        font-size: 21px !important;
        font-weight: 700 !important;
    }

    h3 {
        color: #e2e8f0 !important;
        font-size: 17px !important;
        font-weight: 700 !important;
        margin-bottom: 0.6rem !important;
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, rgba(6, 13, 31, 0.96) 0%, rgba(11, 24, 52, 0.96) 100%) !important;
        border-right: 1px solid rgba(56, 189, 248, 0.18) !important;
        backdrop-filter: blur(14px);
    }

    section[data-testid="stSidebar"] * {
        color: #e2e8f0 !important;
    }

    .brand-card {
        background: linear-gradient(135deg, rgba(14, 165, 233, 0.18), rgba(99, 102, 241, 0.18));
        border: 1px solid rgba(56, 189, 248, 0.35);
        border-radius: 16px;
        padding: 14px 16px;
        margin-bottom: 6px;
    }

    .brand-title {
        display: flex;
        align-items: center;
        gap: 10px;
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 21px;
        font-weight: 800;
        color: #ffffff !important;
    }

    .brand-pulse {
        width: 10px;
        height: 10px;
        border-radius: 50%;
        background: #38bdf8;
        box-shadow: 0 0 12px #38bdf8, 0 0 24px #38bdf8;
    }

    section[data-testid="stSidebar"] [data-testid="stRadio"] > label {
        font-size: 11px !important;
        font-weight: 700 !important;
        text-transform: uppercase;
        letter-spacing: 0.09em;
        color: #7dd3fc !important;
    }

    section[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label {
        background: rgba(255, 255, 255, 0.03) !important;
        border: 1px solid transparent !important;
        border-radius: 12px !important;
        padding: 10px 14px !important;
        margin-bottom: 4px;
        font-size: 14px !important;
        font-weight: 600 !important;
        transition: all 0.2s ease;
    }

    section[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label:hover {
        background: rgba(56, 189, 248, 0.12) !important;
        border-color: rgba(56, 189, 248, 0.3) !important;
    }

    section[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label[data-checked="true"] {
        background: linear-gradient(90deg, rgba(14, 165, 233, 0.28), rgba(99, 102, 241, 0.24)) !important;
        border-color: rgba(56, 189, 248, 0.6) !important;
        color: #ffffff !important;
    }

    section[data-testid="stSidebar"] a[kind="secondary"] {
        background: linear-gradient(90deg, rgba(14, 165, 233, 0.2), rgba(59, 130, 246, 0.2)) !important;
        border: 1px solid rgba(56, 189, 248, 0.4) !important;
        border-radius: 12px !important;
        color: #ffffff !important;
        font-weight: 700 !important;
    }

    section[data-testid="stSidebar"] a[kind="secondary"]:hover {
        background: linear-gradient(90deg, rgba(14, 165, 233, 0.38), rgba(59, 130, 246, 0.38)) !important;
        border-color: #38bdf8 !important;
    }

    div[data-baseweb="select"] > div,
    div[data-baseweb="input"] > div,
    div[data-baseweb="textarea"] > div {
        background-color: rgba(15, 28, 56, 0.85) !important;
        border-color: rgba(56, 189, 248, 0.3) !important;
        border-radius: 12px !important;
        color: #f8fafc !important;
    }

    label, .stSelectbox label, .stTextInput label, .stTextArea label, .stSlider label {
        color: #cbd5e1 !important;
        font-weight: 600 !important;
    }

    .kpi-card {
        position: relative;
        overflow: hidden;
        background: linear-gradient(145deg, rgba(16, 31, 62, 0.88), rgba(10, 20, 42, 0.92));
        border: 1px solid var(--card-border);
        border-radius: 18px;
        padding: 18px 20px;
        box-shadow: 0 10px 30px rgba(2, 6, 23, 0.45);
        backdrop-filter: blur(12px);
        transition: transform 0.2s ease, border-color 0.2s ease;
    }

    .kpi-card:hover {
        transform: translateY(-3px);
        border-color: var(--card-border-hover);
    }

    .kpi-card::before {
        content: "";
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 3px;
        background: linear-gradient(90deg, #38bdf8, #818cf8);
    }

    .kpi-top {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 10px;
    }

    .kpi-label {
        font-size: 12px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #94a3b8;
    }

    .kpi-pill {
        font-size: 11px;
        font-weight: 700;
        padding: 3px 9px;
        border-radius: 999px;
        background: rgba(56, 189, 248, 0.16);
        color: #7dd3fc;
        border: 1px solid rgba(56, 189, 248, 0.3);
    }

    .kpi-val {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 32px;
        font-weight: 800;
        color: #ffffff;
        line-height: 1.1;
    }

    .kpi-sub {
        font-size: 12.5px;
        color: #94a3b8;
        margin-top: 6px;
    }

    .badge {
        display: inline-flex;
        align-items: center;
        gap: 4px;
        padding: 4px 10px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 700;
        white-space: nowrap;
    }

    .badge-good { background: var(--good-bg); color: var(--good); border: 1px solid rgba(52, 211, 153, 0.35); }
    .badge-warn { background: var(--warn-bg); color: var(--warn); border: 1px solid rgba(251, 191, 36, 0.35); }
    .badge-bad  { background: var(--bad-bg);  color: var(--bad);  border: 1px solid rgba(251, 113, 133, 0.35); }
    .badge-zone { background: rgba(99, 102, 241, 0.18); color: #c7d2fe; border: 1px solid rgba(129, 140, 248, 0.3); }

    .glass-panel {
        background: var(--card-bg);
        border: 1px solid var(--card-border);
        border-radius: 18px;
        padding: 20px 22px;
        box-shadow: 0 10px 28px rgba(2, 6, 23, 0.4);
        backdrop-filter: blur(12px);
        margin-bottom: 12px;
    }

    .review-head {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        margin-bottom: 6px;
    }

    .review-title {
        font-weight: 700;
        font-size: 15.5px;
        color: #ffffff;
    }

    .review-meta {
        font-size: 12px;
        color: #94a3b8;
    }

    .review-body {
        font-size: 14px;
        line-height: 1.55;
        color: #cbd5e1;
        margin: 8px 0 0 0;
    }

    div[data-testid="stPlotlyChart"] {
        background: var(--card-bg);
        border: 1px solid var(--card-border);
        border-radius: 18px;
        padding: 10px;
        box-shadow: 0 10px 28px rgba(2, 6, 23, 0.4);
    }

    div[data-testid="stMetric"] {
        background: var(--card-bg);
        border: 1px solid var(--card-border);
        border-radius: 16px;
        padding: 14px 18px;
    }

    .stButton > button, .stFormSubmitButton > button {
        background: linear-gradient(90deg, #0284c7 0%, #2563eb 100%) !important;
        color: #ffffff !important;
        border: 1px solid rgba(125, 211, 252, 0.4) !important;
        border-radius: 12px !important;
        font-weight: 700 !important;
        font-size: 14px !important;
        min-height: 42px;
        box-shadow: 0 6px 18px rgba(2, 132, 199, 0.35);
    }

    .stButton > button:hover, .stFormSubmitButton > button:hover {
        background: linear-gradient(90deg, #0ea5e9 0%, #3b82f6 100%) !important;
        border-color: #7dd3fc !important;
    }

    hr {
        border-color: rgba(56, 189, 248, 0.18) !important;
    }

    footer, #MainMenu {
        visibility: hidden;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def connect_db():
    return sqlite3.connect(DB_PATH)


def init_db():
    with connect_db() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS reviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                branch TEXT,
                rating INTEGER,
                comment TEXT,
                source TEXT DEFAULT 'Вручную',
                created_at TEXT
            )
            """
