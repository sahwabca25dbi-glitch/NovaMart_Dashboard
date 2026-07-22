import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import matplotlib.pyplot as plt

st.set_page_config(page_title="NovaMart Dashboard",page_icon="📊", layout="wide")

st.title("📊NovaMart Dashboard — Sahwa Thahseem")

@st.cache_data
def load_data():
    return pd.read_csv("data/novamart_clean.csv")

df = load_data()
#create discount band
def discount_band(x):
    if x == 0:
        return "None"
    elif x <= 0.15:
        return "1-15%"
    elif x <= 0.30:
        return "16-30%"
    else:
        return "31%+"

df["discount_band"] = df["discount"].apply(discount_band)
#sidebar Filters
st.sidebar.header("⚙️Filters")

category = st.sidebar.multiselect(
    "Category",
    sorted(df["category"].unique()),
    default=sorted(df["category"].unique())
)

band = st.sidebar.multiselect(
    "Discount Band",
    sorted(df["discount_band"].unique()),
    default=sorted(df["discount_band"].unique())
)

min_profit = st.sidebar.slider(
    "Minimum Profit",
    int(df["profit"].min()),
    int(df["profit"].max()),
    int(df["profit"].min())
)

filtered = df[
    (df["category"].isin(category)) &
    (df["discount_band"].isin(band)) &
    (df["profit"] >= min_profit)
]

#KPI cards
col1, col2, col3 = st.columns(3)

total_profit = filtered["profit"].sum()
avg_margin = filtered["profit_margin_pct"].mean()
loss_orders = (filtered["profit"] < 0).sum()

col1.metric("💰Total Profit", f"${total_profit:,.2f}")
col2.metric("📈Average Margin %", f"{avg_margin:.2f}%")
col3.metric("⚠️Loss-making Orders", loss_orders)

#Z score calculations
mean_sales = np.mean(filtered["sales"])
std_sales = np.std(filtered["sales"])

if std_sales != 0:
    filtered["z_score"] = (filtered["sales"] - mean_sales) / std_sales
else:
    filtered["z_score"] = 0

outliers = filtered[np.abs(filtered["z_score"]) > 2]

st.write(f"Number of Outlier Orders: {len(outliers)}")
if avg_margin < 10:
    st.error(f"Average Margin is only {avg_margin:.2f}%")

elif avg_margin < 20:
    st.warning(f"Average Margin is {avg_margin:.2f}%")

else:
    st.success(f"Excellent! Average Margin is {avg_margin:.2f}%")
#Scatter Plot
st.subheader("Sales vs Profit")
fig = px.scatter(
    filtered,
    x="sales",
    y="profit",
    color="category",
    hover_data=["discount_band"],
    title="Sales Vs Profit by Category"
)
#Bar Chart
st.plotly_chart(fig, use_container_width=True)
st.subheader("Average Margin % by Discount Band")
margin = filtered.groupby("discount_band")["profit_margin_pct"].mean()
st.bar_chart(margin)
st.subheader("Profit Share by Category")
profit_share = filtered.groupby("category")["profit"].sum().reset_index()

#Donut Chart
fig2 = px.pie(
    profit_share,
    names="category",
    values="profit",
    hole=0.5,
    title="Profit Share by Category"
)

#Line Chart
st.plotly_chart(fig2, use_container_width=True)
st.subheader("Monthly Profit")
monthly = filtered.groupby("order_month")["profit"].sum()
fig3, ax = plt.subplots(figsize=(9,4))
ax.plot(monthly.index, monthly.values, marker="o")
ax.set_ylabel("Profit")
ax.set_xlabel("Month")
st.pyplot(fig3)

csv = filtered.to_csv(index=False).encode("utf-8")

st.download_button(
    label="⬇️Download Filtered Data",
    data=csv,
    file_name="filtered_novamart.csv",
    mime="text/csv"
)