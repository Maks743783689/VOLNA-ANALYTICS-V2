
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
    page_title="Review Monitor",
    page_icon="📊",
    layout="wide"
)

DB = Path(__file__).parent / "reviews.db"


# ==========================================
# ДИЗАЙН VOLNA ANALYTICS — DARK BLUE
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
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* ЗАГОЛОВКИ И ТЕКСТ */

h1 {
    color: #0a1c3b !important;
    font-size: 34px !important;
    font-weight: 900 !important;
    letter-spacing: -0.8px;
}

h2 {
    color: #102b55 !important;
    font-size: 27px !important;
    font-weight: 800 !important;
}

h3 {
    color: #153765 !important;
    font-size: 21px !important;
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

section[data-testid="stSidebar"] [data-testid="stButton"] button {
    background: #1769e0;
    color: white;
    border: 1px solid #3987f5;
    border-radius: 10px;
    font-weight: 800;
    min-height: 45px;
}

section[data-testid="stSidebar"] [data-testid="stButton"] button:hover {
    background: #3286f5;
    border-color: #70adff;
}

/* КАРТОЧКИ ПОКАЗАТЕЛЕЙ */

.metric-card {
    background: #ffffff;
    border: 1px solid #dce7f5;
    border-left: 5px solid #1769e0;
    border-radius: 15px;
    padding: 22px;
    min-height: 145px;
    box-shadow: 0 5px 18px rgba(12, 39, 78, 0.07);
    transition: 0.2s ease;
}

.metric-card:hover {
    border-left-color: #3990ff;
    box-shadow: 0 8px 24px rgba(12, 39, 78, 0.12);
}

.metric-title {
    font-size: 14px;
    color: #536783;
    font-weight: 700;
}

.metric-value {
    font-size: 32px;
    font-weight: 900;
    color: #0b2852;
    margin-top: 12px;
    letter-spacing: -0.5px;
}

.metric-icon {
    font-size: 27px;
    margin-bottom: 5px;
}

/* ПАНЕЛИ */

.panel {
    background: white;
    padding: 22px;
    border: 1px solid var(--border);
    border-radius: 16px;
    box-shadow: 0 4px 16px rgba(12, 39, 78, 0.06);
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
    transition: 0.2s;
}

.stButton button:hover,
.stFormSubmitButton button:hover {
    background: #0b4fb5;
    color: white !important;
    box-shadow: 0 4px 12px rgba(23, 105, 224, 0.25);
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

/* СТАНДАРТНЫЕ METRIC */

[data-testid="stMetric"] {
    background: #ffffff;
    border: 1px solid #dce7f5;
    border-radius: 14px;
    padding: 17px;
    box-shadow: 0 3px 12px rgba(12, 39, 78, 0.05);
}

[data-testid="stMetricLabel"] {
    color: #536783 !important;
    font-weight: 700 !important;
    font-size: 14px !important;
}

[data-testid="stMetricValue"] {
    color: #0b2852 !important;
    font-size: 27px !important;
    font-weight: 900 !important;
}

/* ПОЛЯ ВВОДА И СПИСКИ */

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

.stSlider [data-testid="stTickBar"] {
    color: #142744;
}

/* ГРАФИКИ */

div[data-testid="stPlotlyChart"] {
    background: white;
    border: 1px solid #dce7f5;
    border-radius: 14px;
    padding: 8px;
    box-shadow: 0 3px 12px rgba(12, 39, 78, 0.05);
}

/* РАЗДЕЛИТЕЛИ */

hr {
    border-color: #d7e2f0 !important;
}

/* ИНФОРМАЦИОННЫЕ СООБЩЕНИЯ */

div[data-testid="stAlert"] {
    border-radius: 11px;
    font-weight: 600;
}

/* ССЫЛКИ */

a {
    color: #1769e0 !important;
    font-weight: 700;
}

/* НИЖНЯЯ ПАНЕЛЬ */

footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)


# =========================
# БАЗА ДАННЫХ
# =========================

def connect_db():
    return sqlite3.connect(DB)


def init_db():
    with connect_db() as conn:

        conn.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            branch TEXT,
            rating INTEGER,
            comment TEXT,
            created_at TEXT
        )
        """)

        conn.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            branch TEXT,
            rating REAL,
            date TEXT
        )
        """)


