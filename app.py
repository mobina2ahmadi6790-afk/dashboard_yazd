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
# استایل مدیریتی (Dark)
# =========================
st.markdown("""
<style>
body { background-color: #0E1117; color: #FAFAFA; }
h1, h2, h3 { color: #FAFAFA; }
[data-testid="stMetricValue"] {
    font-size: 28px;
    color: #4DD0E1;
}
[data-testid="stMetricLabel"] {
    color: #B0BEC5;
}
</style>
""", unsafe_allow_html=True)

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
st.markdown("<p style='text-align:center;color:#90A4AE;'>تحلیل جمعیت، صنعت و سلامت | سال ۱۴۰۰</p>", unsafe_allow_html=True)
st.markdown("---")

# =========================
# جدول کامل داده‌ها
# =========================
st.subheader("📋 جدول جامع داده‌ها")
st.dataframe(df, use_container_width=True)

# =========================
# Transition مدیریتی بعد جدول
# =========================
st.markdown("""
<div style="
    background: linear-gradient(90deg, #1E88E5, #26C6DA);
    padding: 16px;
    border-radius: 12px;
    color: white;
    text-align: center;
    font-size: 18px;
    font-weight: 500;
">
📊 ورود به بخش تحلیل مدیریتی شهرستان‌های استان یزد
</div>
""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

st.markdown("""
> **راهنمای تحلیل:**  
> نمودارهای زیر به‌منظور مقایسه شاخص‌های جمعیت، صنعت و سلامت در سطح شهرستان‌های استان یزد طراحی شده‌اند و می‌توانند در تصمیم‌گیری‌های مدیریتی مورد استفاده قرار گیرند.
""")
st.markdown("---")

# =========================
# فیلتر شهرستان
# =========================
counties = ["همه شهرستان‌ها"] + sorted(df["شهرستان"].unique())
selected = st.selectbox("🎯 انتخاب شهرستان", counties)

df_view = df if selected == "همه شهرستان‌ها" else df[df["شهرستان"] == selected]

# =========================
# KPI مدیریتی
# =========================
st.subheader("📌 شاخص‌های کلیدی")
c1, c2, c3, c4 = st.columns(4)

c1.metric("جمعیت", f"{int(df_view['جمعیت'].sum()):,}")
c2.metric("تولد", f"{int(df_view['تولد'].sum()):,}")
c3.metric("واحد صنعتی", f"{int(df_view['صنعت'].sum()):,}")
c4.metric("پزشک", f"{int(df_view['پزشک'].sum()):,}")

st.markdown("---")

# =========================
# پالت رنگ مدیریتی
# =========================
palette = ["#4DD0E1", "#81C784", "#FF8A65", "#BA68C8"]

# =========================
# نمودار 1: جمعیت شهرستان‌ها
# =========================
st.subheader("👥 مقایسه جمعیت شهرستان‌ها")

chart_population = (
    alt.Chart(df_view)
    .mark_bar(cornerRadiusTopLeft=8, cornerRadiusTopRight=8)
    .encode(
        x=alt.X("شهرستان:N", sort="-y", title="شهرستان"),
        y=alt.Y("جمعیت:Q", title="جمعیت"),
        color=alt.Color("جمعیت:Q", scale=alt.Scale(scheme="teals"), legend=None),
        tooltip=["شهرستان:N", "جمعیت:Q"]
    )
    .properties(height=420)
)

st.altair_chart(chart_population, use_container_width=True)
st.markdown("---")

# =========================
# نمودار 2: واحدهای صنعتی
# =========================
st.subheader("🏭 مقایسه واحدهای صنعتی")

chart_industry = (
    alt.Chart(df_view)
    .mark_bar(cornerRadiusTopLeft=8, cornerRadiusTopRight=8)
    .encode(
        x=alt.X("شهرستان:N", sort="-y", title="شهرستان"),
        y=alt.Y("صنعت:Q", title="تعداد واحد صنعتی"),
        color=alt.Color("صنعت:Q", scale=alt.Scale(scheme="blues"), legend=None),
        tooltip=["شهرستان:N", "صنعت:Q"]
    )
    .properties(height=420)
)

st.altair_chart(chart_industry, use_container_width=True)
st.markdown("---")

# =========================
# نمودار 3: سلامت درصدی
# =========================
st.subheader("🏥 ترکیب شاخص‌های سلامت (درصدی)")

chart_health = (
    alt.Chart(df_view)
    .transform_fold(
        ["مراکز سلامت", "پزشک", "تخت بیمارستانی"],
        as_=["شاخص", "مقدار"]
    )
    .mark_bar()
    .encode(
        x=alt.X("شهرستان:N", title="شهرستان"),
        y=alt.Y("sum(مقدار):Q", stack="normalize", title="درصد"),
        color=alt.Color("شاخص:N", scale=alt.Scale(range=palette)),
        tooltip=[
            alt.Tooltip("شاخص:N"),
            alt.Tooltip("sum(مقدار):Q", format=".1%")
        ]
    )
    .properties(height=420)
)

st.altair_chart(chart_health, use_container_width=True)
st.markdown("---")

# =========================
# نمودار 4: مقایسه کلی شاخص‌ها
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
    .mark_bar(cornerRadiusTopLeft=8, cornerRadiusTopRight=8)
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
# Footer پایانی مدیریتی
# =========================
st.markdown("<br>", unsafe_allow_html=True)
st.markdown("""
<div style="
    background-color: #1B1F2B;
    padding: 24px;
    border-radius: 12px;
    text-align: center;
    color: #B0BEC5;
    font-size: 16px;
    font-weight: 500;
    margin-top: 24px;
">
✅ تحلیل کامل شد | تمامی شاخص‌های جمعیت، صنعت و سلامت شهرستان‌ها بررسی شد
</div>
""", unsafe_allow_html=True)
st.markdown("<br><br>", unsafe_allow_html=True)
