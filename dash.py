import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import matplotlib.pyplot as plt

st.set_page_config(page_title="NovaMart Dashboard", page_icon="📊", layout="wide")
st.title("📊 NovaMart Dashboard - Sahwa Thahseem")

@st.cache_data
def load_data():
    return pd.read_csv("data/novamart_clean.csv")

df = load_data()

# Create Discount Band
df["discount_band"] = pd.cut(
    df["discount"],
    bins=[-0.01, 0, 0.15, 0.30, 1],
    labels=["None", "1-15%", "16-30%", "31%+"]
)

# Sidebar Filters
st.sidebar.header("Filters")

category = st.sidebar.multiselect(
    "Category",
    df["category"].unique(),
    default=df["category"].unique()
)

band = st.sidebar.multiselect(
    "Discount Band",
    df["discount_band"].unique(),
    default=df["discount_band"].unique()
)

min_profit = st.sidebar.slider(
    "Minimum Profit",
    float(df["profit"].min()),
    float(df["profit"].max()),
    float(df["profit"].min())
)

filtered = df[
    (df["category"].isin(category)) &
    (df["discount_band"].isin(band)) &
    (df["profit"] >= min_profit)
]

# KPI Cards
col1, col2, col3 = st.columns(3)

total_profit = filtered["profit"].sum()
avg_margin = (filtered["profit"].sum() / filtered["sales"].sum()) * 100
loss_orders = (filtered["profit"] < 0).sum()

col1.metric("Total Profit", f"{total_profit:,.2f}")
col2.metric("Average Margin %", f"{avg_margin:.2f}%")
col3.metric("Loss-making Orders", loss_orders)

# Scatter Plot
fig = px.scatter(
    filtered,
    x="sales",
    y="profit",
    color="category",
    title="Sales vs Profit"
)
st.plotly_chart(fig, use_container_width=True)

# Bar Chart
margin = filtered.groupby("discount_band")["profit_margin_pct"].mean()
st.subheader("Average Margin % by Discount Band")
st.bar_chart(margin)

# Pie Chart
profit_share = filtered.groupby("category")["profit"].sum()

fig2, ax = plt.subplots()
ax.pie(
    profit_share,
    labels=profit_share.index,
    autopct="%1.1f%%"
)
ax.set_title("Profit Share by Category")
st.pyplot(fig2)

# Z-score Alert
z = (filtered["sales"] - filtered["sales"].mean()) / filtered["sales"].std()
outliers = (abs(z) > 2).sum()

st.write(f"Outlier Orders (|z| > 2): {outliers}")

if avg_margin < 10:
    st.error("Margin below 10%")
elif avg_margin < 20:
    st.warning("Margin between 10% and 20%")
else:
    st.success("Margin above 20%")

# Download Button
csv = filtered.to_csv(index=False).encode("utf-8")

st.download_button(
    "Download Filtered Data",
    csv,
    "filtered_data.csv",
    "text/csv"
)