init_db()



# =========================
# ДЕМО-ДАННЫЕ
# =========================

branches = pd.DataFrame(
  [
  ["<span style='color: blue; font-weight: bold;'>Volna 4.8 216 оценок Улица Муканова, 34</span>", "Юго-Восток", 4.8, 216],
  ["<span style='color: blue; font-weight: bold;'>Volna 4.9 218 оценок Микрорайон Степной-3, ст2/5</span>", "Юго-Восток", 4.9, 218],
  ["<span style='color: blue; font-weight: bold;'>Volna 4.7 242 оценки БЦ Office 33, проспект Строителей, 33</span>", "Юго-Восток", 4.7, 242],
  ["<span style='color: blue; font-weight: bold;'>Volna 4.8 168 оценок Проспект Шахтёров, 52а</span>", "Юго-Восток", 4.8, 168],
  ["<span style='color: blue; font-weight: bold;'>Volna 4 86 оценок Микрорайон Гульдер-1, ст3/1</span>", "Юго-Восток", 4.0, 86],
  ["<span style='color: blue; font-weight: bold;'>Volna 4.9 250 оценок Улица Ермекова, 50</span>", "Центр", 4.9, 250],
  ["<span style='color: blue; font-weight: bold;'>Volna 4.2 222 оценки Улица Гоголя, 64</span>", "Центр", 4.2, 222],
  ["<span style='color: blue; font-weight: bold;'>Volna 5 176 оценок Проспект Нуркена Абдирова, 19</span>", "Центр", 5.0, 176],
  ["<span style='color: blue; font-weight: bold;'>Volna 4.9 150 оценок Улица Ермекова, 37</span>", "Центр", 4.9, 150],
  ["<span style='color: blue; font-weight: bold;'>Volna 4.8 133 оценки Улица Ержанова, 41</span>", "Центр", 4.8, 133],
  ["<span style='color: blue; font-weight: bold;'>Volna 4.2 206 оценок Улица Ерубаева, 27</span>", "Центр", 4.2, 206],
  ["<span style='color: blue; font-weight: bold;'>Volna 4.9 272 оценки Улица Аманжолова, 45</span>", "Центр", 4.9, 272],
  ["<span style='color: blue; font-weight: bold;'>Volna 4.3 137 оценок Микрорайон Голубые пруды, 7/5</span>", "Майкудук", 4.3, 137],
  ["<span style='color: blue; font-weight: bold;'>Volna 4.2 82 оценки Улица Новогородская, 1</span>", "Майкудук", 4.2, 82],
  ["<span style='color: blue; font-weight: bold;'>Volna 4.8 161 оценка 19-й микрорайон, 48/4</span>", "Майкудук", 4.8, 161],
  ["<span style='color: blue; font-weight: bold;'>Volna 4.9 219 оценок 17-й микрорайон, 43</span>", "Майкудук", 4.9, 219],
  ["<span style='color: blue; font-weight: bold;'>Volna 4.2 120 оценок 14-й микрорайон, 3/3</span>", "Майкудук", 4.2, 120],
  ["<span style='color: blue; font-weight: bold;'>Volna 4.2 142 оценки 2+1, улица Металлистов, 36а</span>", "Пришахтинск", 4.2, 142],
  ["<span style='color: blue; font-weight: bold;'>Volna 4.4 118 оценок 23-й микрорайон, 13</span>", "Пришахтинск", 4.4, 118],
  ["<span style='color: blue; font-weight: bold;'>Volna 4.2 98 оценок Улица Жекибаева, 144Б</span>", "Сортировка", 4.2, 98],
  ["<span style='color: blue; font-weight: bold;'>Volna 4.2 122 оценки 9-й микрорайон, 1/5</span>", "Темиртау", 4.2, 122],
  ["<span style='color: blue; font-weight: bold;'>Volna 3.2 59 оценок Проспект Республики, 8</span>", "Темиртау", 3.2, 59]
]

def get_reviews():
    with connect_db() as conn:
        return pd.read_sql_query(
            "SELECT * FROM reviews ORDER BY id DESC",
            conn
        )


def get_history():
    with connect_db() as conn:
        return pd.read_sql_query(
            "SELECT * FROM history ORDER BY id ASC",
            conn
        )


# =========================
# БОКОВОЕ МЕНЮ
# =========================

with st.sidebar:
    st.markdown("# 📊 Volna Monitor")
    st.caption("Панель аналитики")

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

    st.caption("DEMO VERSION 1.0")


# =========================
# ГЛАВНАЯ
# =========================

if page == "Главная":

    st.title("Обзор мониторинга")
    st.caption("Общая статистика демонстрационного проекта")

    total_branches = len(branches)
    avg_rating = branches["Рейтинг"].mean()
    total_reviews = branches["Отзывы"].sum()

    c1, c2, c3 = st.columns(3)

    c1.metric("Всего филиалов", total_branches)
    c2.metric("Средний рейтинг", f"{avg_rating:.2f} ⭐")
    c3.metric("Всего отзывов", total_reviews)

    st.divider()

    st.subheader("Рейтинг филиалов")

    chart = px.bar(
        branches.sort_values("Рейтинг", ascending=True),
        x="Рейтинг",
        y="Филиал",
        orientation="h",
        color="Рейтинг",
        color_continuous_scale="Blues",
        text="Рейтинг"
    )

    chart.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        xaxis_range=[0, 5],
        height=350
    )

    st.plotly_chart(chart, use_container_width=True)

    st.subheader("Последние филиалы")

    st.dataframe(
        branches,
        use_container_width=True,
        hide_index=True
    )


