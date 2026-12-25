import html
import os
import re
from urllib.parse import quote

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Volna Monitor", page_icon="🌊", layout="wide")

st.markdown("""
<style>
.stApp{background:radial-gradient(900px 520px at 6% -6%,rgba(34,211,238,.20),transparent 60%),radial-gradient(820px 520px at 100% 0,rgba(99,102,241,.22),transparent 55%),#040b18!important;color:#eef5ff}
.block-container{max-width:1500px;padding-top:1.4rem}
.stApp p,.stApp li,.stApp span,.stApp label{color:#eef5ff}
h1,h2,h3{color:#fff!important;letter-spacing:-.02em}
[data-testid="stCaptionContainer"],[data-testid="stCaptionContainer"] p{color:#9db4d0!important}
div[data-baseweb="textarea"],div[data-baseweb="base-input"],div[data-baseweb="input"]{background:#0e2038!important;border:1px solid rgba(56,189,248,.38)!important;border-radius:12px!important}
.stApp textarea,.stApp input{color:#fff!important;-webkit-text-fill-color:#fff!important;caret-color:#22d3ee!important;background:transparent!important}
.stApp textarea::placeholder,.stApp input::placeholder{color:#8aa4c2!important;-webkit-text-fill-color:#8aa4c2!important;opacity:1}
div[data-baseweb="select"]>div{background:#0e2038!important;border:1px solid rgba(56,189,248,.38)!important;border-radius:12px!important}
div[data-baseweb="select"] div,div[data-baseweb="select"] span,div[data-baseweb="select"] input{color:#fff!important;-webkit-text-fill-color:#fff!important}
div[data-baseweb="popover"] ul,ul[role="listbox"]{background:#0e2038!important}
li[role="option"]{color:#fff!important}
li[role="option"]:hover,li[aria-selected="true"]{background:rgba(56,189,248,.22)!important}
[data-testid="stForm"]{background:rgba(14,32,56,.7);border:1px solid rgba(56,189,248,.25);border-radius:18px;padding:18px}
[data-testid="stSliderThumbValue"],[data-testid="stTickBarMin"],[data-testid="stTickBarMax"]{color:#fff!important}
label,label p{color:#e6f0fb!important;font-weight:600!important}
.stButton>button,.stFormSubmitButton>button,[data-testid="stLinkButton"]>a{background:linear-gradient(90deg,#0891b2,#2563eb)!important;color:#fff!important;border:1px solid rgba(125,211,252,.5)!important;border-radius:12px!important;font-weight:700!important}
.stButton>button p,.stFormSubmitButton>button p,[data-testid="stLinkButton"]>a p{color:#fff!important}
section[data-testid="stSidebar"]{background:linear-gradient(180deg,#050d1f,#0a1a36)!important;border-right:1px solid rgba(56,189,248,.22)!important}
section[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"]>label{background:rgba(255,255,255,.04)!important;border:1px solid transparent!important;border-radius:12px!important;padding:10px 14px!important;margin-bottom:5px}
section[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"]>label:hover{border-color:rgba(56,189,248,.45)!important}
section[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"]>label[data-checked="true"]{background:linear-gradient(90deg,rgba(14,165,233,.4),rgba(99,102,241,.32))!important;border-color:rgba(56,189,248,.8)!important}
.card{background:rgba(12,28,52,.82);border:1px solid rgba(56,189,248,.26);border-radius:18px;padding:16px 20px;box-shadow:0 10px 30px rgba(1,6,20,.5);margin-bottom:12px}
.card.rv{border-left:4px solid #22d3ee}.card.rv.man{border-left-color:#a78bfa}
.kl{font-size:12px;font-weight:700;text-transform:uppercase;letter-spacing:.06em;color:#9db4d0}
.kv{font-size:34px;font-weight:800;color:#fff;line-height:1.15}
.ks{font-size:12.5px;color:#9db4d0;margin-top:4px}
.hd{display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;align-items:center}
.tt{font-weight:700;font-size:15.5px;color:#fff}
.mt{font-size:12px;color:#9db4d0}
.bd{font-size:14.5px;line-height:1.55;color:#eaf2fc;margin:8px 0 0}
.stars{color:#fbbf24;letter-spacing:2px}
.badge{display:inline-block;padding:3px 10px;border-radius:999px;font-size:12px;font-weight:700;white-space:nowrap}
.g{background:rgba(16,185,129,.2);color:#34d399;border:1px solid rgba(52,211,153,.45)}
.w{background:rgba(245,158,11,.2);color:#fbbf24;border:1px solid rgba(251,191,36,.45)}
.b{background:rgba(244,63,94,.2);color:#fb7185;border:1px solid rgba(251,113,133,.45)}
.z{background:rgba(99,102,241,.25);color:#e0e7ff;border:1px solid rgba(129,140,248,.4)}
.tw{background:rgba(12,28,52,.82);border:1px solid rgba(56,189,248,.26);border-radius:16px;overflow:auto;max-height:1700px}
.tbl{width:100%;border-collapse:collapse;font-size:13.5px}
.tbl th{position:sticky;top:0;background:#10264a;color:#7dd3fc;font-size:11px;text-transform:uppercase;letter-spacing:.07em;padding:11px 14px;text-align:left}
.tbl td{padding:10px 14px;color:#f1f6fd;border-top:1px solid rgba(148,163,184,.14)}
.tbl tr:hover td{background:rgba(56,189,248,.12)}
.lnk{color:#fff!important;background:linear-gradient(90deg,#0284c7,#2563eb);padding:6px 12px;border-radius:9px;text-decoration:none;font-weight:700;font-size:12px;white-space:nowrap}
[data-testid="stAlert"] p{color:#0b1b30!important}
[data-testid="stIconMaterial"]{font-family:"Material Symbols Rounded"!important}
div[data-baseweb="select"] *{color:#fff!important;-webkit-text-fill-color:#fff!important}
svg[data-baseweb="icon"]{fill:#9db4d0!important}
footer,#MainMenu{visibility:hidden}
</style>
""", unsafe_allow_html=True)

