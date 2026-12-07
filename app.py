import html
import json
import sqlite3
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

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

FONT_STACK = "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif"

TABLE_CSS = f"""
<style>
    * {{ box-sizing: border-box; }}
    body {{
        margin: 0;
        padding: 0;
        background: transparent;
        font-family: {FONT_STACK};
        color: #f8fafc;
        -webkit-font-smoothing: antialiased;
    }}
    .volna-table-wrap {{
        background: rgba(15, 28, 56, 0.92);
        border: 1px solid rgba(56, 189, 248, 0.3);
        border-radius: 16px;
        overflow: hidden;
        box-shadow: 0 10px 28px rgba(2, 6, 23, 0.45);
    }}
    .volna-table-scroll {{
        max-height: 460px;
        overflow-y: auto;
    }}
    .volna-table {{
        width: 100%;
        border-collapse: collapse;
        font-family: {FONT_STACK};
        font-size: 13.5px;
    }}
    .volna-table thead th {{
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
        border-bottom: 1px solid rgba(56, 189, 248, 0.3);
    }}
    .volna-table tbody tr {{
        border-bottom: 1px solid rgba(148, 163, 184, 0.14);
    }}
    .volna-table tbody tr:nth-child(even) {{
        background: rgba(255, 255, 255, 0.025);
    }}
    .volna-table tbody tr:hover {{
        background: rgba(56, 189, 248, 0.14);
    }}
    .volna-table td {{
        padding: 11px 14px;
        color: #f8fafc;
        vertical-align: middle;
    }}
    .cell-main {{ font-weight: 700; color: #ffffff; }}
    .cell-num {{ font-variant-numeric: tabular-nums; font-weight: 700; color: #f8fafc; white-space: nowrap; }}
    .badge {{
        display: inline-flex;
        align-items: center;
        gap: 4px;
        padding: 3px 9px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 700;
        white-space: nowrap;
    }}
    .badge-good {{ background: rgba(16, 185, 129, 0.2); color: #34d399; border: 1px solid rgba(52, 211, 153, 0.45); }}
    .badge-warn {{ background: rgba(245, 158, 11, 0.2); color: #fbbf24; border: 1px solid rgba(251, 191, 36, 0.45); }}
    .badge-bad  {{ background: rgba(244, 63, 94, 0.2);  color: #fb7185; border: 1px solid rgba(251, 113, 133, 0.45); }}
    .badge-zone {{ background: rgba(99, 102, 241, 0.24); color: #e0e7ff; border: 1px solid rgba(129, 140, 248, 0.4); }}
    .gis-link {{
        display: inline-flex;
        align-items: center;
        gap: 5px;
        padding: 6px 12px;
        border-radius: 9px;
        background: linear-gradient(90deg, #0284c7, #2563eb);
        border: 1px solid rgba(125, 211, 252, 0.55);
        color: #ffffff !important;
        text-decoration: none;
        font-size: 12px;
        font-weight: 700;
        white-space: nowrap;
    }}
    .gis-link:hover {{
        background: linear-gradient(90deg, #0ea5e9, #3b82f6);
    }}
    .bar-track {{
        width: 76px;
        height: 7px;
        background: rgba(148, 163, 184, 0.22);
        border-radius: 999px;
        overflow: hidden;
        display: inline-block;
        vertical-align: middle;
        margin-right: 7px;
    }}
    .bar-fill {{
        height: 100%;
        border-radius: 999px;
        background: linear-gradient(90deg, #38bdf8, #818cf8);
    }}
</style>
"""

