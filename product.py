import streamlit as st
import pandas as pd
import numpy as np
from PIL import Image
import matplotlib.pyplot as plt
from datetime import datetime

# Load image (optional)
try:
    image = Image.open("supermarket.png")
    st.image(image, caption="Discover Your Best-Selling Products!", use_container_width=True)
except:
    pass

# Page config
st.set_page_config(page_title="🛒 Top Selling Products", layout="wide")
st.title("Top Selling Products Analysis")

# Instruction
st.markdown("Upload your sales CSV file. Required columns: **Order Date**, **Item Type**, **Units Sold**, and **Unit Price**")

# File upload
uploaded_file = st.file_uploader("📤 Upload Sales Data (.csv)", type=["csv"])

# Load and process data
def load_data(file):
    df = pd.read_csv(file)
    df["Order Date"] = pd.to_datetime(df["Order Date"])
    df = df.sort_values("Order Date")
    df["Revenue"] = df["Units Sold"] * df["Unit Price"]
    return df

# Aggregation function
def aggregate_data(df, period, metric, top_n):
    if period == "Daily":
        df["Period"] = df["Order Date"].dt.date
    elif period == "Weekly":
        df["Period"] = df["Order Date"].dt.to_period("W").apply(lambda r: r.start_time)
    else:  # Monthly
        df["Period"] = df["Order Date"].dt.to_period("M").astype(str)

    agg_col = "Revenue" if metric == "Total Revenue" else "Units Sold"
    grouped = df.groupby(["Period", "Item Type"])[agg_col].sum().reset_index()
    grouped = grouped.sort_values(["Period", agg_col], ascending=[True, False])

    return grouped.groupby("Period").head(top_n)

# Main app
if uploaded_file:
    df = load_data(uploaded_file)

    st.sidebar.header("🛠️ Filter Options")
    period = st.sidebar.selectbox("🕒 Group By Period", ["Daily", "Weekly", "Monthly"])
    metric = st.sidebar.radio("📏 Measure By", ["Total Revenue", "Total Quantity"])
    top_n = st.sidebar.slider("🔝 Top N Products", 3, 20, 5)

    result = aggregate_data(df, period, metric, top_n)

    for p in result["Period"].unique():
        st.subheader(f"{period} - {p}")
        temp_df = result[result["Period"] == p]

        st.dataframe(temp_df.reset_index(drop=True))

        # Plot bar chart
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.bar(temp_df["Item Type"], temp_df[metric.replace("Total ", "")])
        ax.set_title(f"Top {top_n} Products - {metric}")
        ax.set_xlabel("Item Type")
        ax.set_ylabel(metric)
        plt.xticks(rotation=45)
        st.pyplot(fig)