# ------------------------------------------------------------------ список точек (запасной, если нет данных сбора)
B = [
    ("Улица Аманжолова, 45", "Центр", 4.9, 273), ("Улица Ержанова, 41", "Центр", 4.8, 133),
    ("Улица Ермекова, 50", "Центр", 4.9, 251), ("9-й микрорайон, 1/5", "Темиртау", 4.2, 123),
    ("Улица Ерубаева, 27", "Центр", 4.2, 206), ("Проспект Нуркена Абдирова, 19", "Центр", 5.0, 177),
    ("2+1, улица Металлистов, 36а", "Пришахтинск", 4.2, 142), ("Улица Букетова, 60/2", "Юго-Восток", 4.4, 56),
    ("23-й микрорайон, 13", "Пришахтинск", 4.4, 117), ("Проспект Шахтёров, 74", "Юго-Восток", 4.5, 197),
    ("Улица Гоголя, 64", "Центр", 4.2, 222), ("Улица Новогородская, 1", "Майкудук", 4.2, 84),
    ("Улица Ермекова, 37", "Центр", 4.9, 151), ("8-й микрорайон, ст126/8", "Темиртау", 3.8, 61),
    ("Улица Абая, 153", "Темиртау", 5.0, 7), ("Улица Муканова, 34", "Юго-Восток", 4.8, 216),
    ("Проспект Металлургов, 25", "Темиртау", 3.3, 73), ("БЦ Office 33, пр. Строителей, 33", "Юго-Восток", 4.7, 243),
    ("Микрорайон Степной-3, ст2/5", "Юго-Восток", 4.9, 219), ("Бауыржана Момышулы проспект, 29а", "Темиртау", 4.0, 53),
    ("Микрорайон 3а, 4а", "Темиртау", 4.6, 99), ("Проспект Шахтёров, 52а", "Юго-Восток", 4.8, 171),
    ("Проспект Республики, 8", "Темиртау", 3.2, 59), ("4а квартал, 6", "Темиртау", 4.0, 43),
    ("19-й микрорайон, 48/4", "Майкудук", 4.8, 162), ("Микрорайон Голубые пруды, 7/5", "Майкудук", 4.3, 137),
    ("17-й микрорайон, 43", "Майкудук", 4.9, 221), ("Микрорайон Гульдер-1, ст3/1", "Юго-Восток", 4.0, 86),
    ("14-й микрорайон, 3/3", "Майкудук", 4.2, 120), ("Улица Жекибаева, 144Б", "Сортировка", 4.2, 98),
    ("Улица Молокова, 104/2 (Офис)", "Юго-Восток", 5.0, 3),
]
df = pd.DataFrame(B, columns=["Адрес", "Район", "Рейтинг", "Отзывы"])