st.markdown(
    f"""
    <style>
    :root {{
        --bg-deep: #060d1f;
        --card-bg: rgba(15, 28, 56, 0.88);
        --card-border: rgba(56, 189, 248, 0.28);
        --card-border-hover: rgba(56, 189, 248, 0.65);
        --ink: #f8fafc;
        --muted: #cbd5e1;
        --cyan: #38bdf8;
        --blue: #3b82f6;
        --indigo: #6366f1;
        --good: #34d399;
        --good-bg: rgba(16, 185, 129, 0.2);
        --warn: #fbbf24;
        --warn-bg: rgba(245, 158, 11, 0.2);
        --bad: #fb7185;
        --bad-bg: rgba(244, 63, 94, 0.2);
    }}

    body, .stApp, [data-testid="stAppViewContainer"] {{
        font-family: {FONT_STACK};
        color: #f8fafc;
        -webkit-font-smoothing: antialiased;
    }}

    .stApp {{
        background:
            radial-gradient(circle at 12% 10%, rgba(14, 165, 233, 0.22) 0%, transparent 38%),
            radial-gradient(circle at 88% 15%, rgba(99, 102, 241, 0.24) 0%, transparent 42%),
            radial-gradient(circle at 50% 92%, rgba(6, 182, 212, 0.16) 0%, transparent 45%),
            linear-gradient(160deg, #050b1a 0%, #0a1631 48%, #071226 100%);
        background-attachment: fixed;
    }}

    .block-container {{
        max-width: 1580px;
        padding-top: 1.5rem;
        padding-bottom: 3rem;
    }}

    h1, h2, h3 {{
        font-family: {FONT_STACK};
        letter-spacing: -0.02em;
    }}

    h1 {{
        font-size: 32px !important;
        font-weight: 800 !important;
        background: linear-gradient(90deg, #ffffff 0%, #7dd3fc 55%, #a5b4fc 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.15rem !important;
    }}

    h2 {{
        color: #f8fafc !important;
        font-size: 21px !important;
        font-weight: 700 !important;
    }}

    h3 {{
        color: #f1f5f9 !important;
        font-size: 17px !important;
        font-weight: 700 !important;
        margin-bottom: 0.6rem !important;
    }}

    [data-testid="stCaptionContainer"] p,
    [data-testid="stCaptionContainer"] {{
        color: #94a3b8 !important;
        font-family: {FONT_STACK};
    }}

    section[data-testid="stSidebar"] {{
        background: linear-gradient(180deg, rgba(6, 13, 31, 0.97) 0%, rgba(11, 24, 52, 0.97) 100%) !important;
        border-right: 1px solid rgba(56, 189, 248, 0.2) !important;
    }}

    section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] label div[data-testid="stMarkdownContainer"] p {{
        color: #f1f5f9 !important;
        font-family: {FONT_STACK};
    }}

    .brand-card {{
        background: linear-gradient(135deg, rgba(14, 165, 233, 0.2), rgba(99, 102, 241, 0.2));
        border: 1px solid rgba(56, 189, 248, 0.38);
        border-radius: 16px;
        padding: 14px 16px;
        margin-bottom: 6px;
    }}

    .brand-title {{
        display: flex;
        align-items: center;
        gap: 10px;
        font-family: {FONT_STACK};
        font-size: 21px;
        font-weight: 800;
        color: #ffffff;
    }}

    .brand-pulse {{
        width: 10px;
        height: 10px;
        border-radius: 50%;
        background: #38bdf8;
        box-shadow: 0 0 12px #38bdf8, 0 0 24px #38bdf8;
    }}

    section[data-testid="stSidebar"] [data-testid="stRadio"] > label {{
        font-size: 11px !important;
        font-weight: 700 !important;
        text-transform: uppercase;
        letter-spacing: 0.09em;
        color: #7dd3fc !important;
    }}

    section[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label {{
        background: rgba(255, 255, 255, 0.03) !important;
        border: 1px solid transparent !important;
        border-radius: 12px !important;
        padding: 10px 14px !important;
        margin-bottom: 4px;
        font-size: 14px !important;
        font-weight: 600 !important;
    }}

    section[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label:hover {{
        background: rgba(56, 189, 248, 0.14) !important;
        border-color: rgba(56, 189, 248, 0.35) !important;
    }}

    section[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label[data-checked="true"] {{
        background: linear-gradient(90deg, rgba(14, 165, 233, 0.3), rgba(99, 102, 241, 0.25)) !important;
        border-color: rgba(56, 189, 248, 0.65) !important;
        color: #ffffff !important;
    }}

    div[data-baseweb="select"] > div,
    div[data-baseweb="input"] > div,
    div[data-baseweb="textarea"] > div {{
        background-color: rgba(15, 28, 56, 0.92) !important;
        border-color: rgba(56, 189, 248, 0.35) !important;
        border-radius: 12px !important;
        color: #ffffff !important;
        font-family: {FONT_STACK};
    }}

    label, .stSelectbox label, .stTextInput label, .stTextArea label, .stSlider label {{
        color: #e2e8f0 !important;
        font-weight: 600 !important;
        font-family: {FONT_STACK};
    }}

    .kpi-card {{
        position: relative;
        overflow: hidden;
        background: linear-gradient(145deg, rgba(16, 31, 62, 0.92), rgba(10, 20, 42, 0.95));
        border: 1px solid var(--card-border);
        border-radius: 18px;
        padding: 18px 20px;
        box-shadow: 0 10px 30px rgba(2, 6, 23, 0.45);
    }}

    .kpi-card::before {{
        content: "";
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 3px;
        background: linear-gradient(90deg, #38bdf8, #818cf8);
    }}

    .kpi-top {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 10px;
    }}

    .kpi-label {{
        font-size: 12px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #94a3b8;
    }}

    .kpi-pill {{
        font-size: 11px;
        font-weight: 700;
        padding: 3px 9px;
        border-radius: 999px;
        background: rgba(56, 189, 248, 0.18);
        color: #7dd3fc;
        border: 1px solid rgba(56, 189, 248, 0.35);
    }}

    .kpi-val {{
        font-family: {FONT_STACK};
        font-size: 32px;
        font-weight: 800;
        color: #ffffff;
        line-height: 1.1;
    }}

    .kpi-sub {{
        font-size: 12.5px;
        color: #94a3b8;
        margin-top: 6px;
    }}

    .badge {{
        display: inline-flex;
        align-items: center;
        gap: 4px;
        padding: 4px 10px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 700;
        white-space: nowrap;
    }}

    .badge-good {{ background: var(--good-bg); color: var(--good); border: 1px solid rgba(52, 211, 153, 0.45); }}
    .badge-warn {{ background: var(--warn-bg); color: var(--warn); border: 1px solid rgba(251, 191, 36, 0.45); }}
    .badge-bad  {{ background: var(--bad-bg);  color: var(--bad);  border: 1px solid rgba(251, 113, 133, 0.45); }}
    .badge-zone {{ background: rgba(99, 102, 241, 0.24); color: #e0e7ff; border: 1px solid rgba(129, 140, 248, 0.4); }}

    .gis-card-item {{
        background: linear-gradient(135deg, rgba(16, 31, 62, 0.94), rgba(11, 22, 46, 0.96));
        border: 1px solid rgba(56, 189, 248, 0.3);
        border-radius: 14px;
        padding: 13px 18px;
        margin-bottom: 10px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 14px;
        flex-wrap: wrap;
        box-shadow: 0 6px 18px rgba(2, 6, 23, 0.35);
    }}

    .gis-card-item:hover {{
        border-color: rgba(56, 189, 248, 0.65);
    }}

    .gis-card-addr {{
        font-family: {FONT_STACK};
        font-size: 15px;
        font-weight: 700;
        color: #ffffff;
    }}

    .gis-card-sub {{
        font-family: {FONT_STACK};
        font-size: 12.5px;
        color: #cbd5e1;
        margin-top: 4px;
    }}

    .gis-open-btn {{
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 6px;
        padding: 9px 16px;
        border-radius: 11px;
        background: linear-gradient(90deg, #0284c7 0%, #2563eb 100%);
        border: 1px solid rgba(125, 211, 252, 0.55);
        color: #ffffff !important;
        text-decoration: none !important;
        font-family: {FONT_STACK};
        font-size: 13px;
        font-weight: 700;
        white-space: nowrap;
        box-shadow: 0 4px 14px rgba(2, 132, 199, 0.38);
    }}

    .gis-open-btn:hover {{
        background: linear-gradient(90deg, #0ea5e9 0%, #3b82f6 100%);
        border-color: #ffffff;
    }}

    .glass-panel {{
        background: var(--card-bg);
        border: 1px solid var(--card-border);
        border-radius: 18px;
        padding: 20px 22px;
        box-shadow: 0 10px 28px rgba(2, 6, 23, 0.4);
        margin-bottom: 12px;
    }}

    .review-head {{
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        margin-bottom: 6px;
    }}

    .review-title {{
        font-weight: 700;
        font-size: 15.5px;
        color: #ffffff;
    }}

    .review-meta {{
        font-size: 12px;
        color: #94a3b8;
    }}

    .review-body {{
        font-size: 14px;
        line-height: 1.55;
        color: #e2e8f0;
        margin: 8px 0 0 0;
    }}

    div[data-testid="stPlotlyChart"] {{
        background: var(--card-bg);
        border: 1px solid var(--card-border);
        border-radius: 18px;
        padding: 10px;
        box-shadow: 0 10px 28px rgba(2, 6, 23, 0.4);
    }}

    [data-testid="stMetric"] {{
        background: linear-gradient(145deg, rgba(16, 31, 62, 0.92), rgba(10, 20, 42, 0.95));
        border: 1px solid var(--card-border);
        border-radius: 16px;
        padding: 16px 20px;
    }}

    [data-testid="stMetricLabel"],
    [data-testid="stMetricLabel"] p,
    [data-testid="stMetricLabel"] div {{
        color: #94a3b8 !important;
        font-family: {FONT_STACK};
        font-size: 13px !important;
        font-weight: 700 !important;
    }}

    [data-testid="stMetricValue"],
    [data-testid="stMetricValue"] div {{
        color: #ffffff !important;
        font-family: {FONT_STACK};
        font-size: 28px !important;
        font-weight: 800 !important;
    }}

    .stButton > button,
    .stFormSubmitButton > button,
    [data-testid="stLinkButton"] > a,
    a[data-testid="stLinkButton"] {{
        background: linear-gradient(90deg, #0284c7 0%, #2563eb 100%) !important;
        color: #ffffff !important;
        border: 1px solid rgba(125, 211, 252, 0.55) !important;
        border-radius: 12px !important;
        font-family: {FONT_STACK};
        font-weight: 700 !important;
        font-size: 13.5px !important;
        min-height: 40px;
        box-shadow: 0 6px 18px rgba(2, 132, 199, 0.35);
    }}

    .stButton > button p,
    .stFormSubmitButton > button p,
    [data-testid="stLinkButton"] > a p,
    a[data-testid="stLinkButton"] p {{
        color: #ffffff !important;
        font-family: {FONT_STACK};
    }}

    .stButton > button:hover,
    .stFormSubmitButton > button:hover,
    [data-testid="stLinkButton"] > a:hover,
    a[data-testid="stLinkButton"]:hover {{
        background: linear-gradient(90deg, #0ea5e9 0%, #3b82f6 100%) !important;
        border-color: #ffffff !important;
        color: #ffffff !important;
    }}

    /* Защита иконок Material от перезаписи шрифта */
    [data-testid="stIconMaterial"],
    [data-testid="stSidebarCollapseButton"] span,
    [data-testid="collapsedControl"] span,
    .material-symbols-rounded,
    .material-symbols-outlined,
    .material-icons {{
        font-family: "Material Symbols Rounded", "Material Symbols Outlined", "Material Icons" !important;
        font-variant-ligatures: normal !important;
    }}

    [data-testid="collapsedControl"],
    [data-testid="stSidebarCollapseButton"] button {{
        background: rgba(15, 28, 56, 0.92) !important;
        border: 1px solid rgba(56, 189, 248, 0.35) !important;
        border-radius: 10px !important;
        color: #7dd3fc !important;
    }}

    hr {{
        border-color: rgba(56, 189, 248, 0.18) !important;
    }}

    footer, #MainMenu {{
        visibility: hidden;
    }}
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
        )

        rev_cols = [row[1] for row in conn.execute("PRAGMA table_info(reviews)").fetchall()]
        if rev_cols and "source" not in rev_cols:
            conn.execute("ALTER TABLE reviews ADD COLUMN source TEXT DEFAULT 'Вручную'")

        hist_cols = [row[1] for row in conn.execute("PRAGMA table_info(history)").fetchall()]
        if hist_cols and ("old_rating" not in hist_cols or "new_rating" not in hist_cols):
            conn.execute("DROP TABLE history")

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                branch TEXT,
                old_rating REAL,
                new_rating REAL,
                date TEXT
            )
            """
        )

        count = conn.execute("SELECT COUNT(*) FROM history").fetchone()[0]
        if count == 0:
            seed = [
                ("Улица Гоголя, 64", 4.1, 4.2, "01.12.2026"),
                ("Проспект Нуркена Абдирова, 19", 4.9, 5.0, "02.12.2026"),
                ("Улица Ерубаева, 27", 4.3, 4.2, "02.12.2026"),
                ("9-й микрорайон, 1/5", 4.1, 4.2, "03.12.2026"),
                ("Проспект Республики, 8", 3.3, 3.2, "04.12.2026"),
            ]
            conn.executemany(
                "INSERT INTO history (branch, old_rating, new_rating, date) VALUES (?, ?, ?, ?)",
                seed,
            )


