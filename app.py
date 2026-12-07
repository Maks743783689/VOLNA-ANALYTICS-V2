import json
import sqlite3
from datetime import datetime
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Volna Monitor",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "reviews.db"
DAILY_REVIEWS_PATH = BASE_DIR / "daily_reviews.json"

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

    :root {
        --bg: #f4f7fb;
        --surface: #ffffff;
        --surface-alt: #f8faff;
        --border: #e2e8f0;
        --border-strong: #cbd5e1;
        --ink: #0f172a;
        --muted: #64748b;
        --accent: #2563eb;
        --accent-hover: #1d4ed8;
        --accent-soft: #eff6ff;
        --good: #059669;
        --good-bg: #ecfdf5;
        --warn: #d97706;
        --warn-bg: #fffbeb;
        --bad: #dc2626;
        --bad-bg: #fef2f2;
        --sidebar-bg: #0b1324;
        --sidebar-border: #1e293b;
    }

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
        color: var(--ink);
    }

    .stApp {
        background-color: var(--bg);
    }

    .block-container {
        max-width: 1560px;
        padding-top: 1.5rem;
        padding-bottom: 2.5rem;
    }

    /* Типографика */
    h1, h2, h3 {
        font-family: 'Plus Jakarta Sans', 'Inter', sans-serif !important;
        letter-spacing: -0.02em;
    }

    h1 {
        color: var(--ink) !important;
        font-size: 30px !important;
        font-weight: 800 !important;
        margin-bottom: 0.15rem !important;
    }

    h2 {
        color: var(--ink) !important;
        font-size: 20px !important;
        font-weight: 700 !important;
    }

    h3 {
        color: var(--ink) !important;
        font-size: 17px !important;
        font-weight: 700 !important;
    }

    /* Сайдбар */
    section[data-testid="stSidebar"] {
        background-color: var(--sidebar-bg);
        border-right: 1px solid var(--sidebar-border);
    }

    section[data-testid="stSidebar"] * {
        color: #e2e8f0 !important;
    }

    section[data-testid="stSidebar"] .stCaption {
        color: #94a3b8 !important;
    }

    .brand-box {
        padding: 4px 2px 12px 2px;
    }

    .brand-badge {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 20px;
        font-weight: 800;
        color: #ffffff !important;
        letter-spacing: -0.02em;
    }

    .brand-dot {
        width: 10px;
        height: 10px;
        border-radius: 999px;
        background: #3b82f6;
        box-shadow: 0 0 12px rgba(59, 130, 246, 0.8);
    }

    section[data-testid="stSidebar"] [data-testid="stRadio"] > label {
        font-size: 11px !important;
        font-weight: 700 !important;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: #94a3b8 !important;
        margin-bottom: 6px;
    }

    section[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] {
        gap: 4px;
    }

    section[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label {
        background: transparent !important;
        border: 1px solid transparent;
        border-radius: 10px !important;
        padding: 9px 12px !important;
        font-size: 14px !important;
        font-weight: 500 !important;
        color: #cbd5e1 !important;
        transition: all 0.15s ease;
    }

    section[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label:hover {
        background: rgba(255, 255, 255, 0.06) !important;
        color: #ffffff !important;
    }

    section[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] > label[data-checked="true"] {
        background: rgba(37, 99, 235, 0.22) !important;
        border-color: rgba(96, 165, 250, 0.45) !important;
        color: #ffffff !important;
        font-weight: 600 !important;
    }

    section[data-testid="stSidebar"] a[kind="secondary"] {
        background: rgba(255, 255, 255, 0.05) !important;
        border: 1px solid rgba(148, 163, 184, 0.25) !important;
        border-radius: 10px !important;
        color: #f8fafc !important;
        font-weight: 600 !important;
        transition: all 0.15s ease;
    }

    section[data-testid="stSidebar"] a[kind="secondary"]:hover {
        background: rgba(37, 99, 235, 0.28) !important;
        border-color: #60a5fa !important;
    }

    /* Заголовок страницы */
    .page-header {
        display: flex;
        flex-direction: column;
        gap: 2px;
        margin-bottom: 12px;
    }

    .page-sub {
        color: var(--muted);
        font-size: 14px;
    }

    /* KPI карточки */
    .kpi-card {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 18px 20px;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }

    .kpi-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(15, 23, 42, 0.06);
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
        letter-spacing: 0.05em;
        color: var(--muted);
    }

    .kpi-pill {
        font-size: 11px;
        font-weight: 700;
        padding: 3px 8px;
        border-radius: 999px;
        background: var(--accent-soft);
        color: var(--accent);
    }

    .kpi-val {
        font-family: 'Plus Jakarta Sans', 'Inter', sans-serif;
        font-size: 30px;
        font-weight: 800;
        color: var(--ink);
        line-height: 1.1;
    }

    .kpi-sub {
        font-size: 12.5px;
        color: var(--muted);
        margin-top: 6px;
    }

    /* Карточка точки */
    .branch-panel {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 20px 22px;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
    }

    /* Карточки отзывов */
    .review-card {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 14px;
        padding: 16px 18px;
        margin-bottom: 12px;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03);
    }

    .review-head {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        margin-bottom: 8px;
    }

    .review-title {
        font-weight: 700;
        font-size: 15px;
        color: var(--ink);
    }

    .review-meta {
        font-size: 12px;
        color: var(--muted);
    }

    .review-body {
        font-size: 14px;
        line-height: 1.55;
        color: #334155;
        margin: 0;
    }

    .badge {
        display: inline-block;
        padding: 3px 9px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 700;
    }

    .badge-good { background: var(--good-bg); color: var(--good); }
    .badge-warn { background: var(--warn-bg); color: var(--warn); }
    .badge-bad  { background: var(--bad-bg); color: var(--bad); }
    .badge-src  { background: #f1f5f9; color: #475569; font-weight: 600; }

    /* Кнопки */
    .stButton > button, .stFormSubmitButton > button {
        background-color: var(--accent) !important;
        color: #ffffff !important;
        border: 1px solid var(--accent) !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        font-size: 14px !important;
        padding: 0.45rem 1rem !important;
        min-height: 40px;
        transition: all 0.15s ease;
    }

    .stButton > button:hover, .stFormSubmitButton > button:hover {
        background-color: var(--accent-hover) !important;
        border-color: var(--accent-hover) !important;
    }

    /* Таблицы и графики */
    div[data-testid="stDataFrame"], div[data-testid="stPlotlyChart"] {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 8px;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
    }

    hr {
        border-color: var(--border) !important;
        margin: 1.25rem 0 !important;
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
                ("9-й микрорайон, 1/5 (Темиртау)", 4.1, 4.2, "03.12.2026"),
                ("Проспект Республики, 8 (Темиртау)", 3.3, 3.2, "04.12.2026"),
            ]
            conn.executemany(
                "INSERT INTO history (branch, old_rating, new_rating, date) VALUES (?, ?, ?, ?)",
                seed,
            )


@st.cache_data(ttl=86400)
def load_db_reviews(refresh_token: int = 0) -> pd.DataFrame:
    try:
        with connect_db() as conn:
            return pd.read_sql_query("SELECT * FROM reviews ORDER BY id DESC", conn)
    except Exception:
        return pd.DataFrame(columns=["id", "branch", "rating", "comment", "source", "created_at"])


@st.cache_data(ttl=86400)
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
        return df
    except Exception:
        return pd.DataFrame(columns=["id", "branch", "rating", "comment", "source", "created_at"])


def get_history():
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


init_db()

if "daily_refresh_counter" not in st.session_state:
    st.session_state["daily_refresh_counter"] = 0

BRANCHES_RAW = [
    ["Volna 4.8 216 оценок Улица Муканова, 34", "Улица Муканова, 34", "Юго-Восток", 4.8, 216],
    ["Volna 4.9 218 оценок Микрорайон Степной-3, ст2/5", "Микрорайон Степной-3, ст2/5", "Юго-Восток", 4.9, 218],
    ["Volna 4.7 242 оценки БЦ Office 33, проспект Строителей, 33", "БЦ Office 33, пр. Строителей, 33", "Юго-Восток", 4.7, 242],
    ["Volna 4.8 168 оценок Проспект Шахтёров, 52а", "Проспект Шахтёров, 52а", "Юго-Восток", 4.8, 168],
    ["Volna 4 86 оценок Микрорайон Гульдер-1, ст3/1", "Микрорайон Гульдер-1, ст3/1", "Юго-Восток", 4.0, 86],
    ["Volna 4.9 250 оценок Улица Ермекова, 50", "Улица Ермекова, 50", "Центр", 4.9, 250],
    ["Volna 4.2 222 оценки Улица Гоголя, 64", "Улица Гоголя, 64", "Центр", 4.2, 222],
    ["Volna 5 176 оценок Проспект Нуркена Абдирова, 19", "Проспект Нуркена Абдирова, 19", "Центр", 5.0, 176],
    ["Volna 4.9 150 оценок Улица Ермекова, 37", "Улица Ермекова, 37", "Центр", 4.9, 150],
    ["Volna 4.8 133 оценки Улица Ержанова, 41", "Улица Ержанова, 41", "Центр", 4.8, 133],
    ["Volna 4.2 206 оценок Улица Ерубаева, 27", "Улица Ерубаева, 27", "Центр", 4.2, 206],
    ["Volna 4.9 272 оценки Улица Аманжолова, 45", "Улица Аманжолова, 45", "Центр", 4.9, 272],
    ["Volna 4.3 137 оценок Микрорайон Голубые пруды, 7/5", "Микрорайон Голубые пруды, 7/5", "Майкудук", 4.3, 137],
    ["Volna 4.2 82 оценки Улица Новогородская, 1", "Улица Новогородская, 1", "Майкудук", 4.2, 82],
    ["Volna 4.8 161 оценка 19-й микрорайон, 48/4", "19-й микрорайон, 48/4", "Майкудук", 4.8, 161],
    ["Volna 4.9 219 оценок 17-й микрорайон, 43", "17-й микрорайон, 43", "Майкудук", 4.9, 219],
    ["Volna 4.2 120 оценок 14-й микрорайон, 3/3", "14-й микрорайон, 3/3", "Майкудук", 4.2, 120],
    ["Volna 4.2 142 оценки 2+1, улица Металлистов, 36а", "2+1, улица Металлистов, 36а", "Пришахтинск", 4.2, 142],
    ["Volna 4.4 118 оценок 23-й микрорайон, 13", "23-й микрорайон, 13", "Пришахтинск", 4.4, 118],
    ["Volna 4.2 98 оценок Улица Жекибаева, 144Б", "Улица Жекибаева, 144Б", "Сортировка", 4.2, 98],
    ["Volna 4.2 122 оценки 9-й микрорайон, 1/5", "9-й микрорайон, 1/5", "Темиртау", 4.2, 122],
    ["Volna 3.2 59 оценок Проспект Республики, 8", "Проспект Республики, 8", "Темиртау", 3.2, 59],
]

branches = pd.DataFrame(
    BRANCHES_RAW,
    columns=["Филиал", "Адрес", "Район", "Рейтинг", "Отзывы"],
)


def rating_badge(val: float) -> str:
    if val >= 4.7:
        return f'<span class="badge badge-good">★ {val:.1f}</span>'
    if val >= 4.2:
        return f'<span class="badge badge-warn">★ {val:.1f}</span>'
    return f'<span class="badge badge-bad">★ {val:.1f}</span>'


def apply_chart_theme(fig, height=340, x_range=None, y_font_size=12):
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color="#334155"),
        margin=dict(l=12, r=36, t=16, b=24),
        coloraxis_showscale=False,
        xaxis=dict(
            range=x_range,
            gridcolor="#eef2f6",
            zerolinecolor="#e2e8f0",
            title=None,
        ),
        yaxis=dict(
            gridcolor="#eef2f6",
            tickfont=dict(color="#0f172a", size=y_font_size, weight=600),
            title=None,
        ),
    )
    return fig


