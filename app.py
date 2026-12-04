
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

# =========================
# ДИЗАЙН
# =========================

st.markdown("""
<style>
.stApp {
    background: #f5f8fc;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

h1, h2, h3 {
    color: #172b4d;
}

.metric-card {
    background: white;
    padding: 22px;
    border-radius: 14px;
    border: 1px solid #e3ebf5;
    box-shadow: 0 3px 12px rgba(0,0,0,0.03);
}

.metric-title {
    color: #718096;
    font-size: 14px;
}

.metric-value {
    color: #172b4d;
    font-size: 29px;
    font-weight: 700;
}

.sidebar .sidebar-content {
    background: white;
}

div[data-testid="stMetric"] {
    background: white;
    padding: 18px;
    border: 1px solid #e3ebf5;
    border-radius: 12px;
}

.stButton button {
    background: #2375e1;
    color: white;
    border-radius: 8px;
    border: none;
    padding: 8px 20px;
}

.stButton button:hover {
    background: #155bb5;
    color: white;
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

branches = pd.DataFrame([
    ["Филиал №1", "Центр", 4.9, 176],
    ["Филиал №2", "Север", 4.6, 221],
    ["Филиал №3", "Юг", 4.2, 206],
    ["Филиал №4", "Восток", 4.5, 145],
    ["Филиал №5", "Запад", 4.7, 198],
], columns=["Филиал", "Район", "Рейтинг", "Отзывы"])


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
    st.markdown("# 📊 Monitor")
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