@st.cache_data(ttl=300)
def load_db_reviews(refresh_token: int = 0) -> pd.DataFrame:
    try:
        with connect_db() as conn:
            return pd.read_sql_query("SELECT * FROM reviews ORDER BY id DESC", conn)
    except Exception:
        return pd.DataFrame(columns=["id", "branch", "rating", "comment", "source", "created_at"])


@st.cache_data(ttl=300)
def load_daily_json_reviews(refresh_token: int = 0) -> pd.DataFrame:
    if not DAILY_REVIEWS_PATH.exists():
        return pd.DataFrame(columns=["id", "branch", "rating", "comment", "source", "created_at"])
    try:
        raw = json.loads(DAILY_REVIEWS_PATH.read_text(encoding="utf-8"))
        if not isinstance(raw, list) or not raw:
            return pd.DataFrame(columns=["id", "branch", "rating", "comment", "source", "created_at"])
        df = pd.DataFrame(raw)
        for col in ["id", "branch", "rating", "comment", "source", "created_at"]:
            if col not in df.columns:
                df[col] = "2ГИС" if col == "source" else ""
        df["source"] = df["source"].replace("", "2ГИС")
        return df
    except Exception:
        return pd.DataFrame(columns=["id", "branch", "rating", "comment", "source", "created_at"])


