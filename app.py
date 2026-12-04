import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
from datetime import datetime
from pathlib import Path

# =========================
# НАСТРОЙКИ
# =========================

st.set_page_config(
    page_title="Volna Monitor",
    page_icon="📊",
    layout="wide"
)

DB = Path(__file__).parent / "reviews.db"


# ==========================================
# ДИЗАЙН VOLNA ANALYTICS — ОБНОВЛЁННЫЙ
# ==========================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');

:root {
    --navy: #07152e;
    --navy-light: #102b55;
    --blue: #1769e0;
    --blue-light: #e8f1ff;
    --text: #142744;
    --muted: #536783;
    --border: #d9e4f2;
    --white: #ffffff;
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif !important;
}

.stApp {
    background: #edf3fb;
    color: var(--text);
}

.block-container {
    max-width: 1650px;
    padding-top: 1.8rem;
    padding-bottom: 3rem;
}

h1 {
    color: #0a1c3b !important;
    font-size: 32px !important;
    font-weight: 900 !important;
    letter-spacing: -0.7px;
    margin-bottom: 0.2rem !important;
}

h2 {
    color: #102b55 !important;
    font-size: 24px !important;
    font-weight: 800 !important;
}

h3 {
    color: #153765 !important;
    font-size: 19px !important;
    font-weight: 800 !important;
}

p, label, .stMarkdown {
    color: #263d5d;
    font-size: 15px;
    font-weight: 500;
}

small {
    color: #536783 !important;
}

/* БОКОВАЯ ПАНЕЛЬ */

section[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #06142c 0%,
        #0b2144 55%,
        #123568 100%
    );
    border-right: 1px solid #1d3d69;
}

section[data-testid="stSidebar"] * {
    color: #ffffff !important;
}

section[data-testid="stSidebar"] [data-testid="stRadio"] label {
    background: transparent;
    border-radius: 9px;
    padding: 9px 12px;
    font-size: 15px;
    font-weight: 600;
}

section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: #183b70;
}

/* КАРТОЧКИ ПОКАЗАТЕЛЕЙ */

.kpi-card {
    background: #ffffff;
    border: 1px solid #dce7f5;
    border-top: 4px solid #1769e0;
    border-radius: 15px;
    padding: 18px 20px;
    box-shadow: 0 5px 18px rgba(12, 39, 78, 0.06);
}

.kpi-label {
    font-size: 13px;
    color: #536783;
    font-weight: 700;
}

.kpi-val {
    font-size: 29px;
    font-weight: 900;
    color: #0b2852;
    margin-top: 6px;
}

.kpi-sub {
    font-size: 12px;
    color: #1769e0;
    font-weight: 700;
    margin-top: 4px;
}

/* КНОПКИ */

.stButton button,
.stFormSubmitButton button {
    background: #1769e0;
    color: white !important;
    border: none;
    border-radius: 10px;
    font-size: 15px;
    font-weight: 800;
    min-height: 42px;
}

.stButton button:hover,
.stFormSubmitButton button:hover {
    background: #0b4fb5;
    color: white !important;
}

/* ТАБЛИЦЫ */

div[data-testid="stDataFrame"] {
    background: white;
    border: 1px solid #d5e1f0;
    border-radius: 12px;
    overflow: hidden;
}

div[data-testid="stDataFrame"] * {
    font-family: 'Inter', sans-serif !important;
    font-size: 14px !important;
}

/* ПОЛЯ ВВОДА */

.stTextInput input,
.stTextArea textarea,
.stNumberInput input {
    background: white !important;
    color: #142744 !important;
    border: 1px solid #cbd9eb !important;
    border-radius: 9px !important;
    font-size: 15px !important;
}

.stSelectbox div[data-baseweb="select"] > div {
    background: white;
    border-color: #cbd9eb;
    color: #142744;
    border-radius: 9px;
}

div[data-testid="stPlotlyChart"] {
    background: white;
    border: 1px solid #dce7f5;
    border-radius: 14px;
    padding: 8px;
    box-shadow: 0 3px 12px rgba(12, 39, 78, 0.05);
}

hr {
    border-color: #d7e2f0 !important;
}

footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)


# =========================
# БАЗА ДАННЫХ
# =========================

    with connect_db() as conn:
        def init_db():
        conn.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            branch TEXT,
            rating INTEGER,
            comment TEXT,
            created_at TEXT
        )
        """)

        cols = [row[1] for row in conn.execute("PRAGMA table_info(history)").fetchall()]
        if cols and ("old_rating" not in cols or "new_rating" not in cols):
            conn.execute("DROP TABLE history")

        conn.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            branch TEXT,
            old_rating REAL,
            new_rating REAL,
            date TEXT
        )
        """)

        cur = conn.execute("SELECT COUNT(*) FROM history")
        if cur.fetchone()[0] == 0:
            seed_history = [
                ("Улица Гоголя, 64", 4.1, 4.2, "01.12.2026"),
                ("Проспект Нуркена Абдирова, 19", 4.9, 5.0, "02.12.2026"),
                ("Улица Ерубаева, 27", 4.3, 4.2, "02.12.2026"),
                ("9-й микрорайон, 1/5 (Темиртау)", 4.1, 4.2, "03.12.2026"),
                ("Проспект Республики, 8 (Темиртау)", 3.3, 3.2, "04.12.2026"),
            ]
            conn.executemany(
                "INSERT INTO history (branch, old_rating, new_rating, date) VALUES (?, ?, ?, ?)",
                seed_history
            )


