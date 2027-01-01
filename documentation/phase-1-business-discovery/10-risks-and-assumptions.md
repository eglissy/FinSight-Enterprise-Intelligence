# Risks, Assumptions & Key Decisions — FinSight Enterprise Intelligence

**Document ID**: `FS-P1-10`  
**Status**: Phase 1 Draft — Pending Approval  
**Company Scenario**: NEXORA GLOBAL *(Fictional Multinational Enterprise)*

---

## 1. Project Risk Register

| Risk ID | Category | Risk Description | Likelihood | Impact | Concrete Mitigation Strategy |
| :--- | :--- | :--- | :---: | :---: | :--- |
| `RSK-01` | **Data** | No single public dataset cleanly contains 100k+ B2B sales transactions *plus* reconciled departmental OpEx, financial budgets, and supplier COGS. | High | High | Follow the research-first Hybrid Data Strategy in Phase 2: evaluate public datasets first, then combine public benchmarks/backbone with transparently labeled, seed-reproducible synthetic supplementary tables calibrated to realistic financial ratios. |
| `RSK-02` | **Analytical / Financial** | Grain mismatch between daily `FactSales` and monthly `FactExpenses` / `FactBudget` causes misleading daily budget numbers or join fan-out (double counting). | Medium | Critical | Keep separate Fact tables connected through Conformed Dimensions (`DimDate` at Month-Start for monthly facts), verify row counts before/after every SQL join, and guard daily visuals in DAX. |
| `RSK-03` | **Analytical / Financial** | Inverted variance polarity (e.g., showing OpEx overspend in green because Actual > Budget) or averaging row-level margins. | Medium | High | Enforce `05-kpi-catalog.md` polarity rules, ratio-of-sums formulas, and dual encoding (`▲`/`▼` + `Fav`/`Unfav` labels) across every SQL view, Excel check, and DAX measure. |
| `RSK-04` | **Forecasting** | Forecasting models appear artificially accurate due to data leakage or overly smooth synthetic series, undermining portfolio credibility. | Medium | Medium | Include realistic noise, seasonality, and business events in data design; strictly evaluate forecasts on an **out-of-sample holdout period** (e.g., train FY2022–FY2024, test FY2025) and report honest MAPE, WAPE, and Bias. |
| `RSK-05` | **Design / UX** | Dashboard pages become overcrowded or slip into generic, cluttered styling that violates enterprise financial design standards. | Medium | Medium | Strictly enforce `documentation/design-system.md`, require the 10-step Design Review Gate before building major pages, and produce **3 Executive Dashboard alternatives** with pros/cons before choosing the final design. |
| `RSK-06` | **Tooling / Environment** | Local PostgreSQL installation, Power BI Desktop Npgsql connector setup, or `.pbip` preview settings cause setup friction on Windows. | Medium | Low | Validate local PostgreSQL + Power BI connectivity early in Phase 4/5 with a tiny smoke-test table before loading full 100k+ tables; keep clear setup documentation. |
| `RSK-07` | **Scope / Learning** | Trying to master SQL, PostgreSQL, Power Query, DAX, Python forecasting, and corporate finance all at once leads to overwhelm or skipped verification. | Medium | Medium | Follow the 16-week, 11-phase milestone structure with small verifiable deliverables, Albanian conceptual coaching, and mandatory approval gates—never jumping ahead. |
| `RSK-08` | **Portfolio Ethics** | A recruiter or reviewer misunderstands NEXORA GLOBAL's simulated dataset as real corporate data. | Low | Critical | Place unmistakable **Simulated / Synthetic Portfolio Data** disclosures in every dataset README, SQL schema header, Power BI page footer, and executive report header. |

---

## 2. Documented Project & Financial Assumptions

These baseline assumptions govern Phase 1 and will be re-verified during Phase 2 (Data Research):

1. **Fictional Entity Scope**: **NEXORA GLOBAL** is a fictional multinational B2B Industrial & Commercial Technology Group with 3 Business Units, 6 Departments, and 8 Countries across 3 Regions (North America, EMEA, APAC).
2. **Reporting Currency**: All financial figures in the warehouse and Power BI will be consolidated in **USD (`$`)** for clean multi-country P&L roll-ups. *(If multi-currency source transactions are introduced in Phase 2, an explicit `DimExchangeRate` or documented FX conversion rule will be added before modeling.)*
3. **Fiscal Calendar**: Standard calendar fiscal year (**January 1 – December 31**, Q1–Q4) covering 4 historical years (planned: **FY2022–FY2025**) plus a 12-month forward projection (**FY2026**).
4. **Management Accounting Focus**: FinSight models an executive **Management P&L** (Revenue, COGS, Gross Profit, Operating Expenses by Department/Account, Operating Profit/EBIT, and Management Net Profit). External statutory GAAP/IFRS balance-sheet consolidation and local tax filings are outside Phase 1–11 scope unless explicitly added later.
5. **Storage Sign Convention**: Revenue, COGS, and Operating Expense amounts are stored as **positive magnitudes** (`NUMERIC(18,2)`), with returns/credits clearly identified and P&L deductions applied explicitly in SQL/DAX formulas.
6. **Scenario Modeling Simplification**: Module 5 What-If scenarios assume COGS scales proportionally with Volume Growth and Cost Inflation, pure Pricing changes flow directly to Revenue/Gross Profit (with optional price-elasticity assumption documented in Phase 8), and OpEx adjusts via the OpEx Optimization/Expansion lever.
7. **Tooling Availability**: Assumes access to a Windows machine capable of running **Microsoft Power BI Desktop** (free), **PostgreSQL** (free), **Microsoft Excel**, **Python**, and **Git/GitHub**.

---

## 3. Summary of Key Decisions Requiring Your Approval Before Phase 2

Before moving to **Phase 2: Data Research**, please confirm or adjust these five foundational choices:

| # | Decision | Recommended Proposal | Alternative(s) |
| :--- | :--- | :--- | :--- |
| **1** | **NEXORA GLOBAL Industry Profile** | B2B Industrial & Commercial Technology Group (Hardware + Enterprise Software/Cloud + Aftermarket Services) across 8 countries & 3 regions. | Pure Retail/E-commerce; Consumer Goods/FMCG; Manufacturing only. |
| **2** | **Historical Time Horizon** | **4 Full Fiscal Years** (FY2022–FY2025, 48 months) + **12-Month Forward Forecast** (FY2026), calendar fiscal year (Jan–Dec). | 3 Years (FY2023–FY2025); Non-calendar fiscal year (e.g., Apr–Mar). |
| **3** | **Star Schema Additions** | Include `DimAccount` (for true sorted P&L statements), `DimBusinessUnit`, `DimScenario`, and `FactForecast` alongside the core 3 facts & 6 dimensions you outlined. | Strictly limit to the initial 3 facts & 6 dimensions (harder to sort P&L matrices and persist backtested forecasts). |
| **4** | **Reporting Currency** | Unified **USD (`$`)** consolidation across all 8 countries. | Multi-currency source tables with an additional FX conversion table (`FactFXRates`). |
| **5** | **Data Acquisition Path** | Research public datasets first in Phase 2, then propose either a **Hybrid (Public + Calibrated Synthetic Supplementary)** or **Benchmark-Calibrated Synthetic** dataset at 120k–180k sales transactions for your approval. | Force a single unmodified public dataset (even if OpEx/Budgets/Suppliers are missing). |