with st.sidebar:
    st.markdown(
        """
        <div class="brand-box">
            <div class="brand-badge"><span class="brand-dot"></span>VOLNA</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption("Мониторинг рейтингов и отзывов")
    st.divider()
    page = st.radio(
        "Разделы",
        ["Главная", "Филиалы", "Аналитика", "История", "Отзывы"],
    )
    st.divider()
    st.link_button(
        "2ГИС • Караганда",
        "https://2gis.kz/karaganda/search/Volna",
        use_container_width=True,
    )
    st.link_button(
        "2ГИС • Темиртау",
        "https://2gis.kz/temirtau/search/Volna",
        use_container_width=True,
    )
    st.divider()
    st.caption("Караганда • Темиртау")


if page == "Главная":
    left_h, right_f = st.columns([3.2, 1])
    with left_h:
        st.markdown(
            """
            <div class="page-header">
                <h1>Volna Analytics</h1>
                <div class="page-sub">Сводка по точкам, средним оценкам и динамике рейтингов</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with right_f:
        selected_zone = st.selectbox(
            "Район / город",
            ["Все локации"] + sorted(branches["Район"].unique().tolist()),
        )

    df_view = (
        branches
        if selected_zone == "Все локации"
        else branches[branches["Район"] == selected_zone]
    )

    total_pts = len(df_view)
    avg_rt = df_view["Рейтинг"].mean() if total_pts else 0.0
    total_rev = int(df_view["Отзывы"].sum()) if total_pts else 0
    high_pts = int((df_view["Рейтинг"] >= 4.7).sum()) if total_pts else 0
    high_pct = (high_pts / total_pts * 100) if total_pts else 0.0

    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-top"><span class="kpi-label">Всего точек</span><span class="kpi-pill">{selected_zone}</span></div>
            <div class="kpi-val">{total_pts}</div>
            <div class="kpi-sub">Активных локаций в выборке</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    k2.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-top"><span class="kpi-label">Средний рейтинг</span><span class="kpi-pill">MAX 5.0</span></div>
            <div class="kpi-val">{avg_rt:.2f}</div>
            <div class="kpi-sub">Среднее значение по точкам</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    k3.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-top"><span class="kpi-label">Всего оценок</span><span class="kpi-pill">2ГИС</span></div>
            <div class="kpi-val">{total_rev:,}</div>
            <div class="kpi-sub">Суммарное число отзывов</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    k4.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-top"><span class="kpi-label">Рейтинг ≥ 4.7</span><span class="kpi-pill">ТОП</span></div>
            <div class="kpi-val">{high_pct:.1f}%</div>
            <div class="kpi-sub">{high_pts} из {total_pts} точек с высоким баллом</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.write("")

    mid_l, mid_r = st.columns([1.35, 1])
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
            color_continuous_scale=["#93c5fd", "#2563eb", "#1e3a8a"],
            text="Средний_рейтинг",
        )
        fig_zone.update_traces(
            textposition="outside",
            cliponaxis=False,
            marker_line_width=0,
            marker_cornerradius=6,
        )
        st.plotly_chart(apply_chart_theme(fig_zone, height=340, x_range=[0, 5.4]), use_container_width=True)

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
        st.dataframe(zone_table, use_container_width=True, hide_index=True, height=340)

    bot_l, bot_r = st.columns([1.15, 1])
    with bot_l:
        st.subheader("Лидеры рейтинга")
        top_df = df_view.sort_values(["Рейтинг", "Отзывы"], ascending=[False, False]).head(6)
        st.dataframe(
            top_df[["Адрес", "Район", "Рейтинг", "Отзывы"]],
            use_container_width=True,
            hide_index=True,
        )

    with bot_r:
        st.subheader("Последние изменения рейтинга")
        hist = get_history()
        if hist.empty:
            st.info("Изменений пока нет.")
        else:
            hist_show = hist.copy()
            hist_show["Изменение"] = (hist_show["new_rating"] - hist_show["old_rating"]).round(2)
            st.dataframe(
                hist_show[["branch", "old_rating", "new_rating", "Изменение", "date"]].rename(
                    columns={
                        "branch": "Точка",
                        "old_rating": "Было",
                        "new_rating": "Стало",
                        "date": "Дата",
                    }
                ),
                use_container_width=True,
                hide_index=True,
            )


