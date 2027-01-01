# Business Questions Catalog — FinSight Enterprise Intelligence

**Document ID**: `FS-P1-03`  
**Status**: Phase 1 Draft — Pending Approval  
**Company Scenario**: NEXORA GLOBAL *(Fictional Multinational Enterprise)*

> **Consulting Principle**: Every chart, table, and KPI in FinSight must exist to answer a concrete business question from this catalog. If a proposed visualization does not answer one of these questions, it will not be built.

---

## 1. Executive Business Intelligence Questions (CEO / Board / CFO)

| ID | Business Question | Decision Supported | Primary Visual / Metric |
| :--- | :--- | :--- | :--- |
| `BQ-01` | How are total Revenue, Gross Profit, Operating Expenses, and Net Profit trending compared to Budget and Prior Year? | Overall corporate health check and strategic course correction. | Executive KPI Strip + Monthly P&L Trend |
| `BQ-02` | Are we growing profitably—is Revenue growth translating into Gross Margin and Net Margin expansion, or is margin eroding? | Balance between top-line growth push and margin protection. | Revenue vs. Margin % Trend + Margin `bps` Delta |
| `BQ-03` | Which regions and business units contributed the most to net profit growth or shortfall this period? | Executive capital allocation and regional accountability. | Variance Bridge (Waterfall) / BU Contribution Bar |
| `BQ-04` | Is NEXORA GLOBAL on track to meet its full-year financial targets based on YTD attainment? | Early intervention before Q4 close. | YTD Attainment `%` vs. Annual Budget |

---

## 2. Financial Performance Analytics Questions (CFO / FP&A / Department Heads)

| ID | Business Question | Decision Supported | Primary Visual / Metric |
| :--- | :--- | :--- | :--- |
| `BQ-05` | Where are the largest dollar and percentage variances between Actuals and Budget across our P&L statement? | Prioritize FP&A deep dives and monthly variance reviews. | Structured P&L Matrix (`Actual`, `Budget`, `Var $`, `Var %`) |
| `BQ-06` | Which departments are over or under their operating expense budgets, and are overruns driven by fixed or variable costs? | Departmental cost governance and hiring/spend freezes. | Departmental OpEx vs. Budget Variance Bar |
| `BQ-07` | How is our cost structure (COGS % and OpEx % of Revenue) evolving over time—are we achieving operating leverage as revenue scales? | Cost efficiency benchmarking and margin planning. | Stacked Cost Structure Trend / OpEx Ratio % |
| `BQ-08` | Which specific expense categories (Payroll, Marketing, R&D, Supply Chain, G&A) show unusual spikes or structural drift? | Audit anomalies and renegotiate recurring spend. | Expense Trend & Category Breakdown |

---

## 3. Customer & Product Intelligence Questions (VP Sales / Product / Commercial Ops)

| ID | Business Question | Decision Supported | Primary Visual / Metric |
| :--- | :--- | :--- | :--- |
| `BQ-09` | How concentrated is our revenue—what share comes from our Top 10 and Top 20 customers? | Mitigate key-account churn and revenue concentration risk. | Customer Pareto (80/20) Curve + Top-10 Share KPI |
| `BQ-10` | Which customer segments (Enterprise, Mid-Market, SMB/Distributor) generate the highest revenue vs. the highest gross margin? | Refine commercial targeting, pricing tiers, and sales incentives. | Segment Revenue vs. Gross Margin Comparison |
| `BQ-11` | Which products and business units drive strong revenue but dilute overall gross margin (high volume, low profit)? | Product rationalization, repricing, or discounting controls. | Product Revenue vs. Margin Scatter / Ranked Table |
| `BQ-12` | Which suppliers account for the highest share of COGS, and where is rising unit cost compressing product margins? | Supplier renegotiation and dual-sourcing strategy. | Supplier Cost Exposure & Margin Impact Table |
| `BQ-13` | How do regional markets compare in revenue scale, YoY growth rate, and profitability? | Market expansion vs. regional turnaround focus. | Country/Region Performance Matrix & Ranked Bar |

---

## 4. Financial Forecasting Questions (CFO / FP&A Lead)

| ID | Business Question | Decision Supported | Primary Visual / Metric |
| :--- | :--- | :--- | :--- |
| `BQ-14` | Based on historical trends and seasonal cycles, what are projected Revenue and Operating Expenses for the next 12 months? | Cash planning, budget setting, and capacity planning. | Historical + 12M Forecast Line Chart (with Confidence Band) |
| `BQ-15` | Which months consistently exhibit seasonal peaks or troughs across regions and business units? | Inventory staging, working capital planning, and quota phasing. | Seasonal Index Chart / Multi-Year Monthly Overlay |
| `BQ-16` | How accurate have our forecasting models been against actual results (MAPE, WAPE), and do we have systematic optimistic or pessimistic bias? | Build executive trust in forecasts and calibrate model selection. | Forecast vs. Actual Backtest + Accuracy Scorecard |

---

## 5. Strategic Scenario Analysis Questions (Executive Committee / Strategy / CFO)

| ID | Business Question | Decision Supported | Primary Visual / Metric |
| :--- | :--- | :--- | :--- |
| `BQ-17` | What happens to Net Profit and Net Margin under **Best, Base, and Worst Case** assumptions? | Board risk appetite assessment and contingency planning. | Best / Base / Worst Comparison Table & Clustered Bar |
| `BQ-18` | If supplier/COGS costs rise by 5%–10%, what pricing increase or OpEx optimization is required to protect our target Net Margin? | Proactive pricing strategy and cost-reduction targets. | Interactive What-If Sliders + Dynamic P&L Bridge |
| `BQ-19` | Which financial lever—revenue volume growth, pricing, COGS reduction, or OpEx optimization—delivers the largest net profit impact per 1% improvement? | Focus management effort on highest-leverage value drivers. | Sensitivity / Tornado Analysis Visual |

---

## 6. Executive Reporting Questions (Board / Senior Leadership)

| ID | Business Question | Decision Supported | Primary Visual / Metric |
| :--- | :--- | :--- | :--- |
| `BQ-20` | What are the top 3 financial wins, top 3 risks, and top 3 recommended executive actions for this month/quarter? | Fast, aligned leadership decision-making during monthly/quarterly reviews. | Monthly & Quarterly Executive Reports (Narrative + Scorecard) |