# =========================
# ДАННЫЕ ФИЛИАЛОВ
# =========================

branches_data = [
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
    branches_data,
    columns=["Филиал", "Адрес", "Район", "Рейтинг", "Отзывы"]
)


def style_branches_df(df: pd.DataFrame):
    return df.style.map(
        lambda _: "color: #1769e0; font-weight: bold;",
        subset=["Филиал"]
    )


def get_reviews():
    with connect_db() as conn:
        return pd.read_sql_query(
            "SELECT * FROM reviews ORDER BY id DESC",
            conn
        )


def get_history():
    with connect_db() as conn:
        return pd.read_sql_query(
            "SELECT * FROM history ORDER BY id DESC",
            conn
        )


# =========================
# БОКОВОЕ МЕНЮ
# =========================

with st.sidebar:
    st.markdown("# 📊 VOLNA")
    st.caption("Мониторинг филиалов")

    st.divider()

    page = st.radio(
        "НАВИГАЦИЯ",
        [
            "Главная",
            "Филиалы",
            "Аналитика",
            "История",
            "Отзывы"
        ]
    )

    st.divider()
    st.caption("Караганда • Темиртау")


# =========================
# ГЛАВНАЯ (ОБНОВЛЁННАЯ СЕТКА)
# =========================

if page == "Главная":

    top_left, top_right = st.columns([3, 1])
    with top_left:
        st.title("VOLNA ANALYTICS")
        st.caption("Мониторинг точек и рейтингов • Караганда и Темиртау")
    with top_right:
        selected_zone = st.selectbox(
            "Район / город",
            ["Все локации"] + sorted(branches["Район"].unique().tolist())
        )

    df_view = (
        branches if selected_zone == "Все локации"
        else branches[branches["Район"] == selected_zone]
    )

    total_pts = len(df_view)
    avg_rt = df_view["Рейтинг"].mean() if total_pts else 0.0
    total_rev = int(df_view["Отзывы"].sum()) if total_pts else 0
    high_pts = int((df_view["Рейтинг"] >= 4.7).sum()) if total_pts else 0
    high_pct = (high_pts / total_pts * 100) if total_pts else 0.0

    # Верхний ряд: 4 KPI-карточки
    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(
        f'<div class="kpi-card"><div class="kpi-label">Всего точек</div><div class="kpi-val">{total_pts}</div><div class="kpi-sub">{selected_zone}</div></div>',
        unsafe_allow_html=True
    )
    k2.markdown(
        f'<div class="kpi-card"><div class="kpi-label">Средний рейтинг</div><div class="kpi-val">{avg_rt:.2f}</div><div class="kpi-sub">По шкале до 5.0</div></div>',
        unsafe_allow_html=True
    )
    k3.markdown(
        f'<div class="kpi-card"><div class="kpi-label">Всего оценок</div><div class="kpi-val">{total_rev}</div><div class="kpi-sub">Суммарно по выборке</div></div>',
        unsafe_allow_html=True
    )
    k4.markdown(
        f'<div class="kpi-card"><div class="kpi-label">Рейтинг ≥ 4.7</div><div class="kpi-val">{high_pct:.1f}%</div><div class="kpi-sub">{high_pts} из {total_pts} точек</div></div>',
        unsafe_allow_html=True
    )

    st.write("")

    # Средний ряд: график по районам + сводка по локациям
    mid_left, mid_right = st.columns([1.3, 1])

    with mid_left:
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
            color_continuous_scale="Blues",
            text="Средний_рейтинг"
        )
        fig_zone.update_traces(textposition="outside", cliponaxis=False)
        fig_zone.update_layout(
            xaxis_range=[0, 5.5],
            plot_bgcolor="white",
            paper_bgcolor="white",
            height=340,
            margin=dict(l=20, r=40, t=20, b=30),
            yaxis=dict(tickfont=dict(color="#1769e0", size=12))
        )
        st.plotly_chart(fig_zone, use_container_width=True)

    with mid_right:
        st.subheader("Разбивка по локациям")
        zone_table = (
            branches.groupby("Район", as_index=False)
            .agg(Точек=("Адрес", "count"), Ср_оценка=("Рейтинг", "mean"), Оценок=("Отзывы", "sum"))
        )
        zone_table["Ср_оценка"] = zone_table["Ср_оценка"].round(2)
        st.dataframe(zone_table, use_container_width=True, hide_index=True, height=340)

    # Нижний ряд: ТОП филиалов + Последние изменения
    bot_left, bot_right = st.columns([1.15, 1])

    with bot_left:
        st.subheader("ТОП точек по рейтингу")
        top_df = df_view.sort_values(["Рейтинг", "Отзывы"], ascending=[False, False]).head(6)
        st.dataframe(
            style_branches_df(top_df[["Филиал", "Район", "Рейтинг", "Отзывы"]]),
            use_container_width=True,
            hide_index=True
        )

    with bot_right:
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
                        "date": "Дата"
                    }
                ),
                use_container_width=True,
                hide_index=True
            )


