"""
Clean the raw Superstore dataset and produce Matplotlib analysis charts
plus a KPI summary JSON for reporting and dashboards.
"""

import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "data" / "raw" / "superstore_raw.csv"
CLEAN_PATH = ROOT / "data" / "cleaned" / "superstore_cleaned.csv"
KPI_PATH = ROOT / "data" / "cleaned" / "kpi_summary.json"
CHARTS_DIR = ROOT / "outputs" / "charts"


def discount_band(val: float) -> str:
    if val <= 0.0:
        return "0% (No Discount)"
    if val <= 0.20:
        return "1% - 20% (Low)"
    if val <= 0.40:
        return "21% - 40% (Medium)"
    return "41%+ (High)"


def clean_data(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    raw_rows = len(df)

    # 1. Remove exact duplicates
    df = df.drop_duplicates().copy()
    duplicates_removed = raw_rows - len(df)
    missing_before = int(df.isna().sum().sum())

    # 2. Standardize mixed date formats
    df["Order Date"] = pd.to_datetime(df["Order Date"], format="mixed", errors="coerce")
    df["Ship Date"] = pd.to_datetime(df["Ship Date"], format="mixed", errors="coerce")
    df = df.dropna(subset=["Order Date", "Ship Date"]).copy()

    # 3. Handle missing values
    df["Ship Mode"] = df["Ship Mode"].fillna(df["Ship Mode"].mode()[0])
    state_to_region = df.dropna(subset=["Region"]).groupby("State")["Region"].agg(lambda s: s.mode()[0]).to_dict()
    df["Region"] = df["Region"].fillna(df["State"].map(state_to_region)).fillna("West")
    df["Discount"] = df["Discount"].fillna(0.0).clip(0.0, 0.8)

    # Impute missing Profit using Sub-Category median margin
    df["_margin"] = np.where(df["Sales"] > 0, df["Profit"] / df["Sales"], np.nan)
    sub_margin = df.groupby("Sub-Category")["_margin"].transform("median").fillna(0.12)
    df["Profit"] = df["Profit"].fillna((df["Sales"] * sub_margin).round(2))
    df = df.drop(columns=["_margin"])

    # 4. Derived analytical columns
    df["Order Year"] = df["Order Date"].dt.year
    df["Order Month"] = df["Order Date"].dt.to_period("M").astype(str)
    df["Order Quarter"] = "Q" + df["Order Date"].dt.quarter.astype(str)
    df["Ship Days"] = (df["Ship Date"] - df["Order Date"]).dt.days.clip(lower=0)
    df["Profit Margin %"] = np.where(df["Sales"] > 0, (df["Profit"] / df["Sales"]) * 100.0, 0.0).round(2)
    df["Discount Level"] = df["Discount"].apply(discount_band)

    df = df.sort_values("Order Date").reset_index(drop=True)
    missing_after = int(df.isna().sum().sum())

    audit = {
        "raw_rows": raw_rows,
        "cleaned_rows": len(df),
        "duplicates_removed": duplicates_removed,
        "missing_values_before": missing_before,
        "missing_values_after": missing_after,
    }
    return df, audit


def generate_charts(df: pd.DataFrame) -> None:
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    plt.style.use("seaborn-v0_8-whitegrid")

    # 1. Sales & Profit by Category
    cat = df.groupby("Category")[["Sales", "Profit"]].sum().sort_values("Profit", ascending=False)
    ax = cat.plot(kind="bar", figsize=(8, 5), color=["#2563eb", "#10b981"])
    ax.set_title("Total Sales vs Profit by Category", fontsize=13, fontweight="bold")
    ax.set_ylabel("USD ($)")
    ax.set_xlabel("")
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "01_sales_profit_by_category.png", dpi=150)
    plt.close()

    # 2. Profit by Region
    reg = df.groupby("Region")[["Sales", "Profit"]].sum().sort_values("Profit", ascending=False)
    ax = reg.plot(kind="bar", figsize=(8, 5), color=["#3b82f6", "#059669"])
    ax.set_title("Sales & Profit by Region", fontsize=13, fontweight="bold")
    ax.set_ylabel("USD ($)")
    ax.set_xlabel("")
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "02_sales_profit_by_region.png", dpi=150)
    plt.close()

    # 3. Profit by Segment
    seg = df.groupby("Segment")[["Sales", "Profit"]].sum().sort_values("Profit", ascending=False)
    ax = seg.plot(kind="bar", figsize=(8, 5), color=["#6366f1", "#14b8a6"])
    ax.set_title("Sales & Profit by Customer Segment", fontsize=13, fontweight="bold")
    ax.set_ylabel("USD ($)")
    ax.set_xlabel("")
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "03_sales_profit_by_segment.png", dpi=150)
    plt.close()

    # 4. Profit by Discount Level
    order = ["0% (No Discount)", "1% - 20% (Low)", "21% - 40% (Medium)", "41%+ (High)"]
    disc = df.groupby("Discount Level")["Profit"].sum().reindex(order)
    colors = ["#10b981" if v >= 0 else "#ef4444" for v in disc.values]
    fig, ax = plt.subplots(figsize=(8.5, 5))
    ax.bar(disc.index, disc.values, color=colors)
    ax.axhline(0, color="#334155", linewidth=1)
    ax.set_title("Total Profit by Discount Level", fontsize=13, fontweight="bold")
    ax.set_ylabel("Profit ($)")
    plt.xticks(rotation=12)
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "04_profit_by_discount_level.png", dpi=150)
    plt.close()

    # 5. Monthly Sales & Profit Trend
    monthly = df.groupby("Order Month")[["Sales", "Profit"]].sum()
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.plot(monthly.index, monthly["Sales"], label="Sales", color="#2563eb", linewidth=2)
    ax.plot(monthly.index, monthly["Profit"], label="Profit", color="#10b981", linewidth=2)
    ax.set_title("Monthly Sales & Profit Trend", fontsize=13, fontweight="bold")
    ax.set_ylabel("USD ($)")
    ax.legend()
    step = max(1, len(monthly) // 12)
    ax.set_xticks(range(0, len(monthly), step))
    ax.set_xticklabels(monthly.index[::step], rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "05_monthly_trend.png", dpi=150)
    plt.close()

    # 6. Sub-Category Profitability
    sub = df.groupby("Sub-Category")["Profit"].sum().sort_values()
    colors = ["#ef4444" if v < 0 else "#10b981" for v in sub.values]
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.barh(sub.index, sub.values, color=colors)
    ax.axvline(0, color="#334155", linewidth=1)
    ax.set_title("Profit by Sub-Category", fontsize=13, fontweight="bold")
    ax.set_xlabel("Profit ($)")
    plt.tight_layout()
    plt.savefig(CHARTS_DIR / "06_profit_by_subcategory.png", dpi=150)
    plt.close()


def main() -> None:
    if not RAW_PATH.exists():
        raise FileNotFoundError(f"Raw dataset not found at {RAW_PATH}. Run generate_superstore_data.py first.")

    raw_df = pd.read_csv(RAW_PATH)
    clean_df, audit = clean_data(raw_df)

    CLEAN_PATH.parent.mkdir(parents=True, exist_ok=True)
    clean_df.to_csv(CLEAN_PATH, index=False)

    total_sales = float(clean_df["Sales"].sum())
    total_profit = float(clean_df["Profit"].sum())
    summary = {
        "audit": audit,
        "kpis": {
            "total_orders": int(len(clean_df)),
            "total_sales": round(total_sales, 2),
            "total_profit": round(total_profit, 2),
            "profit_margin_pct": round((total_profit / total_sales) * 100.0, 2) if total_sales else 0.0,
            "avg_discount_pct": round(float(clean_df["Discount"].mean()) * 100.0, 2),
            "loss_making_orders": int((clean_df["Profit"] < 0).sum()),
        },
    }
    KPI_PATH.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    generate_charts(clean_df)
    print(f"Cleaned dataset saved: {CLEAN_PATH} ({len(clean_df):,} rows)")
    print(f"KPI summary saved:     {KPI_PATH}")
    print(f"Charts saved in:       {CHARTS_DIR}")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
