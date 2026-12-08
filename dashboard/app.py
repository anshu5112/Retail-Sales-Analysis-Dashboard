"""
Interactive Retail Sales Analysis Dashboard (Streamlit).
Run with: streamlit run dashboard/app.py
"""

from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Retail Sales Analysis Dashboard", page_icon="📊", layout="wide")

ROOT = Path(__file__).resolve().parents[1]
CLEAN_PATH = ROOT / "data" / "cleaned" / "superstore_cleaned.csv"


@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(CLEAN_PATH, parse_dates=["Order Date", "Ship Date"])
    return df


def main() -> None:
    st.title("Retail Sales Analysis Dashboard — Superstore")
    st.caption("Cleaned ~10,000-order Superstore dataset · Filter by Category, Region, Segment, Discount Level, and Year")

    if not CLEAN_PATH.exists():
        st.error("Cleaned dataset not found. Run `python scripts/generate_superstore_data.py` and `python scripts/clean_and_analyze.py` first.")
        return

    df = load_data()

    # Sidebar filters
    st.sidebar.header("Filters")
    categories = st.sidebar.multiselect("Category", sorted(df["Category"].unique()), default=sorted(df["Category"].unique()))
    regions = st.sidebar.multiselect("Region", sorted(df["Region"].unique()), default=sorted(df["Region"].unique()))
    segments = st.sidebar.multiselect("Segment", sorted(df["Segment"].unique()), default=sorted(df["Segment"].unique()))
    disc_order = ["0% (No Discount)", "1% - 20% (Low)", "21% - 40% (Medium)", "41%+ (High)"]
    discounts = st.sidebar.multiselect("Discount Level", disc_order, default=disc_order)
    years = st.sidebar.multiselect("Order Year", sorted(df["Order Year"].unique()), default=sorted(df["Order Year"].unique()))

    filtered = df[
        df["Category"].isin(categories)
        & df["Region"].isin(regions)
        & df["Segment"].isin(segments)
        & df["Discount Level"].isin(discounts)
        & df["Order Year"].isin(years)
    ]

    # KPI Cards
    total_sales = filtered["Sales"].sum()
    total_profit = filtered["Profit"].sum()
    margin = (total_profit / total_sales * 100.0) if total_sales else 0.0
    avg_discount = (filtered["Discount"].mean() * 100.0) if len(filtered) else 0.0

    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Total Sales", f"${total_sales:,.0f}")
    k2.metric("Total Profit", f"${total_profit:,.0f}")
    k3.metric("Profit Margin", f"{margin:.2f}%")
    k4.metric("Total Orders", f"{len(filtered):,}")
    k5.metric("Avg Discount", f"{avg_discount:.1f}%")

    st.divider()

    if filtered.empty:
        st.warning("No orders match the selected filters.")
        return

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Profit by Category")
        st.bar_chart(filtered.groupby("Category")["Profit"].sum())
    with c2:
        st.subheader("Profit by Region")
        st.bar_chart(filtered.groupby("Region")["Profit"].sum())

    c3, c4 = st.columns(2)
    with c3:
        st.subheader("Profit by Segment")
        st.bar_chart(filtered.groupby("Segment")["Profit"].sum())
    with c4:
        st.subheader("Profit by Discount Level")
        disc_s = filtered.groupby("Discount Level")["Profit"].sum().reindex(disc_order).fillna(0)
        fig, ax = plt.subplots(figsize=(6, 3.6))
        colors = ["#10b981" if v >= 0 else "#ef4444" for v in disc_s.values]
        ax.bar(disc_s.index, disc_s.values, color=colors)
        ax.axhline(0, color="#334155", linewidth=1)
        ax.set_ylabel("Profit ($)")
        plt.xticks(rotation=15, fontsize=8)
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    st.subheader("Monthly Sales & Profit Trend")
    monthly = filtered.groupby("Order Month")[["Sales", "Profit"]].sum()
    st.line_chart(monthly)

    with st.expander("Preview Filtered Orders (Top 100)"):
        st.dataframe(filtered.head(100), use_container_width=True)


if __name__ == "__main__":
    main()