elif page == "Филиалы":
    st.markdown(
        """
        <div class="page-header">
            <h1>Филиалы</h1>
            <div class="page-sub">Поиск по точкам и детальная карточка каждого филиала</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2 = st.columns([2, 1])
    with c1:
        search = st.text_input("Поиск по адресу или району", placeholder="Например: Гоголя, Степной, Темиртау...")
    with c2:
        zone_filter = st.selectbox(
            "Район / город",
            ["Все"] + sorted(branches["Район"].unique().tolist()),
        )

    filtered = branches.copy()
    if zone_filter != "Все":
        filtered = filtered[filtered["Район"] == zone_filter]
    if search.strip():
        filtered = filtered[
            filtered["Адрес"].str.contains(search, case=False, na=False)
            | filtered["Район"].str.contains(search, case=False, na=False)
            | filtered["Филиал"].str.contains(search, case=False, na=False)
        ]

    st.dataframe(
        filtered[["Адрес", "Район", "Рейтинг", "Отзывы"]],
        use_container_width=True,
        hide_index=True,
    )

    st.divider()
    st.subheader("Карточка точки")
    options = branches["Адрес"].tolist()
    selected = st.selectbox("Выберите филиал", options, label_visibility="collapsed")
    row = branches[branches["Адрес"] == selected].iloc[0]

    st.markdown(
        f"""
        <div class="branch-panel">
            <div class="review-head">
                <div>
                    <div class="review-title">{row['Адрес']}</div>
                    <div class="review-meta">{row['Район']}</div>
                </div>
                {rating_badge(float(row['Рейтинг']))}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.write("")

    m1, m2, m3 = st.columns(3)
    m1.metric("Рейтинг", f"{row['Рейтинг']:.1f} / 5.0")
    m2.metric("Оценок", f"{int(row['Отзывы']):,}")
    m3.metric("Район / город", row["Район"])

    st.write("")
    gis_url = (
        "https://2gis.kz/temirtau/search/Volna"
        if row["Район"] == "Темиртау"
        else "https://2gis.kz/karaganda/search/Volna"
    )
    st.link_button("Открыть в 2ГИС", gis_url)


elif page == "Аналитика":
    st.markdown(
        """
        <div class="page-header">
            <h1>Аналитика</h1>
            <div class="page-sub">Сравнение всех филиалов по рейтингу и количеству оценок</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.subheader("Рейтинги по точкам")
    fig = px.bar(
        branches.sort_values("Рейтинг", ascending=True),
        x="Рейтинг",
        y="Адрес",
        orientation="h",
        color="Рейтинг",
        color_continuous_scale=["#93c5fd", "#2563eb", "#1e3a8a"],
        text="Рейтинг",
    )
    fig.update_traces(
        textposition="outside",
        cliponaxis=False,
        marker_line_width=0,
        marker_cornerradius=5,
    )
    st.plotly_chart(
        apply_chart_theme(fig, height=660, x_range=[0, 5.4], y_font_size=11.5),
        use_container_width=True,
    )

    st.subheader("Количество оценок по точкам")
    fig2 = px.bar(
        branches.sort_values("Отзывы", ascending=True),
        x="Отзывы",
        y="Адрес",
        orientation="h",
        color="Отзывы",
        color_continuous_scale=["#bfdbfe", "#3b82f6", "#1d4ed8"],
        text="Отзывы",
    )
    fig2.update_traces(
        textposition="outside",
        cliponaxis=False,
        marker_line_width=0,
        marker_cornerradius=5,
    )
    st.plotly_chart(
        apply_chart_theme(fig2, height=660, y_font_size=11.5),
        use_container_width=True,
    )


elif page == "История":
    st.markdown(
        """
        <div class="page-header">
            <h1>История изменений</h1>
            <div class="page-sub">Журнал изменений рейтингов по точкам</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    history = get_history()

    if history.empty:
        st.info("История пока пустая.")
    else:
        st.dataframe(history, use_container_width=True, hide_index=True)
        fig = px.line(
            history,
            x="date",
            y="new_rating",
            color="branch",
            markers=True,
            title="Динамика рейтингов по записям",
        )
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter, sans-serif", color="#334155"),
            height=400,
        )
        st.plotly_chart(fig, use_container_width=True)


elif page == "Отзывы":
    st.markdown(
        """
        <div class="page-header">
            <h1>Отзывы</h1>
            <div class="page-sub">Ежедневная лента и ручное добавление отзывов</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_top1, col_top2 = st.columns([3, 1])
    with col_top1:
        filter_branch = st.selectbox(
            "Фильтр по филиалу",
            ["Все филиалы"] + branches["Адрес"].tolist(),
        )
    with col_top2:
        st.write("")
        if st.button("Обновить ленту", use_container_width=True):
            st.session_state["daily_refresh_counter"] += 1
            load_daily_json_reviews.clear()
            load_db_reviews.clear()
            st.rerun()

    token = st.session_state["daily_refresh_counter"]
    json_reviews = load_daily_json_reviews(token)
    db_reviews = load_db_reviews(token)
    reviews = pd.concat([json_reviews, db_reviews], ignore_index=True)

    if filter_branch != "Все филиалы" and not reviews.empty:
        reviews = reviews[reviews["branch"].astype(str).str.contains(filter_branch, case=False, na=False)]

    st.subheader("Свежие отзывы")
    if reviews.empty:
        st.info("Отзывов пока нет. Добавьте отзыв ниже или обновите daily_reviews.json.")
    else:
        for _, r in reviews.iterrows():
            raw_rating = r.get("rating", 0)
            try:
                rating_val = float(raw_rating)
            except Exception:
                rating_val = 0.0
            src = r.get("source", "2ГИС") or "2ГИС"
            dt = r.get("created_at", "") or ""
            st.markdown(
                f"""
                <div class="review-card">
                    <div class="review-head">
                        <div class="review-title">{r['branch']}</div>
                        <div>
                            {rating_badge(rating_val)}
                            <span class="badge badge-src">{src}</span>
                        </div>
                    </div>
                    <div class="review-meta">{dt}</div>
                    <p class="review-body" style="margin-top: 8px;">{r['comment']}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.divider()
    st.subheader("Добавить отзыв")

    with st.form("review_form", clear_on_submit=True):
        branch = st.selectbox("Филиал", branches["Адрес"].tolist())
        rating = st.slider("Оценка", 1, 5, 5)
        source = st.selectbox("Источник", ["2ГИС", "Вручную"])
        comment = st.text_area("Текст отзыва", placeholder="Напишите комментарий клиента...")
        submitted = st.form_submit_button("Сохранить отзыв")

        if submitted:
            if not comment.strip():
                st.warning("Напишите текст отзыва.")
            else:
                add_review(branch, rating, comment, source=source)
                load_db_reviews.clear()
                st.success("Отзыв сохранён!")
                st.rerun()

st.divider()
st.caption("Volna Monitor")
