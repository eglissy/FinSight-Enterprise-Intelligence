# Portfolio Case Study & Career Showcase — FinSight Enterprise Intelligence

**Document ID**: `FS-P11-01`  
**Target Roles**: Business Intelligence Analyst · Financial Data Analyst · Data Analyst · Junior BI Analyst  
**Repository**: `https://github.com/eglissy/FinSight-Enterprise-Intelligence`

> **Portfolio Transparency Note**: **NEXORA GLOBAL** is a fictional multinational B2B industrial-technology enterprise built using deterministic, benchmark-calibrated simulated ERP data (`seed=42`, grounded in verified FY2024 public filings from Schneider Electric, Rockwell Automation, and Honeywell). Always state this clearly in interviews—hiring managers respect transparent data engineering and methodological rigor far more than vague claims.

---

## 1. Executive Case Study (2-Minute Recruiter Read)

### The Business Challenge
Executive and FP&A teams at **NEXORA GLOBAL** (3 regions, 8 countries, 3 business units, 6 departments, 2,400 B2B customers, 48 SKUs, 24 suppliers) relied on fragmented regional spreadsheets with inconsistent P&L definitions, unverified totals, and no forward forecasting or scenario-modeling capability.

### The Architecture & Solution
I architected and delivered **FinSight Enterprise Intelligence**, an end-to-end enterprise BI and financial analytics platform:
1. **Six-Dimension Data Quality Audit & ETL (Python + Excel)**: Audited `150,220` raw sales lines, `4,620` expense lines, and `6,912` budget lines against an independent `1,177`-row anomaly ground-truth log—achieving **`100.00%` Recall & Precision** while keeping `data/01_raw/` bit-for-bit immutable (`12/12` SHA-256 matches) and proving **`$0.00` unexplained variance** in a live-formula Excel reconciliation workbook.
2. **Kimball Star Schema Data Warehouse (PostgreSQL 19.0 + SQL)**: Designed and populated `finsight_dw` (`staging` → `dw` → `mart`) with 9 conformed dimensions, 4 fact tables (`fact_sales`, `fact_expenses`, `fact_budget`, `fact_forecast`), strict PK/FK/CHECK constraints, 21 B-tree indexes, and 8 analytical CTE/Window-Function SQL mart views—passing `8/8` SQL reconciliation gates (`$0.00` variance, zero 7-way join fan-out).
3. **Enterprise Semantic Model & 5 Power BI Dashboards (PBIP / TMDL / DAX)**: Engineered a pure Star Schema semantic model (`22` tables, `21` active single-direction relationships, **`132` explicit DAX measures**) across **5 executive & analytical dashboards** (`Executive Overview`, `Financial Performance`, `Customer & Product`, `Financial Forecasting`, `Strategic Scenarios`) plus a `QA Reconciliation` page—achieving live **three-way `$0.00` reconciliation (`PostgreSQL = Excel = Power BI`)**.
4. **Backtested Forecasting & Interactive What-If Scenarios (Python + DAX)**: Evaluated 3 candidate time-series models on a strict unseen `FY2025` holdout split (`Train FY2022–FY2024 → Test FY2025`), beating the Seasonal Naive benchmark (**`2.53%` Rev WAPE**, **`1.59%` OpEx WAPE**, **`6.81%` Net Profit WAPE**), and embedded 4 interactive Power BI What-If levers (`Volume`, `Pricing`, `COGS`, `OpEx`) with `+1%` Tornado sensitivity analysis.
5. **Executive Decision Impact (C-Suite Reporting)**: Surfaced actionable insights in CFO Monthly Close and Q4 QBR briefings—isolating a **`-697 bps` dual-supplier hardware COGS shock** (`SUP-001` & `SUP-004`), **`~500 bps` discounting leakage in France (`10.5%`) & UK (`9.3%`)**, and proving that **`+1%` realized pricing (`+$2.11M` Net Profit) delivers `2.0×` the profit impact of `+1%` volume and `3.8×` OpEx cuts**.

---

## 2. Ready-to-Use CV / Resume Bullet Points

Pick 3–4 bullets tailored to each job description:

- **End-to-End BI Architecture**: Designed and delivered **FinSight Enterprise Intelligence**, a 6-module enterprise Power BI & PostgreSQL analytics platform (`149,880` cleaned B2B transactions, `$847.95M` 4-year simulated revenue) featuring a pure Kimball Star Schema (`22` tables, `21` active `1:*` relationships) and `132` explicit DAX measures verified to **`$0.00` three-way reconciliation** across PostgreSQL, Excel, and Power BI.
- **Data Quality & SQL Engineering**: Built an automated 6-dimension data quality audit and cleaning pipeline in Python & SQL, catching `1,177 / 1,177` (`100%` Recall/Precision) raw ERP anomalies across immutable raw/staging/quarantine layers and validating 8 analytical PostgreSQL CTE/Window-Function mart views with zero join fan-out.
- **Financial Analytics & Commercial Insights**: Built executive P&L variance, departmental OpEx, and commercial margin dashboards in Power BI (`PBIP`/`TMDL`), diagnosing a **`-698 bps` supplier COGS shock** across two semiconductor/actuator vendors and **`~500 bps` discounting leakage** in France & UK.
- **Time-Series Forecasting & Scenario Modeling**: Implemented deterministic Python ETS forecasting with unseen 12-month holdout backtesting (`2.53%` Revenue WAPE beating `2.76%` Seasonal Naive) and interactive Power BI DAX What-If scenario modeling (`Best / Base / Worst` + Tornado sensitivity showing `+1%` pricing drives `+$2.11M` Net Profit, `2.0×` volume).

---

## 3. Ready-to-Paste LinkedIn Portfolio Post

> **Built an End-to-End Enterprise BI & Financial Intelligence Platform: FinSight (`Power BI · DAX · PostgreSQL · SQL · Python · Excel`)**
>
> Over the past several weeks, I challenged myself to move beyond toy single-table dashboards and architect a full corporate BI platform for a fictional multinational industrial-tech group (**NEXORA GLOBAL** — benchmark-calibrated synthetic data, `seed=42`, transparently labeled throughout):
>
> - **Data Quality First**: Audited 150K+ raw ERP records across 6 dimensions (`100%` recall/precision against a ground-truth anomaly log, `$0.00` unexplained variance in an Excel control-total workbook).
> - **PostgreSQL Star Schema**: Built `staging → dw → mart` layers (`9` conformed dimensions, `4` facts, `8` analytical SQL views, `0` join fan-out).
> - **5 Native Power BI Dashboards (`132` DAX Measures)**: Executive Overview (with Net Profit Waterfall Bridge), 18-Account Financial Performance P&L, Customer & Product Margin Diagnostics, Backtested Financial Forecasting (`2.53%` unseen holdout WAPE beating Seasonal Naive), and an Interactive What-If Strategic Scenario Simulator.
> - **Real Business Findings**: Isolated a `-698 bps` dual-supplier COGS shock, uncovered `~500 bps` margin erosion from France/UK discounting, and quantified via Tornado sensitivity that `+1%` pricing (`+$2.11M` Net Profit) is `2×` more powerful than volume growth.
>
> Full architecture, SQL scripts, TMDL/DAX semantic model, live Power BI screenshots, and executive CFO/QBR reports are open on GitHub:
> `https://github.com/eglissy/FinSight-Enterprise-Intelligence`
>
> `#BusinessIntelligence #PowerBI #DAX #PostgreSQL #FinancialAnalytics #DataAnalytics #SQL #PortfolioProject`
