import streamlit as st
import pandas as pd
import altair as alt

# =========================
# تنظیمات صفحه
# =========================
st.set_page_config(
    page_title="داشبورد مدیریتی توسعه استان یزد",
    page_icon="📊",
    layout="wide"
)

# =========================
# خواندن داده‌ها
# =========================
pop = pd.read_csv("f3_population.csv", encoding="utf-8")
ind = pd.read_csv("f4_industry.csv", encoding="utf-8")
health = pd.read_csv("f18_health.csv", encoding="utf-8")

for d in [pop, ind, health]:
    d.columns = d.columns.str.strip()

df = pop.merge(ind, on="شهرستان", how="left")
df = df.merge(health, on="شهرستان", how="left")

num_cols = [
    "جمعیت", "تولد", "مرگ",
    "صنعت",
    "مراکز سلامت", "پزشک", "تخت بیمارستانی"
]

for c in num_cols:
    df[c] = pd.to_numeric(df[c], errors="coerce")

# =========================
# عنوان
# =========================
st.markdown("<h1 style='text-align:center;'>📊 داشبورد مدیریتی توسعه شهرستان‌های استان یزد</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center;color:#546E7A;'>تحلیل جمعیت، صنعت و سلامت | سال ۱۴۰۰</p>", unsafe_allow_html=True)
st.markdown("---")

# =========================
# جدول داده‌ها
# =========================
st.subheader("📋 جدول جامع داده‌ها")
st.dataframe(df, use_container_width=True)

st.markdown("---")

# =========================
# فیلتر شهرستان
# =========================
counties = ["همه شهرستان‌ها"] + sorted(df["شهرستان"].unique())
selected = st.selectbox("🎯 انتخاب شهرستان", counties)

df_view = df if selected == "همه شهرستان‌ها" else df[df["شهرستان"] == selected]

# =========================
# KPI
# =========================
st.subheader("📌 شاخص‌های کلیدی")
c1, c2, c3, c4 = st.columns(4)

c1.metric("جمعیت", f"{int(df_view['جمعیت'].sum()):,}")
c2.metric("تولد", f"{int(df_view['تولد'].sum()):,}")
c3.metric("واحد صنعتی", f"{int(df_view['صنعت'].sum()):,}")
c4.metric("پزشک", f"{int(df_view['پزشک'].sum()):,}")

st.markdown("---")

# =========================
# پالت رنگ روشن
# =========================
palette = ["#42A5F5", "#66BB6A", "#FFA726"]

# =========================
# نمودار 1: جمعیت
# =========================
st.subheader("👥 مقایسه جمعیت شهرستان‌ها")

chart_population = (
    alt.Chart(df_view)
    .mark_bar()
    .encode(
        x=alt.X("شهرستان:N", sort="-y", title="شهرستان"),
        y=alt.Y("جمعیت:Q", title="جمعیت"),
        color=alt.Color("جمعیت:Q", scale=alt.Scale(scheme="blues"), legend=None),
        tooltip=["شهرستان:N", "جمعیت:Q"]
    )
    .properties(height=420)
)

st.altair_chart(chart_population, use_container_width=True)
st.markdown("---")

# =========================
# نمودار 2: صنعت
# =========================
st.subheader("🏭 مقایسه واحدهای صنعتی")

chart_industry = (
    alt.Chart(df_view)
    .mark_bar()
    .encode(
        x=alt.X("شهرستان:N", sort="-y", title="شهرستان"),
        y=alt.Y("صنعت:Q", title="تعداد واحد صنعتی"),
        color=alt.Color("صنعت:Q", scale=alt.Scale(scheme="greens"), legend=None),
        tooltip=["شهرستان:N", "صنعت:Q"]
    )
    .properties(height=420)
)

st.altair_chart(chart_industry, use_container_width=True)
st.markdown("---")

# =========================
# نمودار 3: سلامت (تعدادی)
# =========================
st.subheader("🏥 ترکیب شاخص‌های سلامت (تعدادی)")

chart_health = (
    alt.Chart(df_view)
    .transform_fold(
        ["مراکز سلامت", "پزشک", "تخت بیمارستانی"],
        as_=["شاخص", "مقدار"]
    )
    .mark_bar()
    .encode(
        x=alt.X("شهرستان:N", title="شهرستان"),
        y=alt.Y("sum(مقدار):Q", title="تعداد"),
        color=alt.Color("شاخص:N", scale=alt.Scale(range=palette)),
        tooltip=[
            alt.Tooltip("شاخص:N", title="شاخص سلامت"),
            alt.Tooltip("sum(مقدار):Q", title="تعداد")
        ]
    )
    .properties(height=420)
)

st.altair_chart(chart_health, use_container_width=True)
st.markdown("---")

# =========================
# نمودار 4: مقایسه کلی
# =========================
st.subheader("📈 مقایسه کلی شاخص‌های توسعه")

compare_df = df_view.melt(
    id_vars=["شهرستان"],
    value_vars=["جمعیت", "صنعت", "پزشک"],
    var_name="شاخص",
    value_name="مقدار"
)

chart_compare = (
    alt.Chart(compare_df)
    .mark_bar()
    .encode(
        x=alt.X("شاخص:N", title="شاخص"),
        y=alt.Y("sum(مقدار):Q", title="مقدار"),
        color=alt.Color("شاخص:N", scale=alt.Scale(range=palette), legend=None),
        tooltip=["شاخص:N", "sum(مقدار):Q"]
    )
    .properties(height=380)
)

st.altair_chart(chart_compare, use_container_width=True)
st.markdown("---")

# =========================
# Footer
# =========================
st.markdown("""
<div style="
    padding: 20px;
    text-align: center;
    color: #607D8B;
    font-size: 15px;
">
✅ تحلیل کامل شد | داشبورد مدیریتی استان یزد
</div>
""", unsafe_allow_html=True)
