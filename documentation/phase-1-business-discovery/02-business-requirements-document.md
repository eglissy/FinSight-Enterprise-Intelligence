# Business Requirements Document (BRD) — FinSight Enterprise Intelligence

**Document ID**: `FS-P1-02`  
**Status**: Phase 1 Draft — Pending Approval  
**Company Scenario**: NEXORA GLOBAL *(Fictional Multinational Enterprise)*  
**Primary BI Platform**: Microsoft Power BI, PostgreSQL, SQL, Excel

---

## 1. Purpose & Scope

This Business Requirements Document (BRD) defines the functional requirements, non-functional quality standards, governance constraints, and scope boundaries for **FinSight Enterprise Intelligence**. Every downstream schema, SQL query, DAX measure, Power BI page, and executive report must trace back to a requirement in this document.

### 1.1 In Scope
- Six analytical BI and financial modules delivered in **Microsoft Power BI** backed by a **PostgreSQL** Star Schema data warehouse.
- Six-dimension data quality validation and documented cleaning pipelines.
- Standardized, reconciled KPI catalog with explicit DAX and SQL definitions.
- Statistical revenue/expense forecasting with formal accuracy evaluation (MAPE, WAPE, Bias) and interactive strategic scenario analysis (Best / Base / Worst Case).
- Standardized Excel financial validation workbooks and professional English executive reporting templates (monthly & quarterly).
- Full GitHub portfolio documentation.

### 1.2 Explicitly Out of Scope
- **No custom web application** (no React/Next.js/Flask frontend or API server); Power BI is the primary analytical interface.
- **No real-time streaming / ERP write-back**: FinSight is an analytical reporting and decision-support environment (batch/periodic refresh cadence).
- **No statutory tax filing or audited GAAP/IFRS external legal filings**: FinSight focuses on internal management accounting (FP&A, P&L performance, operational BI).
- **No fabricated or undisclosed synthetic claims**: Any synthetic/simulated data must be clearly labeled everywhere it appears.

---

## 2. Functional Requirements by Module

### Module 1: Executive Business Intelligence (`FR-EXEC`)

| Req ID | Requirement Description | Priority | Target Deliverable |
| :--- | :--- | :--- | :--- |
| `FR-EXEC-01` | Display consolidated executive headline KPIs: Revenue, Gross Profit, Gross Margin %, Operating Expenses, Net Profit, Net Profit Margin %, and Revenue Growth (YoY & MoM/QoQ). | Must Have | Executive Dashboard KPI Strip |
| `FR-EXEC-02` | Provide comparison baselines (vs. Budget and vs. Prior Year) with polarity-aware favorable/unfavorable indicators (`▲`/`▼` + accessible green/red). | Must Have | Executive Dashboard |
| `FR-EXEC-03` | Enable global executive filtering by Fiscal Year, Quarter/Month, Region/Country, and Business Unit with synchronized slicers and a Reset Filters control. | Must Have | Global Slicer Bar |
| `FR-EXEC-04` | Provide a visual monthly Revenue & Profitability trend alongside a high-level P&L variance bridge (Budget to Actual Net Profit). | Must Have | Executive Dashboard |
| `FR-EXEC-05` | Pass the **Three-Alternatives Executive Design Review Gate** (3 distinct visual mockups with pros/cons) prior to building the final Power BI Executive Dashboard. | Must Have | Phase 6 Design Review |

### Module 2: Financial Performance Analytics (`FR-FIN`)

| Req ID | Requirement Description | Priority | Target Deliverable |
| :--- | :--- | :--- | :--- |
| `FR-FIN-01` | Deliver a structured, drillable **P&L Statement Matrix** (Revenue → COGS → Gross Profit → OpEx by category → Operating Profit/EBITDA → Net Profit) comparing Actual, Budget, Prior Year, Variance `$`, and Variance `%` / `bps`. | Must Have | Financial Performance Page |
| `FR-FIN-02` | Provide **Budget vs. Actual Variance Analysis** across Business Units, Regions, and Departments with explicit Favorable/Unfavorable classification (cost under-budget = Favorable). | Must Have | Variance Analysis Page |
| `FR-FIN-03` | Support **Operating Expense & Cost Structure Analysis** by Department, Cost Category (Fixed vs. Variable, Payroll, Marketing, R&D, Logistics, G&A), and OpEx-to-Revenue ratio trends. | Must Have | Cost & Departmental Page |
| `FR-FIN-04` | Reconcile all Power BI financial totals (`Revenue`, `COGS`, `OpEx`, `Net Profit`, `Budget`) 100% against PostgreSQL control totals and Excel audit schedules. | Must Have | QA Reconciliation Log |

### Module 3: Customer & Product Intelligence (`FR-CP`)

| Req ID | Requirement Description | Priority | Target Deliverable |
| :--- | :--- | :--- | :--- |
| `FR-CP-01` | Segment customers by tier (Enterprise, Mid-Market, SMB/Distributor) and RFM / value band, showing Revenue, Gross Profit, Margin %, Order Count, and Average Revenue per Customer (ARPC). | Must Have | Customer Intelligence Page |
| `FR-CP-02` | Calculate **Customer Concentration Risk** (Top 10 / Top 20 customer revenue share %, Pareto 80/20 curve) to alert leadership to key-account dependency. | Must Have | Customer Intelligence Page |
| `FR-CP-03` | Evaluate **Product & Business Unit Profitability** (Revenue, Units, Unit Cost, Gross Profit, Gross Margin %, Supplier cost link) to identify margin leaders and margin diluters. | Must Have | Product Intelligence Page |
| `FR-CP-04` | Provide **Geographic Performance Analysis** across Regions and Countries (Revenue, Growth, Margin %, Product/Segment mix) using clean comparative visuals (bars/matrices; restrained map only if analytically helpful). | Must Have | Geographic Analysis View |

