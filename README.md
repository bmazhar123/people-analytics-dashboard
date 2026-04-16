# People Analytics Dashboard

A Python-based multi-panel workforce analytics dashboard that gives HR leadership a single-pane-of-glass view of workforce health — headcount, compensation equity, performance distribution, diversity metrics, and hiring trends.

## What it does

Generates a full 6-panel dashboard image from synthetic workforce data (600 employees), covering:

- **KPI cards** — Headcount, avg tenure, avg salary
- **Headcount by department** — Horizontal bar chart
- **Gender distribution** — Pie chart
- **Salary equity by department** — Box plots (detects compensation gaps)
- **Performance band distribution** — Exceeds / Meets / Partially Meets / Does Not Meet
- **Monthly hiring trend** — Time series with 3-month rolling average
- **Ethnicity breakdown** — Pie chart

## Quickstart

```bash
pip install pandas numpy matplotlib seaborn

python people_dashboard.py
# Output: output/people_dashboard.png

python people_dashboard.py --n 1200   # larger workforce
```

## Key skills demonstrated

- **Pandas** for workforce data modeling and aggregation
- **Matplotlib GridSpec** for complex multi-panel layout
- **Statistical patterns**: rolling averages, box plots, distribution analysis
- **People Analytics KPIs**: gender parity, compensation equity, performance bands, tenure analysis
- **Data storytelling**: designed for executive stakeholders, not just analysts

## Sample output

Running the script prints a text summary:

```
── Workforce Snapshot ──────────────────────────────────────────
  Headcount       : 600
  Avg Tenure      : 3.4 yrs
  Avg Base Salary : $125K
  % Exceeds Perf  : 20.0%
  % Female        : 43.2%
  New Hires (90d) : 47
```

And saves `output/people_dashboard.png`.