def get_2gis_daily_history(refresh_token: int = 0) -> pd.DataFrame:
    json_df = load_daily_json_reviews(refresh_token)
    db_df = load_db_reviews(refresh_token)
    if not db_df.empty and "source" in db_df.columns:
        db_2gis = db_df[db_df["source"].astype(str).str.contains("2гис|2gis", case=False, na=False)]
    else:
        db_2gis = pd.DataFrame(columns=["id", "branch", "rating", "comment", "source", "created_at"])

    merged = pd.concat([json_df, db_2gis], ignore_index=True)
    if merged.empty:
        return merged
    return merged.drop_duplicates(subset=["branch", "rating", "comment", "created_at"], keep="first")


def get_history() -> pd.DataFrame:
    try:
        with connect_db() as conn:
            return pd.read_sql_query("SELECT * FROM history ORDER BY id DESC", conn)
    except Exception:
        return pd.DataFrame(columns=["id", "branch", "old_rating", "new_rating", "date"])


def add_review(branch: str, rating: int, comment: str, source: str = "Вручную"):
    with connect_db() as conn:
        conn.execute(
            "INSERT INTO reviews (branch, rating, comment, source, created_at) VALUES (?, ?, ?, ?, ?)",
            (branch, int(rating), comment.strip(), source, datetime.now().strftime("%d.%m.%Y %H:%M")),
        )


def add_history_entry(branch: str, old_rating: float, new_rating: float, dt_str: str):
    with connect_db() as conn:
        conn.execute(
            "INSERT INTO history (branch, old_rating, new_rating, date) VALUES (?, ?, ?, ?)",
            (branch, float(old_rating), float(new_rating), dt_str.strip()),
        )


init_db()

if "daily_refresh_counter" not in st.session_state:
    st.session_state["daily_refresh_counter"] = 0

# Все 31 точка сети Volna (23 в Караганде + 8 в Темиртау)
BRANCHES_RAW = [
    ["Volna 4.9 273 оценки Улица Аманжолова, 45", "Улица Аманжолова, 45", "Центр", 4.9, 273],
    ["Volna 4.8 133 оценки Улица Ержанова, 41", "Улица Ержанова, 41", "Центр", 4.8, 133],
    ["Volna 4.9 251 оценка Улица Ермекова, 50", "Улица Ермекова, 50", "Центр", 4.9, 251],
    ["Volna 4.2 123 оценки 9-й микрорайон, 1/5", "9-й микрорайон, 1/5", "Темиртау", 4.2, 123],
    ["Volna 4.2 206 оценок Улица Ерубаева, 27", "Улица Ерубаева, 27", "Центр", 4.2, 206],
    ["Volna 5.0 177 оценок Проспект Нуркена Абдирова, 19", "Проспект Нуркена Абдирова, 19", "Центр", 5.0, 177],
    ["Volna 4.2 142 оценки 2+1, улица Металлистов, 36а", "2+1, улица Металлистов, 36а", "Пришахтинск", 4.2, 142],
    ["Volna 4.4 56 оценок Улица Букетова, 60/2", "Улица Букетова, 60/2", "Юго-Восток", 4.4, 56],
    ["Volna 4.4 117 оценок 23-й микрорайон, 13", "23-й микрорайон, 13", "Пришахтинск", 4.4, 117],
    ["Volna 4.5 197 оценок Проспект Шахтёров, 74", "Проспект Шахтёров, 74", "Юго-Восток", 4.5, 197],
    ["Volna 4.2 222 оценки Улица Гоголя, 64", "Улица Гоголя, 64", "Центр", 4.2, 222],
    ["Volna 4.2 84 оценки Улица Новогородская, 1", "Улица Новогородская, 1", "Майкудук", 4.2, 84],
    ["Volna 4.9 151 оценка Улица Ермекова, 37", "Улица Ермекова, 37", "Центр", 4.9, 151],
    ["Volna 3.8 61 оценка 8-й микрорайон, ст126/8", "8-й микрорайон, ст126/8", "Темиртау", 3.8, 61],
    ["Volna 5.0 7 оценок Улица Абая, 153", "Улица Абая, 153", "Темиртау", 5.0, 7],
    ["Volna 4.8 216 оценок Улица Муканова, 34", "Улица Муканова, 34", "Юго-Восток", 4.8, 216],
    ["Volna 3.3 73 оценки Проспект Металлургов, 25", "Проспект Металлургов, 25", "Темиртау", 3.3, 73],
    ["Volna 4.7 243 оценки БЦ Office 33, проспект Строителей, 33", "БЦ Office 33, пр. Строителей, 33", "Юго-Восток", 4.7, 243],
    ["Volna 4.9 219 оценок Микрорайон Степной-3, ст2/5", "Микрорайон Степной-3, ст2/5", "Юго-Восток", 4.9, 219],
    ["Volna 4.0 53 оценки Бауыржана Момышулы проспект, 29а", "Бауыржана Момышулы проспект, 29а", "Темиртау", 4.0, 53],
    ["Volna 4.6 99 оценок Микрорайон 3а, 4а", "Микрорайон 3а, 4а", "Темиртау", 4.6, 99],
    ["Volna 4.8 171 оценка Проспект Шахтёров, 52а", "Проспект Шахтёров, 52а", "Юго-Восток", 4.8, 171],
    ["Volna 3.2 59 оценок Проспект Республики, 8", "Проспект Республики, 8", "Темиртау", 3.2, 59],
    ["Volna 4.0 43 оценки 4а квартал, 6", "4а квартал, 6", "Темиртау", 4.0, 43],
    ["Volna 4.8 162 оценки 19-й микрорайон, 48/4", "19-й микрорайон, 48/4", "Майкудук", 4.8, 162],
    ["Volna 4.3 137 оценок Микрорайон Голубые пруды, 7/5", "Микрорайон Голубые пруды, 7/5", "Майкудук", 4.3, 137],
    ["Volna 4.9 221 оценка 17-й микрорайон, 43", "17-й микрорайон, 43", "Майкудук", 4.9, 221],
    ["Volna 4.0 86 оценок Микрорайон Гульдер-1, ст3/1", "Микрорайон Гульдер-1, ст3/1", "Юго-Восток", 4.0, 86],
    ["Volna 4.2 120 оценок 14-й микрорайон, 3/3", "14-й микрорайон, 3/3", "Майкудук", 4.2, 120],
    ["Volna 4.2 98 оценок Улица Жекибаева, 144Б", "Улица Жекибаева, 144Б", "Сортировка", 4.2, 98],
    ["Volna 5.0 3 оценки Улица Молокова, 104/2 (Офис)", "Улица Молокова, 104/2 (Офис)", "Юго-Восток", 5.0, 3],
]