def gis_url(addr, zone):
    city = "temirtau" if zone == "Темиртау" else "karaganda"
    return f"https://2gis.kz/{city}/search/" + quote("Volna " + addr.replace(" (Офис)", ""))


df["url"] = [gis_url(a, z) for a, z in zip(df["Адрес"], df["Район"])]


# ------------------------------------------------------------------ данные из файлов репозитория (data/history.csv, data/reviews.csv)
def norm(a):
    a = str(a).lower().replace("ё", "е")
    a = re.sub(r"\(офис\)|2\+1,|бц\s*office\s*\d+,?", " ", a)
    a = re.sub(r"(караганда|темиртау),", " ", a)
    a = re.sub(r"\b(улица|ул|проспект|пр|микрорайон|мкр|квартал|кв-л|район)\b\.?", " ", a)
    return re.sub(r"[^0-9a-zа-я]+", "", a)


@st.cache_data(ttl=60, show_spinner=False)
def load_hist():
    if not os.path.exists("data/history.csv"):
        return pd.DataFrame()
    d = pd.read_csv("data/history.csv")
    low = {c.lower(): c for c in d.columns}

    def pick(*names):
        return next((low[n] for n in names if n in low), None)

    a, r, t = pick("address", "адрес"), pick("rating", "рейтинг"), pick("date", "captured_at", "checked_at", "detected_at", "at")
    n, u = pick("review_count", "reviews_count", "reviews"), pick("url")
    if not (a and r and t):
        return pd.DataFrame()
    out = pd.DataFrame({"addr": d[a].astype(str), "rating": pd.to_numeric(d[r], errors="coerce"),
                        "count": pd.to_numeric(d[n], errors="coerce") if n else None,
                        "at": d[t].astype(str), "url": d[u] if u else None})
    out["stars"] = "text_reviews" in low  # в нашем сборщике review_count = оценки со звёздами (как на карточке 2ГИС)
    return out


def overlay(base):
    h = load_hist()
    if h.empty:
        return base, "Рейтинги взяты из списка в коде: данных сбора (data/history.csv) пока нет."
    h = h.assign(key=h["addr"].map(norm)).sort_values("at")
    last = h.groupby("key").last()
    base = base.copy()
    base["key"] = base["Адрес"].map(norm)
    m = base.join(last[["rating", "count", "url", "stars", "at"]].add_prefix("h_"), on="key")
    ok = m["h_rating"].notna()
    base.loc[ok, "Рейтинг"] = m.loc[ok, "h_rating"]
    cnt = ok & (m["h_stars"] == True) & m["h_count"].notna()  # noqa: E712
    base.loc[cnt, "Отзывы"] = m.loc[cnt, "h_count"].astype(int)
    lk = ok & m["h_url"].notna()
    base.loc[lk, "url"] = m.loc[lk, "h_url"]
    note = (f"Данные сбора на {h['at'].max()[:10]}: обновлено {int(ok.sum())} из {len(base)} адресов. "
            "Остальные точки показаны по списку в коде (без ежедневного обновления).")
    return base.drop(columns=["key"]), note


