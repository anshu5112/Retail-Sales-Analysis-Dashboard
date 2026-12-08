# Retail Sales Analysis Dashboard

**Tech Stack:** Python · Pandas · Matplotlib · Streamlit · Power BI

**Live demo:** [retail-sales-analysis-dashboard.streamlit.app](https://retail-sales-analysis-dashboard-i3fmgajris7yrixybvxyik.streamlit.app/)

An end-to-end retail sales analytics pipeline and interactive dashboard built on a ~10,000-order Superstore dataset. The project is structured so a reviewer can trace every step from messy raw data to business insights, static charts, an interactive web dashboard, and a Power BI reporting layer.

---

## Architecture & Data Flow

```text
scripts/generate_superstore_data.py
        │  creates ~10,200 realistic orders (with duplicates, mixed dates & nulls)
        ▼
data/raw/superstore_raw.csv
        │
        ▼
scripts/clean_and_analyze.py
        ├──► data/cleaned/superstore_cleaned.csv   (10,000 clean rows, 20 columns)
        ├──► data/cleaned/kpi_summary.json         (cleaning audit + headline KPIs)
        └──► outputs/charts/*.png                  (6 Matplotlib analysis charts)
        │
        ├──► scripts/build_html_dashboard.py ──► outputs/dashboard.html  (zero-setup browser dashboard)
        ├──► dashboard/app.py                ──► Streamlit interactive web app
        └──► powerbi/                        ──► DAX measures + Power Query M script for Power BI Desktop
```

---

## Why Each Folder & File Exists

| Path | Purpose | Why it is designed this way |
| :--- | :--- | :--- |
| `scripts/generate_superstore_data.py` | Generates reproducible dummy Superstore data (`SEED = 42`). | Injects real-world data issues (200 duplicates, 3 date formats, missing values) so the cleaning pipeline is verifiable instead of a no-op. |
| `scripts/clean_and_analyze.py` | Cleans the raw CSV, computes derived metrics, exports `kpi_summary.json`, and saves 6 Matplotlib charts. | Separates data preparation from presentation so every downstream tool (HTML, Streamlit, Power BI) reads the exact same cleaned truth. |
| `scripts/build_html_dashboard.py` | Pre-aggregates a compact cube and builds `outputs/dashboard.html`. | Allows anyone reviewing the repo to open an interactive dashboard in a browser without installing Python or running a server. |
| `dashboard/app.py` | Interactive Streamlit app with multi-select filters, KPI cards, charts, and order preview. | Demonstrates a live Python-native BI interface backed by `superstore_cleaned.csv`. |
| `powerbi/dax_measures.dax` | Core DAX measures (`Total Sales`, `Total Profit`, `Profit Margin %`, `Loss Making Orders`, etc.). | Keeps business logic explicit and version-controlled in Git instead of locked inside a binary `.pbix` file. |
| `powerbi/power_query.m` | Power Query M ingestion & schema typing script. | Uses a placeholder `CsvFilePath` parameter so there are no hardcoded local machine paths. |
| `powerbi/powerbi_setup_guide.md` | Step-by-step instructions to assemble the Power BI report. | Lets any reviewer reproduce the exact Power BI layout in minutes. |

---

## Data Cleaning Rules & Audit Summary

When `scripts/clean_and_analyze.py` runs on `data/raw/superstore_raw.csv`:
1. **Deduplication:** Drops exact duplicate rows (`10,200 → 10,000` orders).
2. **Date Normalization:** Parses mixed formats (`YYYY-MM-DD`, `MM/DD/YYYY`, `DD-Mon-YYYY`) into ISO dates using `pd.to_datetime(..., format="mixed")`.
3. **Missing Value Strategy:**
   - `Ship Mode`: filled with the column mode.
   - `Region`: inferred from `State` mapping before falling back to a default.
   - `Discount`: filled with `0.0` and clipped to `[0.0, 0.8]`.
   - `Profit`: imputed from each `Sub-Category`'s median profit margin so profitability distributions stay realistic.
4. **Feature Engineering:** Adds `Order Year`, `Order Month`, `Order Quarter`, `Ship Days`, `Profit Margin %`, and `Discount Level` (`0%`, `1% - 20%`, `21% - 40%`, `41%+`).

**Verified Run Results (`data/cleaned/kpi_summary.json`):**
- **Orders:** `10,000` (`200` duplicates removed, `305 → 0` missing values across the unique orders)
- **Total Sales:** `$7,502,678.77`
- **Total Profit:** `$803,680.38` (`10.71%` profit margin)
- **Average Discount:** `12.59%` (`2,422` loss-making orders)

---

## Quick Start

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the full pipeline
python scripts/generate_superstore_data.py
python scripts/clean_and_analyze.py
python scripts/build_html_dashboard.py
```

### Viewing the Dashboards
- **Browser (no server needed):** open `outputs/dashboard.html`.
- **Streamlit:**
  ```bash
  streamlit run dashboard/app.py
  ```
- **Power BI Desktop:** follow `powerbi/powerbi_setup_guide.md` and point `powerbi/power_query.m` to your local `data/cleaned/superstore_cleaned.csv`.