branches = pd.DataFrame(
    BRANCHES_RAW,
    columns=["Филиал", "Адрес", "Район", "Рейтинг", "Отзывы"],
)


def make_2gis_url(address: str, zone: str) -> str:
    city = "temirtau" if zone == "Темиртау" else "karaganda"
    clean_addr = address.replace(" (Офис)", "")
    query = quote(f"Volna {clean_addr}")
    return f"https://2gis.kz/{city}/search/{query}"


branches["2ГИС"] = [
    make_2gis_url(addr, zone) for addr, zone in zip(branches["Адрес"], branches["Район"])
]


def rating_badge(val: float) -> str:
    if val >= 4.7:
        return f'<span class="badge badge-good">★ {val:.1f}</span>'
    if val >= 4.2:
        return f'<span class="badge badge-warn">★ {val:.1f}</span>'
    return f'<span class="badge badge-bad">★ {val:.1f}</span>'


def delta_badge(diff: float) -> str:
    if diff > 0:
        return f'<span class="badge badge-good">▲ +{diff:.1f}</span>'
    if diff < 0:
        return f'<span class="badge badge-bad">▼ {diff:.1f}</span>'
    return '<span class="badge badge-zone">0.0</span>'


def gis_link_html(url: str) -> str:
    safe_url = html.escape(url, quote=True)
    return f'<a class="gis-link" href="{safe_url}" target="_blank" rel="noopener noreferrer">🗺️ В 2ГИС</a>'


def render_html_table(thead_html: str, rows_html: list[str], height: int = 380):
    full_html = (
        f"<!DOCTYPE html><html><head>{TABLE_CSS}</head><body>"
        f'<div class="volna-table-wrap"><div class="volna-table-scroll" style="max-height:{height - 16}px;">'
        f'<table class="volna-table"><thead>{thead_html}</thead><tbody>{"".join(rows_html)}</tbody></table>'
        f"</div></div></body></html>"
    )
    components.html(full_html, height=height, scrolling=False)


def render_branches_table(df: pd.DataFrame, max_reviews: int = 280, height: int = 440, show_gis: bool = True):
    rows_html = []
    for idx, (_, r) in enumerate(df.iterrows(), start=1):
        addr = html.escape(str(r["Адрес"]))
        zone = html.escape(str(r["Район"]))
        rt = float(r["Рейтинг"])
        rev = int(r["Отзывы"])
        pct = min(100, int(rev / max(max_reviews, 1) * 100))
        gis_cell = f"<td>{gis_link_html(make_2gis_url(str(r['Адрес']), str(r['Район'])))}</td>" if show_gis else ""
        rows_html.append(
            f"<tr>"
            f'<td class="cell-num" style="color:#94a3b8; width:38px;">{idx}</td>'
            f'<td class="cell-main">{addr}</td>'
            f'<td><span class="badge badge-zone">{zone}</span></td>'
            f"<td>{rating_badge(rt)}</td>"
            f'<td class="cell-num"><div class="bar-track"><div class="bar-fill" style="width:{pct}%;"></div></div>{rev}</td>'
            f"{gis_cell}"
            f"</tr>"
        )
    gis_th = "<th>Карта</th>" if show_gis else ""
    render_html_table(
        f"<tr><th>#</th><th>Адрес филиала</th><th>Район / город</th><th>Рейтинг</th><th>Оценок</th>{gis_th}</tr>",
        rows_html,
        height=height,
    )


def render_zones_table(df: pd.DataFrame, height: int = 365):
    rows_html = []
    for _, r in df.iterrows():
        zone = html.escape(str(r["Район"]))
        pts = int(r["Точек"])
        avg_rt = float(r["Ср_оценка"])
        revs = int(r["Оценок"])
        rows_html.append(
            f"<tr>"
            f'<td class="cell-main">{zone}</td>'
            f'<td class="cell-num">{pts}</td>'
            f"<td>{rating_badge(avg_rt)}</td>"
            f'<td class="cell-num">{revs:,}</td>'
            f"</tr>"
        )
    render_html_table(
        "<tr><th>Локация</th><th>Точек</th><th>Ср. рейтинг</th><th>Оценок</th></tr>",
        rows_html,
        height=height,
    )


def render_history_table(df: pd.DataFrame, height: int = 365):
    rows_html = []
    for _, r in df.iterrows():
        br = html.escape(str(r["branch"]))
        old_r = float(r["old_rating"])
        new_r = float(r["new_rating"])
        diff = round(new_r - old_r, 2)
        dt = html.escape(str(r["date"]))
        rows_html.append(
            f"<tr>"
            f'<td class="cell-main">{br}</td>'
            f'<td class="cell-num" style="color:#cbd5e1;">{old_r:.1f}</td>'
            f"<td>{rating_badge(new_r)}</td>"
            f"<td>{delta_badge(diff)}</td>"
            f'<td style="color:#cbd5e1; font-size:12.5px; white-space:nowrap;">{dt}</td>'
            f"</tr>"
        )
    render_html_table(
        "<tr><th>Филиал</th><th>Было</th><th>Стало</th><th>Сдвиг</th><th>Дата</th></tr>",
        rows_html,
        height=height,
    )


def render_2gis_history_table(df: pd.DataFrame, height: int = 440):
    rows_html = []
    for _, r in df.iterrows():
        br = html.escape(str(r.get("branch", "Без филиала")))
        cmt = html.escape(str(r.get("comment", "")))
        dt = html.escape(str(r.get("created_at", "")))
        try:
            rt_val = float(r.get("rating", 5))
        except Exception:
            rt_val = 5.0
        rows_html.append(
            f"<tr>"
            f'<td class="cell-main">{br}</td>'
            f"<td>{rating_badge(rt_val)}</td>"
            f"<td>{cmt}</td>"
            f'<td style="color:#cbd5e1; font-size:12.5px; white-space:nowrap;">{dt}</td>'
            f"</tr>"
        )
    render_html_table(
        "<tr><th>Филиал</th><th>Оценка</th><th>Отзыв из 2ГИС</th><th>Дата</th></tr>",
        rows_html,
        height=height,
    )