df, SRC_NOTE = overlay(df)


@st.cache_data(ttl=60, show_spinner=False)
def load_snapshots(token=0):
    h = load_hist()
    if h.empty:
        return pd.DataFrame(columns=["Филиал", "rating", "count", "at"])
    out = h.rename(columns={"addr": "Филиал"})[["Филиал", "rating", "count", "at"]]
    return out.sort_values("at", ascending=False).head(300).reset_index(drop=True)


@st.cache_data(ttl=60, show_spinner=False)
def load_reviews(token=0):
    cols = ["branch", "author", "rating", "comment", "source", "created_at"]
    if not os.path.exists("data/reviews.csv"):
        return pd.DataFrame(columns=cols)
    d = pd.read_csv("data/reviews.csv").rename(columns={"text": "comment", "date": "created_at"})
    for c in cols:
        if c not in d:
            d[c] = 0 if c == "rating" else ""
    d["rating"] = pd.to_numeric(d["rating"], errors="coerce").fillna(0)
    d["source"] = d["source"].fillna("2ГИС").replace("", "2ГИС")
    d["created_at"] = d["created_at"].astype(str).replace("nan", "")
    return d[cols].fillna("").sort_values("created_at", ascending=False).reset_index(drop=True)


# ------------------------------------------------------------------ оформление
def badge(v):
    v = float(v)
    return f'<span class="badge {"g" if v >= 4.7 else "w" if v >= 4.2 else "b"}">★ {v:.1f}</span>'


def esc(x):
    return html.escape(str(x))


def table(head, rows):
    th = "".join(f"<th>{h}</th>" for h in head)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    st.markdown(f'<div class="tw"><table class="tbl"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>',
                unsafe_allow_html=True)


def link(url):
    return f'<a class="lnk" href="{esc(url)}" target="_blank" rel="noopener noreferrer">🗺️ В 2ГИС</a>'


def kpi(col, label, value, sub):
    col.markdown(f'<div class="card"><div class="kl">{label}</div><div class="kv">{value}</div>'
                 f'<div class="ks">{sub}</div></div>', unsafe_allow_html=True)


def dark(fig, h=360, xr=None):
    fig.update_layout(height=h, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(color="#e2e8f0"), margin=dict(l=10, r=40, t=10, b=10),
                      coloraxis_showscale=False)
    fig.update_xaxes(range=xr, gridcolor="rgba(148,163,184,.14)", title=None, tickfont=dict(color="#e8f1fb", size=12))
    fig.update_yaxes(gridcolor="rgba(148,163,184,.08)", title=None, tickfont=dict(color="#ffffff", size=12), automargin=True)
    fig.update_traces(textposition="outside", cliponaxis=False, textfont=dict(color="#ffffff", size=12))
    return fig


def review_cards(d, limit):
    for _, x in d.head(limit).iterrows():
        n = max(0, min(5, int(x["rating"])))
        man = x["source"] == "Вручную"
        body = esc(x["comment"]).replace("\n", "<br>") or "<i>без текста</i>"
        st.markdown(
            f'<div class="card rv{" man" if man else ""}"><div class="hd"><div><span class="tt">{esc(x["branch"])}</span> '
            f'<span class="badge z" style="margin-left:8px">{esc(x["source"])}</span></div>'
            f'<span class="mt">{esc(x["created_at"])}</span></div>'
            f'<div class="stars">{"★" * n}{"☆" * (5 - n)} <span class="mt" style="letter-spacing:0">{esc(x["author"])}</span></div>'
            f'<p class="bd">{body}</p></div>', unsafe_allow_html=True)


