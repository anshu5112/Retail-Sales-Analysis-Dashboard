# Retail Sales Analysis Dashboard

**Tech Stack:** Python · Pandas · Matplotlib · Streamlit · Power BI · GitHub

An end-to-end retail analytics project built on a ~10,000-order Superstore dataset. It demonstrates data cleaning, exploratory data analysis, static Matplotlib reporting, an interactive web dashboard, and a Power BI Desktop reporting package.

---

## Key Highlights
- **Data Cleaning (`scripts/clean_and_analyze.py`)**:
  - Starts from ~10,200 raw orders (`data/raw/superstore_raw.csv`) containing exact duplicates, mixed date formats (`YYYY-MM-DD`, `MM/DD/YYYY`, `DD-Mon-YYYY`), and missing values.
  - Removes duplicates, standardizes `Order Date` and `Ship Date`, imputes missing values (`Ship Mode`, `Region` via state lookup, `Discount`, and `Profit` via sub-category median margin), and creates derived features (`Profit Margin %`, `Discount Level`, `Order Year`, `Order Month`, `Order Quarter`, `Ship Days`).
- **Visual Analysis (`outputs/charts/`)**:
  - High-resolution Matplotlib PNG charts comparing Sales & Profit by Category, Region, Segment, Discount Level, Sub-Category, and Monthly Trends.
- **Interactive Dashboards**:
  - **Standalone HTML Dashboard (`outputs/dashboard.html`)**: Opens directly in any browser with live filters and KPI cards.
  - **Streamlit App (`dashboard/app.py`)**: Interactive Python dashboard with multi-select filters, KPI cards, charts, and order preview table.
  - **Power BI Package (`powerbi/`)**: Ready-to-use DAX measures (`dax_measures.dax`), Power Query M script (`power_query.m`), and setup guide (`powerbi_setup_guide.md`).

---

## Project Structure
```text
retail-sales-analysis-dashboard/
├── data/
│   ├── raw/superstore_raw.csv
│   └── cleaned/
│       ├── superstore_cleaned.csv
│       └── kpi_summary.json
├── scripts/
│   ├── generate_superstore_data.py
│   ├── clean_and_analyze.py
│   └── build_html_dashboard.py
├── dashboard/
│   └── app.py
├── outputs/
│   ├── charts/
│   └── dashboard.html
├── powerbi/
│   ├── dax_measures.dax
│   ├── power_query.m
│   └── powerbi_setup_guide.md
├── requirements.txt
└── README.md
```

---

## How to Run

```powershell
# 1. Install dependencies
pip install -r requirements.txt

# 2. Generate ~10,200 raw Superstore orders (with duplicates, mixed dates & nulls)
python scripts/generate_superstore_data.py

# 3. Clean data (~10,000 orders) & generate Matplotlib charts + KPI JSON
python scripts/clean_and_analyze.py

# 4. Build the standalone interactive HTML dashboard
python scripts/build_html_dashboard.py
```

### Open the Dashboard
- **Browser (zero setup):** Open `outputs/dashboard.html`.
- **Streamlit:**
  ```powershell
  streamlit run dashboard/app.py
  ```
- **Power BI Desktop:** Follow `powerbi/powerbi_setup_guide.md` using `data/cleaned/superstore_cleaned.csv`.
