# FinSight Enterprise Intelligence

**Enterprise Business Intelligence & Financial Analytics Platform for NEXORA GLOBAL**

![Status](https://img.shields.io/badge/Release-v1.0.0%20Complete%20(All%2011%20Phases%20Verified)-16A34A)
[![FinSight QA & PBIP CI](https://github.com/eglissy/FinSight-Enterprise-Intelligence/actions/workflows/ci-qa.yml/badge.svg)](https://github.com/eglissy/FinSight-Enterprise-Intelligence/actions/workflows/ci-qa.yml)
![License: MIT](https://img.shields.io/badge/License-MIT-14243A)
![Primary BI](https://img.shields.io/badge/BI-Microsoft%20Power%20BI%20%7C%20DAX%20%7C%20Power%20Query-14B8A6)
![Warehouse](https://img.shields.io/badge/Data%20Warehouse-PostgreSQL%20Star%20Schema-203954)
![Analytics](https://img.shields.io/badge/Analytics-SQL%20%7C%20Excel%20%7C%20Python-475569)

> **Data & Scenario Notice**: **NEXORA GLOBAL** is a fictional multinational enterprise designed for the *FinSight Enterprise Intelligence* portfolio project. All datasets assembled from Phase 2 onward (public-grounded and/or calibrated synthetic supplementary data) are explicitly labeled as **Simulated / Synthetic Portfolio Data** and are never presented as real corporate financials.

---

## 1. Project Overview

**FinSight Enterprise Intelligence** is an end-to-end enterprise Business Intelligence and Financial Analytics platform architected for **NEXORA GLOBAL**, a fictional multinational B2B Industrial & Commercial Technology Group operating across **3 regions (8 countries)**, **3 business units**, and **6 departments**.

The project demonstrates production-grade BI consulting, dimensional data warehousing, financial analysis, forecasting, scenario modeling, and executive reporting—built specifically to showcase job-ready capabilities for **Business Intelligence Analyst**, **Data Analyst**, **Financial Data Analyst**, and **Junior BI Analyst** roles.

---

## 2. Business Objectives

1. **Establish a Single Source of Truth**: Replace fragmented regional spreadsheets with a reconciled PostgreSQL Star Schema warehouse and explicit DAX semantic layer.
2. **Accelerate Financial Visibility**: Provide C-suite and FP&A stakeholders with auditable P&L performance, Budget vs. Actual variance analysis (`$`, `%`, `bps`), and departmental OpEx governance.
3. **Expose Commercial & Margin Drivers**: Uncover customer concentration risk (Top-10 / Pareto 80/20), segment profitability, SKU margin leakage, and supplier COGS exposure.
4. **Enable Forward-Looking Decisions**: Deliver backtested 12-month revenue and expense forecasts (evaluated with MAPE, WAPE, and Bias) plus interactive **Best / Base / Worst Case** strategic scenario modeling.
5. **Deliver Decision-Ready Reporting**: Translate validated BI findings into institutional Monthly and Quarterly executive reports.

---

## 3. Core Analytical Modules (Features)

| Module | Scope & Capabilities | Target Status |
| :--- | :--- | :--- |
| **1. Executive Business Intelligence** | Revenue, Gross Profit, Net Profit, Profit Margins, Revenue Growth (YoY/MoM), Operating Expenses, Executive KPIs, P&L Variance Bridge. | Completed & Verified (Phase 6) |
| **2. Financial Performance Analytics** | Structured 18-Account P&L Statement, Budget vs. Actual, Polarity-Aware Variance Analysis, Cost Structure, Departmental OpEx, Operating Leverage. | Completed & Verified Live (Phase 7) |
| **3. Customer & Product Intelligence** | Customer Segmentation, ARPC, Top-10 Concentration, Product Category Profitability, Supplier COGS Shock (`-698 bps`), Country Discount Leakage. | Completed & Verified Live (Phase 7) |
| **4. Financial Forecasting** | 12-Month Revenue & Expense Forecasting (`FY2026`), Seasonality Decomposition (`1.313×` Dec), Holdout Backtesting (`2.53%` Rev WAPE). | Completed & Verified Live (Phase 8) |
| **5. Strategic Scenario Analysis** | Interactive Power BI What-If Parameters (Volume, Pricing, COGS, OpEx) + Best (`$57.5M`), Base (`$47.2M`) & Worst (`$35.4M`) Case + Tornado. | Completed & Verified Live (Phase 8) |
| **6. Executive Reporting** | Monthly Financial Performance Reports (`Dec 2025 / FY2025`), Quarterly Business Review (`Q4 FY2025 QBR`), Data-Backed Business Findings (`INS-01`–`INS-06`) & Strategic Recommendations. | Completed & Verified (Phase 9) |

---

## 4. Technology Stack

- **Primary BI & Modeling**: Microsoft Power BI, Power Query (M), DAX
- **Data Warehousing & Querying**: PostgreSQL, Analytical SQL (CTEs, Window Functions, Star Schema DDL/Views)
- **Financial Validation**: Microsoft Excel (Reconciliation Workbooks & Audit Schedules)
- **Targeted Analytics (Secondary)**: Python (Data Profiling, Reproducible Synthetic Calibration, Time-Series Forecasting & Backtesting)
- **Version Control & Governance**: Git & GitHub

*Architectural Principle*: Microsoft Power BI is the primary analytical interface—no unnecessary custom web application is built.

---

## 5. System Architecture

```mermaid
flowchart LR
    A["Public & Synthetic Sources (Raw)"] --> B["6-Dimension Data Quality Audit & Cleaning"]
    B --> C["PostgreSQL Warehouse (Star Schema: Facts & Dims)"]
    C --> D["Python Forecasting Engine (Backtested)"]
    D --> C
    C --> E["Power BI Semantic Model (Power Query + DAX)"]
    E --> F["6 Analytical Dashboard Modules"]
    C --> G["Excel Reconciliation & Audit Pack"]
    F --> H["Monthly & Quarterly Executive Reports"]
```

- Full conceptual Star Schema ERD, Enterprise Bus Matrix, and architectural trade-offs: [documentation/architecture.md](./documentation/architecture.md) and [07-proposed-architecture.md](./documentation/phase-1-business-discovery/07-proposed-architecture.md).

---

## 6. Repository Structure

```text
FinSight-Enterprise-Intelligence/
├── GEMINI.md                              # Permanent project constitution & AI workflow governance
├── README.md                              # Project overview & living portfolio homepage
├── CHANGELOG.md                           # Canonical release & milestone changelog
├── .gitignore                             # Security & repository hygiene rules
├── .agents/
│   ├── rules/                             # 5 specialized BI, Finance, Data Quality, Design & Doc rules
│   └── skills/                            # 6 reusable analytical & consulting workflow skills
├── powerbi/
│   ├── theme/finsight-theme.json          # Phase 5: FinSight Enterprise Power BI JSON Theme
│   ├── tmdl/                              # Phase 5: 3 TMDL scripts (12 tables, 16 rels, 59 DAX measures)
│   └── dax/finsight_measures.dax          # Phase 5: Human-readable DAX measure catalog
├── sql/
│   ├── 01_create_schemas.sql              # Phase 4: staging, dw, mart schemas
│   ├── 02_staging_tables.sql              # Phase 4: 12 typed staging tables
│   ├── 03_dw_dimensions.sql               # Phase 4: 9 Conformed Kimball Dimensions
│   ├── 04_dw_facts.sql                    # Phase 4: Fact tables, constraints & 16 FK indexes
│   ├── 05_analytical_marts.sql            # Phase 4: 6 analytical CTE/Window Function SQL views
│   └── 06_reconciliation_checks.sql       # Phase 4: 8-gate $0.00 SQL reconciliation QA suite
├── scripts/
│   ├── generator_config.json              # Benchmark-calibrated ERP generator config (seed=42)
│   ├── generate_nexora_erp_data.py        # Deterministic raw ERP data generator (150k+ rows)
│   ├── validate_phase2_generation.py      # Phase 2: 6-gate validation & SHA-256 reproducibility
│   ├── audit_raw_data_quality.py          # Phase 3: Independent 6-dimension raw data profiler
│   ├── clean_and_stage_data.py            # Phase 3: Immutable 01_raw -> 02_staging + quarantine ETL
│   ├── validate_phase3_cleaning.py        # Phase 3: Post-cleaning QA, 100% recall check & Excel builder
│   └── load_and_validate_postgres.ps1     # Phase 4: Secure PostgreSQL loader & 8-gate QA runner
├── excel/
│   ├── FinSight_Phase3_Control_Total_Reconciliation.xlsx       # Live-formula Data Quality Excel audit workbook
│   └── FinSight_FY2025_FY2026_Executive_Financial_Model.xlsx   # 4-sheet Executive P&L, What-If Simulator & Margin Diagnostics
├── data/
│   ├── 00_ground_truth/                   # Separate anomaly ground-truth log (1,177 rows) & QA JSON
│   ├── 01_raw/                            # Immutable raw CSVs (gitignored; reproducible via seed=42)
│   ├── 02_staging/                        # Cleaned staging CSVs (gitignored) + audit JSONs & quarantine
│   └── samples/                           # 50-row validated CSV samples for GitHub inspection
└── documentation/
    ├── design-system.md                   # FinSight visual identity, tokens, typography & Power BI rules
    ├── project-overview.md                # Living project overview
    ├── business-requirements.md           # Consolidated BRD & scope traceability
    ├── project-scope.md                   # In-scope / out-of-scope boundaries & company profile
    ├── architecture.md                    # System architecture & Star Schema overview
    ├── data-dictionary.md                 # Schema & column definitions (populated Phase 2–4)
    ├── data-quality-report.md             # 6-dimension audit evidence (populated Phase 3)
    ├── kpi-definitions.md                 # Master KPI glossary & formulas (41 KPIs defined)
    ├── financial-methodology.md           # P&L, polarity, basis points & reconciliation rules
    ├── sql-documentation.md               # PostgreSQL DDL, ETL & analytical SQL log (Phase 4)
    ├── dax-documentation.md               # DAX measure catalog & context notes (Phase 5)
    ├── forecasting-methodology.md         # Time-series models & accuracy evaluation (Phase 8)
    ├── business-insights.md               # Evidence-backed business findings (Phase 7–9)
    ├── technical-decisions.md             # Architecture Decision Records (ADRs) & trade-offs
    ├── testing-and-validation.md          # Reconciliation & QA test results (Phase 3–10)
    ├── project-progress.md                # Live milestone tracker (phase, status, validation, commits)
    ├── changelog.md                       # Detailed documentation & milestone change log
    ├── phase-1-business-discovery/        # Complete Phase 1 discovery deliverables (10 documents)
    ├── phase-2-data-research/             # Public dataset evaluation, benchmarks & baseline QA
    ├── phase-3-data-cleaning/             # Phase 3 data quality audit, cleaning & Excel recon index
    ├── phase-4-sql-warehouse/             # Phase 4 PostgreSQL Star Schema & 8-gate QA evidence
    ├── phase-5-powerbi-modeling/          # Phase 5 TMDL setup & 3-way reconciliation guide
    ├── phase-6-executive-dashboard/       # Phase 6 Executive Dashboard 3-alternatives design review
    ├── phase-7-financial-commercial/      # Phase 7 Modules 2 & 3 3-alternatives design review & mockups
    ├── phase-8-forecasting-scenarios/     # Phase 8 ETS backtest evidence, SQL QA & Modules 4–5 design review
    ├── phase-9-executive-reporting/       # Phase 9 CFO Monthly Report (Dec 2025) & Q4 FY2025 QBR
    └── phase-11-portfolio-prep/           # Phase 11 Portfolio Case Study, CV bullets & Interview Defense Guide
```

---

## 7. Project Progress

| Phase | Scope | Status | Progress |
| :--- | :--- | :--- | :---: |
| **Phase 0** | Workspace Optimization, Rules, Skills, Design System & Automated Git/Docs Setup | Completed & Verified | 100% |
| **Phase 1** | Business Discovery (Proposal, BRD, Questions, Stakeholders, KPI Catalog, Architecture, Roadmaps, Risks) | Completed & Approved | 100% |
| **Phase 2** | Data Research, Benchmark Calibration, Deterministic Raw Generation (`seed=42`, 150,220 rows) & SHA-256 Validation | Completed & Approved (6/6 Pass) | 100% |
| **Phase 3** | Data Cleaning & Quality (6-Dimension Audit, Cleaning & Quarantine Pipeline, 100% Recall/Precision, `$0.00` Excel Recon) | Completed & Approved (5/5 Pass) | 100% |
| **Phase 4** | SQL & Data Warehouse (PostgreSQL 19.0 `finsight_dw`, 9 Dims + 3 Facts, 16 Indexes, 6 Mart Views, `$0.00` Recon) | Completed & Approved (8/8 Pass) | 100% |
| **Phase 5** | Power BI Data Modeling (`14` TMDL tables, `16` pure `1:*` Star Schema rels, `67` DAX measures, Live 3-Way Reconciliation `$0.00` variance) | Completed & Verified (`QA-05` Pass) | 100% |
| **Phase 6** | Executive Dashboard (**Alternative A: Executive Boardroom** built in `.pbip`, verified live in Power BI Desktop `2.161`, 6 visual polish items resolved) | Completed & Verified (`QA-06` Pass) | 100% |
| **Phase 7** | Financial & Commercial Analytics (`Financial Performance` Alt 2A + `Customer & Product` Alt 3A verified live in Power BI Desktop, `86` DAX measures, `4` Verified Business Insights, Screenshots Archived) | Completed & Verified (`QA-06B` Pass) | 100% |
| **Phase 8** | Financial Forecasting & Strategic Scenario Analysis (`dw.fact_forecast` `$0.00` tie-out, `Financial Forecasting` Alt 4A + `Strategic Scenarios` Alt 5A verified live in Power BI Desktop, `132` DAX measures, Screenshots Archived) | Completed & Verified (`QA-07` Pass) | 100% |
| **Phase 9** | Executive Reporting (CFO Monthly Close Report `Dec 2025`, `Q4 FY2025 QBR` & `6` Audited Business Insights `INS-01`–`INS-06`) | Completed & Fact-Checked | 100% |
| **Phase 10** | Master Quality Assurance (`scripts/run_master_qa_audit.py`: `7/7` Gates PASS — PBIP, Screenshots, Zero Placeholders, Synthetic Disclosure, `$0.00` Tie-Out, Secrets, Hygiene) | Completed & Verified (`QA-08` Pass) | 100% |
| **Phase 11** | Portfolio Preparation (Executive Case Study, CV/LinkedIn Assets & 10-Question Technical Interview Defense Guide) | Completed (`v1.0.0`) | 100% |

Full live tracker with validation evidence and commit history: [documentation/project-progress.md](./documentation/project-progress.md).

---

## 8. Dashboard Screenshots & Visual Previews

### Module 1 — Executive Business Intelligence Dashboard (*Approved Alternative A: Executive Boardroom*)

Real Power BI Desktop (`2.161.851.0`) screenshot connected live to PostgreSQL `finsight_dw` (`149,880` cleaned sales lines, `$847,945,543.61` 4-year Net Revenue reconciled to `$0.00` variance against PostgreSQL and Excel):

![FinSight Executive Business Intelligence Dashboard in Microsoft Power BI Desktop](./documentation/screenshots/01-executive-dashboard-powerbi.png?v=2)

- **Analytical Purpose**: Gives the CEO, CFO, and Board an immediate 60-second view of consolidated Revenue (`$847.95M`), Gross Profit (`$409.06M` / `48.2%`), Operating Expenses (`$232.90M` / `27.5%`), EBIT (`$176.16M` / `20.8%`), Net Profit (`$133.77M` / `15.8%`), Monthly Revenue vs. Budget & Net Margin % (Teal secondary line), Budget-to-Actual Net Profit Waterfall Bridge (`$136.58M → $133.77M`), Business Unit profitability, and Regional performance.

### Module 2 — Financial Performance & P&L Variance Analytics (*Approved Alternative 2A: Institutional P&L Command*)

Real Power BI Desktop (`2.161.851.0`) screenshot verifying the complete 18-account P&L statement (`4000–7200`), departmental OpEx accountability (`Marketing +$0.40M` overrun vs. `HR/Sales/Ops` savings), and 4-year Cost Structure & Operating Leverage (`COGS % + OpEx % + EBIT % = 100%`, showing EBIT expansion `19.85% → 21.29%`):

![FinSight Financial Performance & P&L Variance Dashboard in Microsoft Power BI Desktop](./documentation/screenshots/02-financial-performance-powerbi.png?v=2)

### Module 3 — Customer, Product & Margin Diagnostics (*Approved Alternative 3A: Commercial & Margin Diagnostics*)

Real Power BI Desktop (`2.161.851.0`) screenshot verifying `2,400` active customers (`17.0%` Top-10 concentration), Segment & Product Category profitability, **Post-Jul 2024 Supplier COGS Shock** (`Apex Semiconductor -698 bps` and `Kuroda Micro-Actuators -696 bps` ranked top), and **Country Discounting Leakage** (`France 9.5% disc / 45.5% GM` and `UK 8.6% disc / 46.1% GM` vs. `US/Germany ~5.6% disc / ~50.0% GM`):

![FinSight Customer, Product & Margin Diagnostics Dashboard in Microsoft Power BI Desktop](./documentation/screenshots/03-customer-product-powerbi.png?v=2)

### Module 4 — Financial Forecasting & Seasonality Intelligence (*Approved Alternative 4A: Trajectory & Accuracy Command*)

Real Power BI Desktop (`2.161.851.0`) screenshot verifying FY2026 Champion ETS projections (`$265.78M` Revenue, `$71.05M` OpEx, `$47.24M` Net Profit), 4-year detrended Seasonality (`1.31×` Dec peak vs. `0.84×` Jan trough), and FY2025 Unseen Holdout Backtest Scorecard (`2.53%` Rev WAPE beating `2.76%` Seasonal Naive):

![FinSight Financial Forecasting & Seasonality Dashboard in Microsoft Power BI Desktop](./documentation/screenshots/04-financial-forecasting-powerbi.png?v=2)

### Module 5 — Strategic Scenario Analysis & Executive What-If Simulator (*Approved Alternative 5A*)

Real Power BI Desktop (`2.161.851.0`) screenshot verifying the 4 interactive DAX What-If Levers (`Volume`, `Pricing`, `COGS`, `OpEx`), FY2026 Best (`$57.54M`) / Base (`$47.24M`) / Worst (`$35.44M`) Net Profit comparison (`$22.10M` strategic swing), penny-reconciled Scenario P&L Matrix, and `+1%` Lever Tornado Sensitivity (`#1 Pricing +$2.11M = 2.0× Volume`):

![FinSight Strategic Scenario Analysis & What-If Simulator in Microsoft Power BI Desktop](./documentation/screenshots/05-strategic-scenarios-powerbi.png?v=2)

---

## 9. Documentation Hub

- **Governance & Standards**: [GEMINI.md](./GEMINI.md) · [Design System](./documentation/design-system.md) · [Technical Decisions](./documentation/technical-decisions.md) · [Product Roadmap](./ROADMAP.md) · [Contributing](./CONTRIBUTING.md) · [Security](./SECURITY.md)
- **Project Definition**: [Project Overview](./documentation/project-overview.md) · [Business Requirements](./documentation/business-requirements.md) · [Project Scope](./documentation/project-scope.md) · [Phase 1 Discovery Pack](./documentation/phase-1-business-discovery/README.md) · [Phase 2 Data Research Pack](./documentation/phase-2-data-research/README.md)
- **Analytics & Financial Standards**: [KPI Definitions](./documentation/kpi-definitions.md) · [Financial Methodology](./documentation/financial-methodology.md) · [Architecture & Star Schema](./documentation/architecture.md)
- **Data, Modeling & QA**: [Data Dictionary](./documentation/data-dictionary.md) · [Data Quality Report](./documentation/data-quality-report.md) · [SQL Documentation](./documentation/sql-documentation.md) · [DAX Documentation](./documentation/dax-documentation.md) · [Forecasting Methodology](./documentation/forecasting-methodology.md) · [Testing & Validation](./documentation/testing-and-validation.md)
- **Executive Excel & Reports**: [Executive Financial Model (.xlsx)](./excel/FinSight_FY2025_FY2026_Executive_Financial_Model.xlsx) · [Monthly Financial Report (Dec 2025)](./documentation/phase-9-executive-reporting/01-monthly-financial-report-dec-2025.md) · [Quarterly Business Review (Q4 FY2025)](./documentation/phase-9-executive-reporting/02-quarterly-business-review-q4-fy2025.md) · [Portfolio Case Study](./documentation/phase-11-portfolio-prep/01-portfolio-case-study.md) · [Interview Defense Guide](./documentation/phase-11-portfolio-prep/02-interview-defense-guide.md)
- **Insights & Tracking**: [Business Insights](./documentation/business-insights.md) · [Project Progress](./documentation/project-progress.md) · [Changelog](./CHANGELOG.md)

---

## 10. Local Setup Instructions

As implementation phases roll out (starting Phase 2–4), the local analytical environment requires:

1. **Git**: Clone this repository locally (`git clone <repository-url>`).
2. **PostgreSQL 15+** *(Verified on PostgreSQL 19.0)*: Set `PGPASSWORD` in your local shell and run `.\scripts\load_and_validate_postgres.ps1` to create `finsight_dw`, bulk-load `data/02_staging/*.csv`, build the Star Schema & 6 analytical marts, and verify all 8 `$0.00` reconciliation gates.
3. **Python 3.10+** *(Active from Phase 2)*: Run `python scripts/generate_nexora_erp_data.py` to reproduce the exact byte-for-byte identical raw datasets (`data/01_raw/`, `seed=42`), and `python scripts/validate_phase2_generation.py` to verify all 6 validation gates and SHA-256 checksums.
4. **Microsoft Power BI Desktop** *(Phase 5+)*: Open the FinSight `.pbip` / `.pbix` report, configure the local PostgreSQL connection parameters, and refresh.
5. **Microsoft Excel** *(Phase 3+)*: Open reconciliation workbooks under `excel/` to audit control totals against PostgreSQL and Power BI.

*Never commit database passwords, `.env` files, or access tokens—`.gitignore` enforces local secret exclusion.*