# ------------------------------------------------------------------ навигация
with st.sidebar:
    st.markdown('<div class="card"><div class="tt" style="font-size:21px">🌊 VOLNA</div>'
                '<div class="mt">Мониторинг 31 филиала и отзывов 2ГИС</div></div>', unsafe_allow_html=True)
    page = st.radio("Навигация", ["Главная", "Филиалы", "2ГИС", "Аналитика", "История", "Отзывы"])
    st.link_button("🗺️ 2ГИС • Караганда (23)", "https://2gis.kz/karaganda/search/Volna", use_container_width=True)
    st.link_button("🗺️ 2ГИС • Темиртау (8)", "https://2gis.kz/temirtau/search/Volna", use_container_width=True)

zones = sorted(df["Район"].unique().tolist())

# ------------------------------------------------------------------ страницы
if page == "Главная":
    l, r = st.columns([3, 1])
    l.title("VOLNA ANALYTICS")
    l.caption("Рейтинги и отзывы всех 31 точки • Караганда и Темиртау")
    zone = r.selectbox("Район / город", ["Все локации (31)"] + zones)
    v = df if zone.startswith("Все") else df[df["Район"] == zone]
    c = st.columns(4)
    kpi(c[0], "Всего точек", len(v), zone)
    kpi(c[1], "Средний рейтинг", f"{v['Рейтинг'].mean():.2f}", "по выбранным точкам")
    kpi(c[2], "Всего оценок", f"{int(v['Отзывы'].sum()):,}", "в 2ГИС")
    kpi(c[3], "Рейтинг ≥ 4.7", f"{(v['Рейтинг'] >= 4.7).mean() * 100:.0f}%", f"{int((v['Рейтинг'] >= 4.7).sum())} из {len(v)}")
    st.caption(SRC_NOTE)
    a, b = st.columns([1.2, 1])
    with a:
        st.subheader("Средний рейтинг по районам")
        zs = df.groupby("Район", as_index=False)["Рейтинг"].mean().round(2).sort_values("Рейтинг")
        fig = px.bar(zs, x="Рейтинг", y="Район", orientation="h", color="Рейтинг", text="Рейтинг",
                     color_continuous_scale=["#3b82f6", "#06b6d4", "#34d399"])
        st.plotly_chart(dark(fig, 360, [0, 5.6]), use_container_width=True)
    with b:
        st.subheader("Последние отзывы")
        rv = load_reviews()
        if rv.empty:
            st.info("Текстов отзывов пока нет: официальный API 2ГИС их не отдаёт. Их можно добавить файлом data/reviews.csv.")
        else:
            review_cards(rv, 3)
    st.subheader("ТОП точек")
    t = v.sort_values(["Рейтинг", "Отзывы"], ascending=False).head(8)
    table(["Адрес", "Район", "Рейтинг", "Оценок", ""],
          [[f"<b>{esc(x['Адрес'])}</b>", f'<span class="badge z">{esc(x["Район"])}</span>', badge(x["Рейтинг"]),
            x["Отзывы"], link(x["url"])] for _, x in t.iterrows()])

elif page == "Филиалы":
    st.title("📍 Филиалы (31)")
    c1, c2 = st.columns([2, 1])
    q = c1.text_input("Поиск", placeholder="Улица, микрорайон, район...")
    z = c2.selectbox("Район / город", ["Все"] + zones)
    v = df if z == "Все" else df[df["Район"] == z]
    if q.strip():
        v = v[v["Адрес"].str.contains(q, case=False, na=False) | v["Район"].str.contains(q, case=False, na=False)]
    table(["#", "Адрес", "Район", "Рейтинг", "Оценок", ""],
          [[i, f"<b>{esc(x['Адрес'])}</b>", f'<span class="badge z">{esc(x["Район"])}</span>', badge(x["Рейтинг"]),
            x["Отзывы"], link(x["url"])] for i, (_, x) in enumerate(v.iterrows(), 1)])

