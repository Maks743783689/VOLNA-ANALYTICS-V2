import os
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from collector import load_branches, load_history, load_changes, collect_all, save_history

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
BRANCHES_FILE = DATA_DIR / "branches.csv"
HISTORY_FILE = DATA_DIR / "history.csv"
CHANGES_FILE = DATA_DIR / "changes.csv"

st.set_page_config(page_title="VOLNA ANALYTICS", page_icon="🌊", layout="wide")

st.markdown("""
<style>
.stApp { background:#0b1020; color:#eef2ff; }
[data-testid="stSidebar"] { background:#111a2e; }
[data-testid="stMetric"] { background:linear-gradient(135deg,#17243d,#111a2e);
 border:1px solid #263957; padding:16px; border-radius:14px; }
.hero { padding:24px 26px; border-radius:18px;
 background:linear-gradient(115deg,#14294a,#123d4b); border:1px solid #28536b; margin-bottom:18px; }
.muted,.small-note { color:#9fb0c9; }
</style>
""", unsafe_allow_html=True)

def get_api_key():
    try:
        return st.secrets.get("TWOGIS_API_KEY", "") or os.getenv("TWOGIS_API_KEY", "")
    except Exception:
        return os.getenv("TWOGIS_API_KEY", "")

def latest_per_branch(history):
    if history.empty:
        return history
    df = history.copy()
    df["collected_at"] = pd.to_datetime(df["collected_at"], errors="coerce")
    return df.sort_values("collected_at").groupby("branch_id", as_index=False).tail(1)

def rating_status(value):
    if pd.isna(value): return "Нет данных"
    if value >= 4.5: return "Высокий"
    if value >= 4.0: return "Хороший"
    if value >= 3.5: return "Нужно внимание"
    return "Низкий"

branches = load_branches(BRANCHES_FILE)
history = load_history(HISTORY_FILE)
changes = load_changes(CHANGES_FILE)

st.sidebar.markdown("## 🌊 VOLNA")
st.sidebar.caption("ANALYTICS · KARAGANDA")
page = st.sidebar.radio("Раздел", ["Обзор", "Филиалы", "Динамика", "Журнал изменений", "Настройки"])
st.sidebar.divider()
st.sidebar.caption("Данные: 2ГИС Places API")
st.sidebar.caption("Автосбор: GitHub Actions каждые 15 минут")
st.sidebar.caption("Журнал показывает время обнаружения, а не точную секунду изменения в 2ГИС.")

if page == "Обзор":
    st.markdown("""
    <div class="hero">
      <div style="font-size:13px;letter-spacing:2px;color:#9bd7e8">МОНИТОРИНГ ФИЛИАЛОВ · КАРАГАНДА</div>
      <h1 style="margin:8px 0 4px;color:#fff">VOLNA ANALYTICS</h1>
      <div class="muted">Рейтинги, отзывы, сравнение и история изменений</div>
    </div>""", unsafe_allow_html=True)

    left, right = st.columns([1, 2])
    with left:
        if st.button("↻ Обновить сейчас", type="primary", use_container_width=True):
            key = get_api_key()
            if not key:
                st.error("Не найден TWOGIS_API_KEY. Добавь ключ в Secrets Streamlit.")
            elif branches.empty:
                st.warning("Сначала заполни data/branches.csv.")
            else:
                with st.spinner("Получаю данные из 2ГИС..."):
                    fresh = collect_all(branches, key)
                    save_history(fresh, HISTORY_FILE, CHANGES_FILE)
                st.success("Проверка завершена.")
                st.rerun()
    with right:
        st.caption("Автоматическая проверка выполняется в GitHub Actions. Для неё нужно один раз добавить ключ в GitHub Secrets.")

    latest = latest_per_branch(history)
    rated = latest[pd.to_numeric(latest.get("rating"), errors="coerce").notna()] if not latest.empty else latest
    avg = rated["rating"].mean() if not rated.empty else None
    reviews = pd.to_numeric(latest.get("review_count"), errors="coerce").fillna(0).sum() if not latest.empty else 0
    leader = rated.sort_values("rating", ascending=False).iloc[0]["name"] if not rated.empty else "—"
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Филиалов", len(branches))
    c2.metric("Средний рейтинг", f"{avg:.2f} / 5" if avg is not None else "—")
    c3.metric("Всего отзывов", f"{int(reviews):,}".replace(",", " "))
    c4.metric("Лидер", leader[:22] + ("…" if len(leader)>22 else ""))

    st.subheader("Сравнение рейтингов")
    if not rated.empty:
        chart = rated.copy()
        chart["rating"] = pd.to_numeric(chart["rating"], errors="coerce")
        fig = px.bar(chart.sort_values("rating"), x="rating", y="name", orientation="h",
                     text="rating", color="rating",
                     color_continuous_scale=["#df5962","#e5b64e","#30b889"], range_color=(0,5),
                     hover_data={"address":True,"review_count":True})
        fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)",
                          plot_bgcolor="rgba(0,0,0,0)", coloraxis_showscale=False,
                          xaxis_title="Рейтинг 2ГИС", yaxis_title="",
                          height=max(350,42*len(chart)))
        fig.update_traces(texttemplate="%{x:.2f}", textposition="outside")
        st.plotly_chart(fig, use_container_width=True)
        table = rated.sort_values("rating", ascending=False)[["name","address","rating","review_count"]].copy()
        table.insert(0,"Место",range(1,len(table)+1))
        table["Статус"] = table["rating"].apply(rating_status)
        st.dataframe(table.rename(columns={"name":"Филиал","address":"Адрес","rating":"Рейтинг","review_count":"Отзывы"}),
                     hide_index=True,use_container_width=True)
    else:
        st.info("Рейтинги появятся после заполнения списка филиалов и первого успешного сбора данных.")