# =========================
# ФИЛИАЛЫ
# =========================

elif page == "Филиалы":

    st.title("📍 Список филиалов")
    st.caption("Демонстрационные данные")

    search = st.text_input("Поиск филиала")

    filtered = branches[
        branches["Филиал"].str.contains(
            search, case=False
        )
    ]

    st.dataframe(
        filtered,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    selected = st.selectbox(
        "Выберите филиал",
        branches["Филиал"].tolist()
    )

    branch = branches[
        branches["Филиал"] == selected
    ].iloc[0]

    a, b, c = st.columns(3)

    a.metric("Рейтинг", f"{branch['Рейтинг']} ⭐")
    b.metric("Отзывы", int(branch["Отзывы"]))
    c.metric("Район", branch["Район"])


# =========================
# АНАЛИТИКА
# =========================

elif page == "Аналитика":

    st.title("📈 Аналитика")

    st.subheader("Сравнение рейтингов")

    fig = px.bar(
        branches,
        x="Филиал",
        y="Рейтинг",
        color="Рейтинг",
        color_continuous_scale="Blues",
        text="Рейтинг"
    )

    fig.update_layout(
        yaxis_range=[0, 5],
        plot_bgcolor="white",
        paper_bgcolor="white",
        height=400
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Количество отзывов")

    fig2 = px.pie(
        branches,
        names="Филиал",
        values="Отзывы",
        hole=0.55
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
        st.dataframe(
            history,
            use_container_width=True,
            hide_index=True
        )

        fig = px.line(
            history,
            x="date",
            y="rating",
            color="branch",
            markers=True,
            title="Изменение рейтинга"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )


# =========================
# ОТЗЫВЫ
# =========================

elif page == "Отзывы":

    st.title("💬 Отзывы")

    st.subheader("Добавить отзыв")

    with st.form("review_form"):

        branch = st.selectbox(
            "Филиал",
            branches["Филиал"].tolist()
        )

        rating = st.slider(
            "Оценка",
            1, 5, 5
        )

        comment = st.text_area(
            "Текст отзыва"
        )

        submitted = st.form_submit_button(
            "Сохранить отзыв"
        )

        if submitted:

            if not comment.strip():
                st.warning("Напишите текст отзыва.")
            else:
                with connect_db() as conn:
                    conn.execute(
                        """
                        INSERT INTO reviews
                        (branch, rating, comment, created_at)
                        VALUES (?, ?, ?, ?)
                        """,
                        (
                            branch,
                            rating,
                            comment,
                            datetime.now().strftime(
                                "%d.%m.%Y %H:%M"
                            )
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
        st.dataframe(
            reviews,
            use_container_width=True,
            hide_index=True
        )

st.divider()

st.caption(
    "Review Monitor | Демонстрационная версия"
)
