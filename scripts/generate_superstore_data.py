"""
Generate a realistic ~10,200-row dummy Superstore retail sales dataset.
Intentionally includes ~200 duplicates, mixed date formats, and missing values
so the cleaning pipeline demonstrates real-world data preparation.
"""

from pathlib import Path
import numpy as np
import pandas as pd

SEED = 42
BASE_ORDERS = 10_000
DUPLICATE_ROWS = 200

ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "data" / "raw" / "superstore_raw.csv"

CATALOG = {
    "Technology": [
        ("Phones", 260, 0.22),
        ("Accessories", 95, 0.28),
        ("Machines", 520, 0.16),
        ("Copiers", 680, 0.34),
    ],
    "Furniture": [
        ("Chairs", 240, 0.14),
        ("Tables", 340, 0.06),
        ("Bookcases", 210, 0.08),
        ("Furnishings", 65, 0.24),
    ],
    "Office Supplies": [
        ("Binders", 42, 0.26),
        ("Paper", 28, 0.36),
        ("Storage", 130, 0.18),
        ("Art", 24, 0.30),
        ("Appliances", 150, 0.22),
        ("Labels", 16, 0.38),
        ("Envelopes", 22, 0.35),
        ("Fasteners", 14, 0.32),
        ("Supplies", 55, 0.12),
    ],
}

REGIONS = {
    "West": ["California", "Washington", "Oregon", "Arizona", "Colorado"],
    "East": ["New York", "Pennsylvania", "Ohio", "Massachusetts", "Virginia"],
    "Central": ["Texas", "Illinois", "Michigan", "Minnesota", "Indiana"],
    "South": ["Florida", "Georgia", "North Carolina", "Tennessee", "Alabama"],
}

SEGMENTS = ["Consumer", "Corporate", "Home Office"]
SEGMENT_PROBS = [0.52, 0.30, 0.18]
SHIP_MODES = ["Standard Class", "Second Class", "First Class", "Same Day"]
SHIP_PROBS = [0.60, 0.20, 0.15, 0.05]
DISCOUNT_CHOICES = [0.0, 0.05, 0.10, 0.15, 0.20, 0.30, 0.40, 0.50, 0.60]
DISCOUNT_PROBS = [0.46, 0.05, 0.09, 0.07, 0.16, 0.06, 0.05, 0.04, 0.02]


def format_mixed_date(dt: pd.Timestamp, rng: np.random.Generator) -> str:
    """Emit mixed date formats to simulate messy source exports."""
    r = rng.random()
    if r < 0.72:
        return dt.strftime("%Y-%m-%d")
    if r < 0.88:
        return dt.strftime("%m/%d/%Y")
    return dt.strftime("%d-%b-%Y")


def main() -> None:
    rng = np.random.default_rng(SEED)
    RAW_PATH.parent.mkdir(parents=True, exist_ok=True)

    categories = list(CATALOG.keys())
    cat_probs = [0.22, 0.23, 0.55]
    region_names = list(REGIONS.keys())
    region_probs = [0.32, 0.28, 0.23, 0.17]

    start_date = pd.Timestamp("2021-01-01")
    end_date = pd.Timestamp("2024-12-31")
    total_days = (end_date - start_date).days

    rows = []
    for i in range(1, BASE_ORDERS + 1):
        # Slight seasonality boost in Q4
        day_offset = int(rng.integers(0, total_days + 1))
        order_dt = start_date + pd.Timedelta(days=day_offset)

        ship_mode = rng.choice(SHIP_MODES, p=SHIP_PROBS)
        ship_lag = {
            "Same Day": 0,
            "First Class": int(rng.integers(1, 3)),
            "Second Class": int(rng.integers(2, 5)),
            "Standard Class": int(rng.integers(4, 8)),
        }[ship_mode]
        ship_dt = order_dt + pd.Timedelta(days=ship_lag)

        category = rng.choice(categories, p=cat_probs)
        sub_list = CATALOG[category]
        sub_name, base_price, base_margin = sub_list[int(rng.integers(0, len(sub_list)))]

        region = rng.choice(region_names, p=region_probs)
        state = rng.choice(REGIONS[region])
        segment = rng.choice(SEGMENTS, p=SEGMENT_PROBS)

        quantity = int(rng.integers(1, 10))
        discount = float(rng.choice(DISCOUNT_CHOICES, p=DISCOUNT_PROBS))
        unit_price = max(5.0, base_price * rng.lognormal(0.0, 0.35))
        gross_sales = unit_price * quantity
        sales = round(gross_sales * (1.0 - discount), 2)

        # Realistic margin compression as discount rises
        effective_margin = base_margin - (discount * 0.95) + rng.normal(0.0, 0.06)
        if region == "Central" and category == "Furniture":
            effective_margin -= 0.05
        profit = round(sales * effective_margin, 2)

        rows.append(
            {
                "Order ID": f"US-{order_dt.year}-{100000 + i}",
                "Order Date": format_mixed_date(order_dt, rng),
                "Ship Date": format_mixed_date(ship_dt, rng),
                "Ship Mode": ship_mode,
                "Customer ID": f"CUST-{int(rng.integers(1000, 3500))}",
                "Segment": segment,
                "Region": region,
                "State": state,
                "Category": category,
                "Sub-Category": sub_name,
                "Sales": sales,
                "Quantity": quantity,
                "Discount": discount,
                "Profit": profit,
            }
        )

    df = pd.DataFrame(rows)

    # Inject controlled missing values (~1.5% across selected columns)
    for col, rate in [("Ship Mode", 0.008), ("Region", 0.006), ("Discount", 0.010), ("Profit", 0.005)]:
        mask = rng.random(len(df)) < rate
        df.loc[mask, col] = np.nan

    # Inject exact duplicate rows
    dup_idx = rng.choice(df.index, size=DUPLICATE_ROWS, replace=False)
    df = pd.concat([df, df.loc[dup_idx]], ignore_index=True)
    df = df.sample(frac=1.0, random_state=SEED).reset_index(drop=True)

    df.to_csv(RAW_PATH, index=False)
    print(f"Generated raw dataset: {RAW_PATH} ({len(df):,} rows)")


if __name__ == "__main__":
    main()
