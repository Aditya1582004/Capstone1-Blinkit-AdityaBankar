# Tableau Dashboard Specification

**Canvas:** 1200 × 768 · **Audience:** Regional Operations Director and city operations heads  
**SLA rule:** `delivery_minutes <= 10` · **Target:** 90% in every city  
**Data:** cleaned delivered orders from `orders_clean.csv`.

## C1. Exactly five worksheets

| Worksheet | Question answered | Chart type | Columns shelf | Rows shelf | Marks (colour) | Filters | Values shown |
|---|---|---|---|---|---|---|---|
| 1. SLA KPI | What is current compliance against target? | Big number / text KPI | None | None | KPI value; green at or above 90%, red below 90% | City | Compliance %, 90% target, delivered order count |
| 2. Weekly SLA | Is compliance improving or declining by week? | Line chart | Project week (calendar weeks 44–47 labelled weeks 1–4) | Compliance | Line by week; colour by selected city | City, week | Weekly compliance %, 90% reference line, delivered order count |
| 3. Day-part SLA | Which time of day misses the promise? | Bar chart | Day-part in required order | Compliance | Green at or above 90%, red below 90% | City | Compliance %, order count, late-order count |
| 4. Cluster SLA | Which clusters have the greatest excess late-order impact? | Horizontal bar chart | Cluster | Excess late orders | Green at or above 90% compliance, red below 90% | City, Top-N parameter | Compliance %, excess late orders, order count, rank |
| 5. Category SLA | Which product categories have the weakest compliance? | Horizontal bar chart | Category | Compliance | Green at or above 90%, red below 90% | City, category | Compliance %, delivered order count, late-order count |

## C2. Dashboard interactivity

- **City filter:** one filter with Mumbai and Bengaluru; apply to all five worksheets.
- **Top-N parameter:** integer parameter, current value **5**, minimum **3**, maximum **8**. It limits worksheet 4 to the top N clusters by excess late orders after the city filter is applied. Sort descending by excess late orders.
- **Annotation — mark (worksheet 1 KPI):** “Overall compliance: 84.26%, below the 90% target.” Refers to 16,659 on-time orders out of 19,772 delivered orders.
- **Annotation — point (worksheet 3 Evening mark):** “Evening compliance is 70.26% (2,197 late orders out of 7,387).” Refers to the Evening day-part.
- **Annotation — area (worksheet 2 weeks 1–4):** “Compliance declined from 86.51% in week 1 to 81.26% in week 4.” Refers to calendar weeks 44 and 47, respectively.

## C3. Layout and refresh

Placement order on the 1200 × 768 canvas:

1. **Header and selected City filter** — top 0–64 px; identifies the report and global context.
2. **SLA KPI worksheet** — 64–190 px; puts target status first.
3. **Weekly SLA and Day-part SLA worksheets** — 190–470 px; places trend and time-of-day diagnosis together.
4. **Cluster SLA worksheet** — 470–650 px; highlights the operational location pattern and Top-N control.
5. **Category SLA worksheet** — 650–768 px; completes the required category view.

**Refresh recommendation:** daily batch refresh. The review is a regional diagnostic over a four-week dataset, and a daily refresh is sufficient for management review; real-time refresh would add processing and maintenance cost without being required by this diagnostic or its source data.