def apply_dark_chart(fig, height=340, x_range=None, y_font_size=12):
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT_STACK, color="#e2e8f0"),
        margin=dict(l=12, r=42, t=16, b=24),
        coloraxis_showscale=False,
        xaxis=dict(
            range=x_range,
            gridcolor="rgba(148, 163, 184, 0.14)",
            zerolinecolor="rgba(148, 163, 184, 0.2)",
            tickfont=dict(color="#94a3b8"),
            title=None,
        ),
        yaxis=dict(
            gridcolor="rgba(148, 163, 184, 0.1)",
            tickfont=dict(color="#f1f5f9", size=y_font_size),
            title=None,
        ),
    )
    return fig


with st.sidebar:
    st.markdown(
        '<div class="brand-card">'
        '<div class="brand-title"><span class="brand-pulse"></span>VOLNA</div>'
        '<div style="font-size:12px; color:#94a3b8; margin-top:4px;">Мониторинг 31 филиала и рейтингов</div>'
        "</div>",
        unsafe_allow_html=True,
    )
    st.divider()
    page = st.radio(
        "Навигация",
        ["Главная", "Филиалы", "2ГИС", "Аналитика", "История", "Отзывы"],
    )
    st.divider()
    st.link_button(
        "🗺️ 2ГИС • Караганда (23)",
        "https://2gis.kz/karaganda/search/Volna",
        use_container_width=True,
    )
    st.link_button(
        "🗺️ 2ГИС • Темиртау (8)",
        "https://2gis.kz/temirtau/search/Volna",
        use_container_width=True,
    )
    st.divider()
    st.caption("Караганда (23) • Темиртау (8)")


if page == "Главная":
    left_h, right_f = st.columns([3.2, 1])
    with left_h:
        st.title("VOLNA ANALYTICS")
        st.caption("Мониторинг всех 31 точки, рейтингов и отзывов • Караганда и Темиртау")
    with right_f:
        selected_zone = st.selectbox(
            "Район / город",
            ["Все локации (31)"] + sorted(branches["Район"].unique().tolist()),
        )

    df_view = (
        branches
        if selected_zone == "Все локации (31)"
        else branches[branches["Район"] == selected_zone]
    )

    total_pts = len(df_view)
    avg_rt = df_view["Рейтинг"].mean() if total_pts else 0.0
    total_rev = int(df_view["Отзывы"].sum()) if total_pts else 0
    high_pts = int((df_view["Рейтинг"] >= 4.7).sum()) if total_pts else 0
    high_pct = (high_pts / total_pts * 100) if total_pts else 0.0

    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(
        f'<div class="kpi-card">'
        f'<div class="kpi-top"><span class="kpi-label">Всего точек</span><span class="kpi-pill">{html.escape(selected_zone)}</span></div>'
        f'<div class="kpi-val">{total_pts}</div>'
        f'<div class="kpi-sub">Активных локаций в выборке</div>'
        f"</div>",
        unsafe_allow_html=True,
    )
    k2.markdown(
        f'<div class="kpi-card">'
        f'<div class="kpi-top"><span class="kpi-label">Средний рейтинг</span><span class="kpi-pill">MAX 5.0</span></div>'
        f'<div class="kpi-val">{avg_rt:.2f}</div>'
        f'<div class="kpi-sub">Средний балл по точкам</div>'
        f"</div>",
        unsafe_allow_html=True,
    )
    k3.markdown(
        f'<div class="kpi-card">'
        f'<div class="kpi-top"><span class="kpi-label">Всего оценок</span><span class="kpi-pill">2ГИС</span></div>'
        f'<div class="kpi-val">{total_rev:,}</div>'
        f'<div class="kpi-sub">Суммарно по выборке</div>'
        f"</div>",
        unsafe_allow_html=True,
    )
    k4.markdown(
        f'<div class="kpi-card">'
        f'<div class="kpi-top"><span class="kpi-label">Рейтинг ≥ 4.7</span><span class="kpi-pill">ТОП</span></div>'
        f'<div class="kpi-val">{high_pct:.1f}%</div>'
        f'<div class="kpi-sub">{high_pts} из {total_pts} точек</div>'
        f"</div>",
        unsafe_allow_html=True,
    )

    st.write("")

    mid_l, mid_r = st.columns([1.3, 1])
    with mid_l:
        st.subheader("Средний рейтинг по районам и городам")
        zone_stats = (
            branches.groupby("Район", as_index=False)
            .agg(Средний_рейтинг=("Рейтинг", "mean"), Оценок=("Отзывы", "sum"))
            .sort_values("Средний_рейтинг", ascending=True)
        )
        zone_stats["Средний_рейтинг"] = zone_stats["Средний_рейтинг"].round(2)

        fig_zone = px.bar(
            zone_stats,
            x="Средний_рейтинг",
            y="Район",
            orientation="h",
            color="Средний_рейтинг",
            color_continuous_scale=["#3b82f6", "#06b6d4", "#34d399"],
            text="Средний_рейтинг",
        )
        fig_zone.update_traces(
            textposition="outside",
            cliponaxis=False,
            textfont=dict(color="#f8fafc", size=12),
            marker_line_width=0,
            marker_cornerradius=6,
        )
        st.plotly_chart(apply_dark_chart(fig_zone, height=365, x_range=[0, 5.5]), use_container_width=True)

    with mid_r:
        st.subheader("Сводка по локациям")
        zone_table = (
            branches.groupby("Район", as_index=False)
            .agg(
                Точек=("Адрес", "count"),
                Ср_оценка=("Рейтинг", "mean"),
                Оценок=("Отзывы", "sum"),
            )
            .sort_values("Ср_оценка", ascending=False)
        )
        zone_table["Ср_оценка"] = zone_table["Ср_оценка"].round(2)
        render_zones_table(zone_table, height=365)

    st.write("")
    bot_l, bot_r = st.columns([1.2, 1])
    with bot_l:
        st.subheader("ТОП точек по рейтингу")
        top_df = df_view.sort_values(["Рейтинг", "Отзывы"], ascending=[False, False]).head(7)
        render_branches_table(top_df, max_reviews=int(branches["Отзывы"].max()), height=365, show_gis=True)

    with bot_r:
        st.subheader("Последние изменения рейтинга")
        hist = get_history()
        if hist.empty:
            st.info("Изменений пока нет.")
        else:
            render_history_table(hist.head(7), height=365)