# =========================
# ФИЛИАЛЫ
# =========================

elif page == "Филиалы":

    st.title("📍 Список филиалов")
    st.caption("Караганда и Темиртау")

    col_f1, col_f2 = st.columns([2, 1])
    with col_f1:
        search = st.text_input("Поиск по названию или адресу")
    with col_f2:
        zone_filter = st.selectbox("Район / город", ["Все"] + sorted(branches["Район"].unique().tolist()))

    filtered = branches.copy()
    if zone_filter != "Все":
        filtered = filtered[filtered["Район"] == zone_filter]
    if search.strip():
        filtered = filtered[
            filtered["Филиал"].str.contains(search, case=False, na=False)
            | filtered["Район"].str.contains(search, case=False, na=False)
        ]

    st.dataframe(
        style_branches_df(filtered[["Филиал", "Район", "Рейтинг", "Отзывы"]]),
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    options = branches["Филиал"].tolist()
    selected = st.selectbox("Карточка точки", options)
    row = branches[branches["Филиал"] == selected].iloc[0]

    a, b, c = st.columns(3)
    a.metric("Рейтинг", f"{row['Рейтинг']} ⭐")
    b.metric("Оценок", int(row["Отзывы"]))
    c.metric("Район / город", row["Район"])


# =========================
# АНАЛИТИКА
# =========================

elif page == "Аналитика":

    st.title("📈 Аналитика")

    st.subheader("Рейтинги по точкам")
    fig = px.bar(
        branches.sort_values("Рейтинг", ascending=True),
        x="Рейтинг",
        y="Адрес",
        orientation="h",
        color="Рейтинг",
        color_continuous_scale="Blues",
        text="Рейтинг"
    )
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_layout(
        xaxis_range=[0, 5.5],
        plot_bgcolor="white",
        paper_bgcolor="white",
        height=680,
        margin=dict(l=20, r=40, t=20, b=30),
        yaxis=dict(tickfont=dict(color="#1769e0", size=11))
    )
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Количество оценок по точкам")
    fig2 = px.bar(
        branches.sort_values("Отзывы", ascending=True),
        x="Отзывы",
        y="Адрес",
        orientation="h",
        color="Отзывы",
        color_continuous_scale="Blues",
        text="Отзывы"
    )
    fig2.update_traces(textposition="outside", cliponaxis=False)
    fig2.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        height=680,
        margin=dict(l=20, r=50, t=20, b=30),
        yaxis=dict(tickfont=dict(color="#1769e0", size=11))
    )
    st.plotly_chart(fig2, use_container_width=True)


# =========================
# ИСТОРИЯ
# =========================

elif page == "История":

    st.title("🕒 История изменений")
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
            title="Динамика рейтингов по записям"
        )
        st.plotly_chart(fig, use_container_width=True)


# =========================
# ОТЗЫВЫ
# =========================

elif page == "Отзывы":

    st.title("💬 Отзывы")
    st.subheader("Добавить отзыв")

    with st.form("review_form"):
        branch = st.selectbox("Филиал", branches["Филиал"].tolist())
        rating = st.slider("Оценка", 1, 5, 5)
        comment = st.text_area("Текст отзыва")
        submitted = st.form_submit_button("Сохранить отзыв")

        if submitted:
            if not comment.strip():
                st.warning("Напишите текст отзыва.")
            else:
                with connect_db() as conn:
                    conn.execute(
                        """
                        INSERT INTO reviews (branch, rating, comment, created_at)
                        VALUES (?, ?, ?, ?)
                        """,
                        (
                            branch,
                            rating,
                            comment.strip(),
                            datetime.now().strftime("%d.%m.%Y %H:%M")
                        )
                    )
                st.success("Отзыв сохранён!")
                st.rerun()

    st.divider()
    st.subheader("Все отзывы")
    reviews = get_reviews()

    if reviews.empty:
        st.info("Пока нет отзывов.")
    else:
        st.dataframe(reviews, use_container_width=True, hide_index=True)

st.divider()
st.caption("Volna Monitor • Версия с изменениями")