### Module 4: Financial Forecasting (`FR-FCST`)

| Req ID | Requirement Description | Priority | Target Deliverable |
| :--- | :--- | :--- | :--- |
| `FR-FCST-01` | Generate 12-month forward **Revenue and Operating Expense Forecasts** incorporating historical trend and monthly seasonality. | Must Have | Python/SQL Forecast Output + `FactForecast` |
| `FR-FCST-02` | Extract and visualize **Seasonality Patterns** (monthly seasonal indices / YoY monthly overlays) to separate calendar effects from true operational momentum. | Must Have | Forecasting Page |
| `FR-FCST-03` | Track **Forecast vs. Actual Performance** on a holdout test period (backtesting) and compute formal accuracy metrics: **MAPE**, **WAPE**, and **Forecast Bias %**. | Must Have | Forecast Accuracy Scorecard |
| `FR-FCST-04` | Document forecasting methodology, model assumptions, and model limitations clearly so executives understand confidence ranges. | Must Have | Forecasting Documentation |

### Module 5: Strategic Scenario Analysis (`FR-SCEN`)

| Req ID | Requirement Description | Priority | Target Deliverable |
| :--- | :--- | :--- | :--- |
| `FR-SCEN-01` | Provide interactive **What-If Parameters** in Power BI allowing executives to test changes in: Revenue Growth (`%`), Pricing Adjustment (`%`), COGS / Supplier Cost Inflation (`%`), and OpEx Optimization (`%`). | Must Have | Scenario Modeling Page |
| `FR-SCEN-02` | Compare **Best Case, Base Case, and Worst Case** financial outcomes side-by-side (Revenue, Gross Profit, OpEx, Net Profit, Net Margin %, and Delta vs. Base Case). | Must Have | Scenario Comparison Matrix & Bridge |
| `FR-SCEN-03` | Clearly separate **Baseline Actuals/Forecast** from **Simulated Scenario Outputs** visually and via explicit titles/badges so simulated projections are never mistaken for actuals. | Must Have | Scenario Modeling Page |

### Module 6: Executive Reporting (`FR-RPT`)

| Req ID | Requirement Description | Priority | Target Deliverable |
| :--- | :--- | :--- | :--- |
| `FR-RPT-01` | Produce a standardized **Monthly Financial Performance Report** (1–2 page executive memo) following the Pyramid Principle (Bottom Line Up Front). | Must Have | Monthly Report Artifact |
| `FR-RPT-02` | Produce a comprehensive **Quarterly Business Review (QBR) Report** covering P&L performance, segment/product insights, forecast outlook, and scenario risks. | Must Have | Quarterly Report Artifact |
| `FR-RPT-03` | Every business finding and strategic recommendation must cite exact reconciled figures, variance drivers, and quantified business impact. | Must Have | Executive Reporting Pack |

---

## 3. Non-Functional Requirements (`NFR`)

| ID | Category | Standard / Requirement |
| :--- | :--- | :--- |
| `NFR-01` | **Analytical Accuracy** | 0.00% unexplained reconciliation variance between PostgreSQL warehouse totals, Excel audit totals, and Power BI displayed measures. |
| `NFR-02` | **Data Integrity** | All datasets must pass the 6-dimension Data Quality Audit (`data-quality-audit` skill) before entering the warehouse. |
| `NFR-03` | **Design System Compliance** | 100% adherence to [documentation/design-system.md](../design-system.md) (Navy `#14243A` / `#203954`, Teal `#14B8A6` / `#0F766E`, WCAG AA contrast, tabular numbers, consistent spacing, zero decorative clutter). |
| `NFR-04` | **Model Performance** | Star Schema design (`1:*` single-direction relationships, explicit DAX measures, integer surrogate keys, dedicated `DimDate`) ensuring sub-2-second interactive visual response at 100,000+ rows. |
| `NFR-05` | **Usability & Clarity** | Every page answers clearly defined business questions, limits top KPIs to 4–6 cards, avoids overcrowded visuals, and uses colorblind-safe directional arrows (`▲`/`▼`). |
| `NFR-06` | **Documentation & Reproducibility** | All SQL scripts, DAX measures, data cleaning rules, KPI formulas, and synthetic-data disclosures must be versioned in GitHub and documented in professional English. |
| `NFR-07` | **Verification Rigor** | HTML wireframes require browser visual verification; Power BI deliverables require direct verification of actual report pages, filters, and DAX outputs (never treating HTML as finished Power BI). |

---

## 4. Requirements Traceability Matrix (High-Level)

| Project Module | Primary Fact Tables | Core Dimensions | Target Phases |
| :--- | :--- | :--- | :--- |
| 1. Executive BI | `FactSales`, `FactExpenses`, `FactBudget` | `DimDate`, `DimGeography`, `DimProduct` (BU) | Phases 5, 6 |
| 2. Financial Performance | `FactSales`, `FactExpenses`, `FactBudget` | `DimDate`, `DimDepartment`, `DimGeography`, `DimAccount` | Phases 5, 7 |
| 3. Customer & Product | `FactSales` | `DimDate`, `DimCustomer`, `DimProduct`, `DimSupplier`, `DimGeography` | Phases 5, 7 |
| 4. Financial Forecasting | `FactSales`, `FactExpenses`, `FactForecast` | `DimDate`, `DimGeography`, `DimDepartment`, `DimProduct` (BU) | Phase 8 |
| 5. Strategic Scenarios | `FactForecast` + Power BI What-If Parameters | `DimDate`, `DimScenario`, `DimProduct` (BU) | Phase 8 |
| 6. Executive Reporting | Validated outputs from Modules 1–5 | All Conformed Dimensions | Phase 9 |