elif page == "Филиалы":
    st.title("📍 Список филиалов (31 точка)")
    st.caption("Караганда (23) и Темиртау (8) • Быстрый переход в 2ГИС по каждому адресу")

    c1, c2 = st.columns([2, 1])
    with c1:
        search = st.text_input("Поиск по адресу или району", placeholder="Введите улицу, микрорайон или город...")
    with c2:
        zone_filter = st.selectbox(
            "Район / город",
            ["Все (31)"] + sorted(branches["Район"].unique().tolist()),
        )

    filtered = branches.copy()
    if zone_filter != "Все (31)":
        filtered = filtered[filtered["Район"] == zone_filter]
    if search.strip():
        filtered = filtered[
            filtered["Адрес"].str.contains(search, case=False, na=False)
            | filtered["Район"].str.contains(search, case=False, na=False)
            | filtered["Филиал"].str.contains(search, case=False, na=False)
        ]

    render_branches_table(filtered, max_reviews=int(branches["Отзывы"].max()), height=480, show_gis=True)

    st.divider()
    st.subheader("Карточка точки")
    options = branches["Адрес"].tolist()
    selected = st.selectbox("Выберите точку", options)
    row = branches[branches["Адрес"] == selected].iloc[0]

    st.markdown(
        f'<div class="glass-panel">'
        f'<div class="review-head"><div>'
        f'<div class="review-title">{html.escape(str(row["Адрес"]))}</div>'
        f'<div class="review-meta">{html.escape(str(row["Район"]))}</div>'
        f"</div>{rating_badge(float(row['Рейтинг']))}</div>"
        f"</div>",
        unsafe_allow_html=True,
    )

    m1, m2, m3 = st.columns(3)
    m1.metric("Рейтинг", f"{row['Рейтинг']:.1f} ★")
    m2.metric("Оценок", int(row["Отзывы"]))
    m3.metric("Район / город", str(row["Район"]))

    st.write("")
    gis_url = make_2gis_url(str(row["Адрес"]), str(row["Район"]))
    st.link_button("🗺️ Открыть этот адрес в 2ГИС", gis_url)


elif page == "2ГИС":
    st.title("🗺️ Быстрый переход в 2ГИС по районам и городам")
    st.caption("Все 31 точка сети Volna • Выберите район или город (Майкудук, Сортировка, Темиртау, Юго-Восток, Центр, Пришахтинск) и откройте нужный адрес")

    all_zones = sorted(branches["Район"].unique().tolist())
    g_col1, g_col2 = st.columns([1.4, 2.6])
    with g_col1:
        picked_zone = st.selectbox(
            "Выберите район или город",
            ["Все локации (31)"] + all_zones,
            key="gis_page_zone",
        )
    with g_col2:
        gis_filter_txt = st.text_input(
            "Фильтр по адресу внутри выбранной локации",
            placeholder="Например: Гоголя, микрорайон, Республики, Абая...",
            key="gis_page_search",
        )

    zone_df = (
        branches.copy()
        if picked_zone == "Все локации (31)"
        else branches[branches["Район"] == picked_zone].copy()
    )
    if gis_filter_txt.strip():
        zone_df = zone_df[
            zone_df["Адрес"].str.contains(gis_filter_txt, case=False, na=False)
            | zone_df["Район"].str.contains(gis_filter_txt, case=False, na=False)
        ]

    st.subheader(f"Адреса: {picked_zone} ({len(zone_df)})")
    if zone_df.empty:
        st.info("По этому фильтру точек не найдено.")
    else:
        for _, r in zone_df.iterrows():
            addr_esc = html.escape(str(r["Адрес"]))
            zone_esc = html.escape(str(r["Район"]))
            rt_val = float(r["Рейтинг"])
            rev_val = int(r["Отзывы"])
            url_esc = html.escape(make_2gis_url(str(r["Адрес"]), str(r["Район"])), quote=True)

            st.markdown(
                f'<div class="gis-card-item">'
                f"<div>"
                f'<div class="gis-card-addr">{addr_esc}</div>'
                f'<div class="gis-card-sub">'
                f'<span class="badge badge-zone">{zone_esc}</span> '
                f'<span style="margin-left:8px; color:#f8fafc; font-weight:700;">★ {rt_val:.1f}</span> '
                f'<span style="margin-left:8px; color:#cbd5e1;">• {rev_val} оценок</span>'
                f"</div>"
                f"</div>"
                f'<a class="gis-open-btn" href="{url_esc}" target="_blank" rel="noopener noreferrer">🗺️ Открыть в 2ГИС</a>'
                f"</div>",
                unsafe_allow_html=True,
            )


elif page == "Аналитика":
    st.title("📈 Аналитика по всем 31 точкам")
    st.caption("Детальное сравнение рейтингов и количества оценок по всей сети")

    st.subheader("Рейтинги по точкам (31)")
    fig = px.bar(
        branches.sort_values("Рейтинг", ascending=True),
        x="Рейтинг",
        y="Адрес",
        orientation="h",
        color="Рейтинг",
        color_continuous_scale=["#f43f5e", "#38bdf8", "#34d399"],
        text="Рейтинг",
    )
    fig.update_traces(
        textposition="outside",
        cliponaxis=False,
        textfont=dict(color="#f8fafc", size=11),
        marker_line_width=0,
        marker_cornerradius=5,
    )
    st.plotly_chart(apply_dark_chart(fig, height=920, x_range=[0, 5.5], y_font_size=11), use_container_width=True)

    st.write("")
    st.subheader("Количество оценок по точкам (31)")
    max_rev_val = int(branches["Отзывы"].max())
    fig2 = px.bar(
        branches.sort_values("Отзывы", ascending=True),
        x="Отзывы",
        y="Адрес",
        orientation="h",
        color="Отзывы",
        color_continuous_scale=["#6366f1", "#38bdf8", "#34d399"],
        text="Отзывы",
    )
    fig2.update_traces(
        textposition="outside",
        cliponaxis=False,
        textfont=dict(color="#f8fafc", size=11),
        marker_line_width=0,
        marker_cornerradius=5,
    )
    st.plotly_chart(
        apply_dark_chart(fig2, height=920, x_range=[0, int(max_rev_val * 1.15)], y_font_size=11),
        use_container_width=True,
    )