elif page == "2ГИС":
    st.title("🗺️ Быстрый переход в 2ГИС")
    c1, c2 = st.columns([1.4, 2.6])
    z = c1.selectbox("Район / город", ["Все"] + zones)
    q = c2.text_input("Фильтр по адресу")
    v = df if z == "Все" else df[df["Район"] == z]
    if q.strip():
        v = v[v["Адрес"].str.contains(q, case=False, na=False)]
    for _, x in v.iterrows():
        st.markdown(f'<div class="card"><div class="hd"><div><div class="tt">{esc(x["Адрес"])}</div>'
                    f'<div class="mt"><span class="badge z">{esc(x["Район"])}</span> &nbsp; ★ {x["Рейтинг"]:.1f} • {x["Отзывы"]} оценок</div></div>'
                    f'{link(x["url"])}</div></div>', unsafe_allow_html=True)

elif page == "Аналитика":
    st.title("📈 Аналитика")
    st.subheader("Рейтинги по точкам")
    d1 = df.sort_values("Рейтинг")
    st.plotly_chart(dark(px.bar(d1, x="Рейтинг", y="Адрес", orientation="h", color="Рейтинг", text="Рейтинг",
                                color_continuous_scale=["#f43f5e", "#38bdf8", "#34d399"]), 900, [0, 5.6]),
                    use_container_width=True)
    st.subheader("Количество оценок")
    d2 = df.sort_values("Отзывы")
    st.plotly_chart(dark(px.bar(d2, x="Отзывы", y="Адрес", orientation="h", color="Отзывы", text="Отзывы",
                                color_continuous_scale=["#6366f1", "#38bdf8", "#34d399"]), 900,
                         [0, int(df["Отзывы"].max() * 1.15)]), use_container_width=True)

elif page == "История":
    st.title("🕒 История рейтингов")
    st.caption("Снимки рейтингов, которые автоматически сохраняет ежедневный сбор данных из 2ГИС")
    if st.button("🔄 Обновить"):
        load_hist.clear()
        load_snapshots.clear()
        st.rerun()
    s = load_snapshots()
    if s.empty:
        st.info("Снимков пока нет. Запустите сбор: GitHub → Actions → Run workflow.")
    else:
        table(["Филиал", "Рейтинг", "Оценок", "Дата"],
              [[f"<b>{esc(x['Филиал'])}</b>", badge(x["rating"]) if pd.notna(x["rating"]) else "—",
                "" if pd.isna(x["count"]) else int(x["count"]), esc(x["at"])] for _, x in s.iterrows()])

elif page == "Отзывы":
    st.title("💬 Отзывы")
    st.caption("Тексты отзывов официальный API 2ГИС не отдаёт: они читаются из файла data/reviews.csv "
               "(колонки: branch, rating, text, date, author)")
    if st.button("🔄 Обновить"):
        load_reviews.clear()
        st.session_state["lim"] = 30
        st.rerun()
    rv = load_reviews()
    if rv.empty:
        st.info("Отзывов пока нет. Добавьте файл data/reviews.csv в репозиторий на GitHub, и они появятся здесь.")
        st.stop()
    f1, f2 = st.columns([2.5, 1])
    pick = f1.selectbox("Филиал", ["Все филиалы"] + sorted(rv["branch"].astype(str).unique().tolist()))
    src = f2.selectbox("Источник", ["Все"] + sorted(rv["source"].astype(str).unique().tolist()))
    v = rv
    if pick != "Все филиалы":
        v = v[v["branch"] == pick]
    if src != "Все":
        v = v[v["source"] == src]
    st.caption(f"Найдено: {len(v)}")
    lim = st.session_state.get("lim", 30)
    review_cards(v, lim)
    if len(v) > lim and st.button("Показать ещё"):
        st.session_state["lim"] = lim + 30
        st.rerun()
