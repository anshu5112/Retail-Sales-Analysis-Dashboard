# Power BI Desktop Setup Guide

Follow these steps to build the Power BI report using the cleaned dataset:

1. Open **Power BI Desktop**.
2. Click **Get Data → Text/CSV** and select `data/cleaned/superstore_cleaned.csv` (or paste `powerbi/power_query.m` into **Blank Query → Advanced Editor**).
3. Click **Load**.
4. In the **Modeling** tab, click **New Measure** and paste the DAX formulas from `powerbi/dax_measures.dax`.
5. Add **KPI Cards** across the top:
   - `Total Sales`
   - `Total Profit`
   - `Profit Margin %`
   - `Total Orders`
   - `Average Discount %`
6. Add **Slicers (Filters)** on the left or top bar:
   - `Category`
   - `Region`
   - `Segment`
   - `Discount Level`
   - `Order Year`
7. Add **Visuals**:
   - Clustered Bar Chart: **Profit by Category**
   - Clustered Column Chart: **Profit by Region**
   - Donut / Bar Chart: **Profit by Segment**
   - Column Chart with conditional formatting (green >= 0, red < 0): **Profit by Discount Level**
   - Line Chart: **Monthly Sales & Profit Trend** (`Order Month` on X-axis)
8. Save as `powerbi/Retail_Sales_Analysis_Dashboard.pbix`.
