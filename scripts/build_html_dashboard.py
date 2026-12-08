"""
Build a self-contained interactive HTML dashboard (outputs/dashboard.html)
with KPI cards and live filters by Category, Region, Segment, Discount Level, and Year.
Opens directly in any browser with zero server setup.
"""

import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN_PATH = ROOT / "data" / "cleaned" / "superstore_cleaned.csv"
OUT_HTML = ROOT / "outputs" / "dashboard.html"


def main() -> None:
    if not CLEAN_PATH.exists():
        raise FileNotFoundError(f"Cleaned dataset not found at {CLEAN_PATH}. Run clean_and_analyze.py first.")

    df = pd.read_csv(CLEAN_PATH)

    # Compact aggregated cube for instant browser-side filtering across all dimensions
    cube = (
        df.groupby(["Order Year", "Category", "Region", "Segment", "Discount Level"], as_index=False)
        .agg(
            orders=("Order ID", "count"),
            sales=("Sales", "sum"),
            profit=("Profit", "sum"),
            discount_sum=("Discount", "sum"),
        )
    )
    cube["sales"] = cube["sales"].round(2)
    cube["profit"] = cube["profit"].round(2)
    cube["discount_sum"] = cube["discount_sum"].round(4)

    records = cube.rename(
        columns={
            "Order Year": "y",
            "Category": "c",
            "Region": "r",
            "Segment": "s",
            "Discount Level": "d",
            "orders": "o",
            "sales": "sa",
            "profit": "p",
            "discount_sum": "ds",
        }
    ).to_dict(orient="records")

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Retail Sales Analysis Dashboard — Superstore</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.3/dist/chart.umd.min.js"></script>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif; }}
  body {{ background: #0f172a; color: #e2e8f0; padding: 24px; }}
  .wrap {{ max-width: 1320px; margin: 0 auto; }}
  h1 {{ font-size: 1.75rem; margin-bottom: 4px; color: #f8fafc; }}
  .sub {{ color: #94a3b8; font-size: 0.92rem; margin-bottom: 20px; }}
  .filters {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px; margin-bottom: 20px; background: #1e293b; padding: 14px; border-radius: 12px; border: 1px solid #334155; }}
  .filters label {{ display: flex; flex-direction: column; gap: 6px; font-size: 0.8rem; color: #94a3b8; }}
  .filters select {{ background: #0f172a; color: #f8fafc; border: 1px solid #475569; border-radius: 8px; padding: 8px 10px; font-size: 0.9rem; }}
  .kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 14px; margin-bottom: 22px; }}
  .kpi {{ background: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 16px; }}
  .kpi .lbl {{ font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.05em; color: #94a3b8; }}
  .kpi .val {{ font-size: 1.55rem; font-weight: 700; margin-top: 6px; color: #f8fafc; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(420px, 1fr)); gap: 18px; }}
  .card {{ background: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 16px; }}
  .card h2 {{ font-size: 1rem; margin-bottom: 12px; color: #f1f5f9; }}
  canvas {{ max-height: 300px; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>Retail Sales Analysis Dashboard</h1>
  <p class="sub">Superstore Dataset (~10,000 Cleaned Orders) · Filter by Category, Region, Segment, Discount Level &amp; Year</p>

  <div class="filters">
    <label>Category <select id="fCat"></select></label>
    <label>Region <select id="fReg"></select></label>
    <label>Segment <select id="fSeg"></select></label>
    <label>Discount Level <select id="fDisc"></select></label>
    <label>Year <select id="fYear"></select></label>
  </div>

  <div class="kpis">
    <div class="kpi"><div class="lbl">Total Sales</div><div class="val" id="kSales">$0</div></div>
    <div class="kpi"><div class="lbl">Total Profit</div><div class="val" id="kProfit">$0</div></div>
    <div class="kpi"><div class="lbl">Profit Margin</div><div class="val" id="kMargin">0%</div></div>
    <div class="kpi"><div class="lbl">Total Orders</div><div class="val" id="kOrders">0</div></div>
    <div class="kpi"><div class="lbl">Avg Discount</div><div class="val" id="kDisc">0%</div></div>
  </div>

  <div class="grid">
    <div class="card"><h2>Profit by Category</h2><canvas id="cCat"></canvas></div>
    <div class="card"><h2>Profit by Region</h2><canvas id="cReg"></canvas></div>
    <div class="card"><h2>Profit by Segment</h2><canvas id="cSeg"></canvas></div>
    <div class="card"><h2>Profit by Discount Level</h2><canvas id="cDisc"></canvas></div>
  </div>
</div>

<script>
const DATA = {json.dumps(records)};
const fmtUSD = (n) => '$' + Math.round(n).toLocaleString();
const uniq = (k) => ['All', ...Array.from(new Set(DATA.map(x => x[k]))).sort()];
const fill = (id, vals) => {{
  const el = document.getElementById(id);
  el.innerHTML = vals.map(v => `<option value="${{v}}">${{v}}</option>`).join('');
  el.addEventListener('change', render);
}};

fill('fCat', uniq('c'));
fill('fReg', uniq('r'));
fill('fSeg', uniq('s'));
fill('fDisc', ['All', '0% (No Discount)', '1% - 20% (Low)', '21% - 40% (Medium)', '41%+ (High)']);
fill('fYear', uniq('y'));

const charts = {{}};
function drawBar(id, labels, values) {{
  const colors = values.map(v => v >= 0 ? '#10b981' : '#ef4444');
  if (charts[id]) charts[id].destroy();
  charts[id] = new Chart(document.getElementById(id), {{
    type: 'bar',
    data: {{ labels, datasets: [{{ label: 'Profit ($)', data: values.map(v => Math.round(v)), backgroundColor: colors, borderRadius: 6 }}] }},
    options: {{
      plugins: {{ legend: {{ display: false }} }},
      scales: {{
        x: {{ ticks: {{ color: '#cbd5e1' }}, grid: {{ color: '#334155' }} }},
        y: {{ ticks: {{ color: '#cbd5e1' }}, grid: {{ color: '#334155' }} }}
      }}
    }}
  }});
}}

function groupSum(rows, key, order) {{
  const map = {{}};
  rows.forEach(r => {{ map[r[key]] = (map[r[key]] || 0) + r.p; }});
  const labels = order ? order.filter(k => k in map) : Object.keys(map).sort();
  return [labels, labels.map(k => map[k])];
}}

function render() {{
  const fc = fCat.value, fr = fReg.value, fs = fSeg.value, fd = fDisc.value, fy = fYear.value;
  const rows = DATA.filter(x =>
    (fc === 'All' || x.c === fc) &&
    (fr === 'All' || x.r === fr) &&
    (fs === 'All' || x.s === fs) &&
    (fd === 'All' || x.d === fd) &&
    (fy === 'All' || String(x.y) === fy)
  );
  const sales = rows.reduce((a, x) => a + x.sa, 0);
  const profit = rows.reduce((a, x) => a + x.p, 0);
  const orders = rows.reduce((a, x) => a + x.o, 0);
  const discSum = rows.reduce((a, x) => a + x.ds, 0);

  kSales.textContent = fmtUSD(sales);
  kProfit.textContent = fmtUSD(profit);
  kMargin.textContent = (sales ? (profit / sales * 100) : 0).toFixed(2) + '%';
  kOrders.textContent = orders.toLocaleString();
  kDisc.textContent = (orders ? (discSum / orders * 100) : 0).toFixed(1) + '%';

  drawBar('cCat', ...groupSum(rows, 'c'));
  drawBar('cReg', ...groupSum(rows, 'r'));
  drawBar('cSeg', ...groupSum(rows, 's'));
  drawBar('cDisc', ...groupSum(rows, 'd', ['0% (No Discount)', '1% - 20% (Low)', '21% - 40% (Medium)', '41%+ (High)']));
}}
render();
</script>
</body>
</html>
"""

    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"Interactive HTML dashboard saved: {OUT_HTML}")


if __name__ == "__main__":
    main()