elif page == "История":
    h_top_l, h_top_r = st.columns([3, 1])
    with h_top_l:
        st.title("🕒 История")
        st.caption("Ежедневные отзывы из 2ГИС и история изменений рейтинга филиалов")
    with h_top_r:
        st.write("")
        if st.button("🔄 Обновить 2ГИС", use_container_width=True):
            st.session_state["daily_refresh_counter"] += 1
            load_db_reviews.clear()
            load_daily_json_reviews.clear()
            st.rerun()

    st.subheader("Ежедневные отзывы из 2ГИС")
    gis_history_df = get_2gis_daily_history(st.session_state["daily_refresh_counter"])

    f_col1, f_col2 = st.columns([2, 1])
    with f_col1:
        gis_branch_filter = st.selectbox(
            "Фильтр по филиалу",
            ["Все филиалы (31)"] + branches["Адрес"].tolist(),
            key="hist_gis_branch",
        )
    with f_col2:
        gis_date_search = st.text_input(
            "Поиск по дате или тексту",
            placeholder="Например: 07.12.2026...",
            key="hist_gis_search",
        )

    if gis_history_df.empty:
        st.info("Новых отзывов из 2ГИС пока нет. Когда обновится daily_reviews.json или появятся записи с источником 2ГИС — они автоматически отобразятся здесь.")
    else:
        view_gis = gis_history_df.copy()
        if gis_branch_filter != "Все филиалы (31)":
            view_gis = view_gis[view_gis["branch"].astype(str) == gis_branch_filter]
        if gis_date_search.strip():
            mask = (
                view_gis["created_at"].astype(str).str.contains(gis_date_search, case=False, na=False)
                | view_gis["comment"].astype(str).str.contains(gis_date_search, case=False, na=False)
                | view_gis["branch"].astype(str).str.contains(gis_date_search, case=False, na=False)
            )
            view_gis = view_gis[mask]

        if view_gis.empty:
            st.info("По выбранному фильтру отзывов из 2ГИС не найдено.")
        else:
            render_2gis_history_table(view_gis, height=400)

    st.divider()
    st.subheader("Изменения рейтинга точек")

    with st.expander("➕ Записать изменение рейтинга"):
        with st.form("history_form", clear_on_submit=True):
            h_col1, h_col2, h_col3, h_col4 = st.columns([2.2, 1, 1, 1.2])
            with h_col1:
                h_branch = st.selectbox("Филиал", branches["Адрес"].tolist())
            with h_col2:
                old_r = st.number_input("Было", min_value=1.0, max_value=5.0, value=4.2, step=0.1)
            with h_col3:
                new_r = st.number_input("Стало", min_value=1.0, max_value=5.0, value=4.3, step=0.1)
            with h_col4:
                h_date = st.text_input("Дата", value=datetime.now().strftime("%d.%m.%Y"))
            submitted_h = st.form_submit_button("Сохранить запись")
            if submitted_h:
                add_history_entry(h_branch, old_r, new_r, h_date)
                st.success("Запись добавлена в историю.")
                st.rerun()

    hist_df = get_history()
    if hist_df.empty:
        st.info("Записей об изменении рейтинга пока нет.")
    else:
        render_history_table(hist_df, height=360)


elif page == "Отзывы":
    st.title("💬 Отзывы и заметки")
    st.caption("Ручные заметки и ежедневные данные из daily_reviews.json")

    _, top_btn_r = st.columns([3, 1])
    with top_btn_r:
        if st.button("🔄 Обновить данные", use_container_width=True):
            st.session_state["daily_refresh_counter"] += 1
            load_db_reviews.clear()
            load_daily_json_reviews.clear()
            st.rerun()

    with st.form("review_form", clear_on_submit=True):
        f_col1, f_col2 = st.columns([2.5, 1])
        with f_col1:
            r_branch = st.selectbox("Филиал", branches["Адрес"].tolist())
        with f_col2:
            r_rating = st.slider("Оценка", min_value=1, max_value=5, value=5)
        r_comment = st.text_area("Комментарий / заметка", placeholder="Напишите отзыв или наблюдение по точке...")
        submitted = st.form_submit_button("Добавить отзыв")
        if submitted:
            if r_comment.strip():
                add_review(r_branch, r_rating, r_comment, source="Вручную")
                load_db_reviews.clear()
                st.success("Отзыв сохранён.")
                st.rerun()
            else:
                st.warning("Введите текст комментария перед отправкой.")

    st.divider()

    db_rev = load_db_reviews(st.session_state["daily_refresh_counter"])
    json_rev = load_daily_json_reviews(st.session_state["daily_refresh_counter"])
    combined_rev = pd.concat([db_rev, json_rev], ignore_index=True)

    if combined_rev.empty:
        st.info("Отзывов пока нет.")
    else:
        for _, item in combined_rev.iterrows():
            br_name = html.escape(str(item.get("branch", "Без филиала")))
            src_name = html.escape(str(item.get("source", "Вручную")))
            dt_name = html.escape(str(item.get("created_at", "")))
            cmt_text = html.escape(str(item.get("comment", ""))).replace("\n", "<br>")
            try:
                rt_val = float(item.get("rating", 5))
            except Exception:
                rt_val = 5.0

            st.markdown(
                f'<div class="glass-panel">'
                f'<div class="review-head">'
                f'<div><span class="review-title">{br_name}</span> '
                f'<span class="badge badge-zone" style="margin-left:8px;">{src_name}</span></div>'
                f'<div>{rating_badge(rt_val)} <span class="review-meta" style="margin-left:8px;">{dt_name}</span></div>'
                f"</div>"
                f'<p class="review-body">{cmt_text}</p>'
                f"</div>",
                unsafe_allow_html=True,
            )