elif page == "Филиалы":
    st.title("Филиалы")
    if branches.empty:
        st.warning("Добавь филиалы в data/branches.csv.")
    else:
        st.dataframe(branches.rename(columns={"name":"Филиал","address":"Адрес","query":"Поисковый запрос","place_id":"ID 2ГИС"}),
                     hide_index=True,use_container_width=True)
    st.subheader("Последние показатели")
    latest = latest_per_branch(history)
    if not latest.empty:
        st.dataframe(latest[["name","address","rating","review_count","collected_at","status"]]
                     .rename(columns={"name":"Филиал","address":"Адрес","rating":"Рейтинг","review_count":"Отзывы",
                                      "collected_at":"Проверено","status":"Статус"}),
                     hide_index=True,use_container_width=True)

elif page == "Динамика":
    st.title("Динамика рейтингов")
    if history.empty:
        st.info("График появится после первого успешного сбора.")
    else:
        h = history.copy()
        h["collected_at"] = pd.to_datetime(h["collected_at"], errors="coerce")
        h["rating"] = pd.to_numeric(h["rating"], errors="coerce")
        names = sorted(h["name"].dropna().unique())
        selected = st.multiselect("Филиалы", names, default=names[:min(8,len(names))])
        subset = h[h["name"].isin(selected)].dropna(subset=["rating"])
        if not subset.empty:
            fig = px.line(subset,x="collected_at",y="rating",color="name",markers=True,
                          hover_data=["address","review_count"])
            fig.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",
                              plot_bgcolor="rgba(0,0,0,0)",yaxis={"range":[0,5]},
                              xaxis_title="Время проверки",yaxis_title="Рейтинг")
            st.plotly_chart(fig,use_container_width=True)
        else:
            st.info("Пока нет числовых значений для выбранных филиалов.")

elif page == "Журнал изменений":
    st.title("Журнал изменений")
    st.caption("Изменения фиксируются при очередной проверке данных в 2ГИС.")
    if changes.empty:
        st.info("Изменений пока нет. После первой проверки система создаст исходную точку, а последующие проверки будут сравнивать значения.")
    else:
        ch = changes.copy()
        ch["detected_at"] = pd.to_datetime(ch["detected_at"], errors="coerce")
        ch = ch.sort_values("detected_at", ascending=False)
        types = ["Все"] + sorted(ch["field"].dropna().unique().tolist())
        selected_type = st.selectbox("Тип изменения", types)
        if selected_type != "Все":
            ch = ch[ch["field"] == selected_type]
        st.dataframe(ch[["detected_at","name","address","field","old_value","new_value","change"]]
                     .rename(columns={"detected_at":"Обнаружено","name":"Филиал","address":"Адрес",
                                      "field":"Что изменилось","old_value":"Было","new_value":"Стало",
                                      "change":"Изменение"}),
                     hide_index=True,use_container_width=True)
        st.download_button("Скачать журнал CSV", ch.to_csv(index=False).encode("utf-8-sig"),
                           "volna_changes.csv","text/csv")

else:
    st.title("Настройки")
    st.markdown("""
**Ключ 2ГИС в Streamlit Secrets** (если используешь ручное обновление):

```toml
TWOGIS_API_KEY = "ТВОЙ_КЛЮЧ"
```

**Ключ 2ГИС в GitHub Actions Secrets** (для фонового сбора):
Repository → Settings → Secrets and variables → Actions → New repository secret

Name: `TWOGIS_API_KEY`

Value: твой ключ 2ГИС.

Не вставляй ключ в исходный код или CSV.
""")
    st.markdown("**Список филиалов:** `data/branches.csv`")
    st.markdown("[Официальная документация Streamlit по автообновлению](https://docs.streamlit.io/develop/api-reference/execution-flow/st.fragment)")
    st.markdown("[Документация 2ГИС Places API](https://docs.2gis.com/en/api/search/places/overview)")
