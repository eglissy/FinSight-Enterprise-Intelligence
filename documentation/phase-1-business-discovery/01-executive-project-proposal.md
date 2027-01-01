# Executive Project Proposal — FinSight Enterprise Intelligence

**Document ID**: `FS-P1-01`  
**Status**: Phase 1 Draft — Pending Approval  
**Client Scenario**: **NEXORA GLOBAL** *(Fictional Multinational Enterprise — Portfolio Simulation)*  
**Prepared By**: Principal BI Architect & Senior Financial BI Consultant  
**Project Duration**: 16 Weeks (11 Structured Phases)  
**Primary BI Platform**: Microsoft Power BI + PostgreSQL Data Warehouse + Excel

> **Data & Scenario Disclosure**: **NEXORA GLOBAL** is a fictional multinational enterprise designed specifically for the *FinSight Enterprise Intelligence* portfolio project. All datasets assembled in Phase 2 (whether derived from public benchmarks or realistically generated synthetic supplementary tables) will be explicitly labeled as **Simulated / Synthetic Portfolio Data** and never presented as real corporate financials.

---

## 1. Executive Summary

**FinSight Enterprise Intelligence** is an end-to-end enterprise Business Intelligence and Financial Analytics platform designed for **NEXORA GLOBAL**. Today, executive leadership and finance teams across NEXORA GLOBAL's international subsidiaries operate with fragmented spreadsheets, disconnected ERP sales exports, and manual departmental budget trackers. As a result, leadership lacks a single reconciled view of profitability, budget adherence, customer concentration risk, and forward-looking financial scenarios.

This project will architect and deliver a centralized, reconciled analytical platform built on a **PostgreSQL dimensional data warehouse (Star Schema)** connected to **Microsoft Power BI** (supported by Power Query, DAX, SQL, Excel validation models, and targeted Python analytics for profiling and statistical forecasting).

The solution delivers **six integrated analytical modules**:
1. **Executive Business Intelligence** — C-suite P&L health, margins, growth, and headline KPIs.
2. **Financial Performance Analytics** — Budget vs. Actuals, variance decomposition, cost control, and departmental performance.
3. **Customer & Product Intelligence** — Segmentation, product profitability, customer concentration risk, and geographic performance.
4. **Financial Forecasting** — Revenue and expense projections, seasonality modeling, and forecast accuracy backtesting.
5. **Strategic Scenario Analysis** — Dynamic Best / Base / Worst Case modeling across growth, cost inflation, cost optimization, and pricing levers.
6. **Executive Reporting** — Standardized monthly and quarterly management packs, data-backed findings, and strategic recommendations.

---

## 2. Fictional Enterprise Profile: NEXORA GLOBAL

To mirror real-world multinational financial complexity without artificial oversimplification, **NEXORA GLOBAL** is modeled as a mid-to-large **B2B Industrial & Commercial Technology Group** operating across multiple continents.

### 2.1 Organizational Structure (Planned Scope Parameters)

| Dimension | Planned Scope for NEXORA GLOBAL | Analytical Purpose |
| :--- | :--- | :--- |
| **Geographies** | **3 Regions / 8 Countries**: North America (USA, Canada), EMEA (Germany, UK, France, Netherlands), APAC (Japan, Australia) | Enables regional profitability, geographic mix, and market comparison. |
| **Business Units (3)** | 1. **Industrial Hardware & Smart Devices**<br>2. **Enterprise Software & Cloud Solutions**<br>3. **Aftermarket Parts & Technical Services** | Creates realistic margin profiles (moderate hardware margin, high software margin, steady services margin) and supplier dependencies. |
| **Departments (6)** | Sales & Commercial, Marketing, Research & Development (R&D), Operations & Supply Chain, Finance & Legal, HR & General Admin (G&A) | Enables granular Operating Expense (OpEx) tracking, budget accountability, and departmental cost ratios. |
| **Customer Segments (3)** | Enterprise (Global Accounts), Mid-Market, SMB / Authorized Distributors | Supports segmentation, ARPC analysis, and Top-10 customer concentration risk tracking. |
| **Product Portfolio** | ~40–60 SKUs across 3 Business Units and 8–10 Product Categories | Enables SKU-level COGS, gross margin, pricing scenarios, and product-mix analysis. |
| **Supplier Network** | ~20–30 Strategic & Regional Suppliers (hardware components, cloud infrastructure, logistics) | Enables supplier cost exposure, COGS pressure analysis, and cost-increase stress testing. |
| **Reporting Currency** | Unified Reporting Currency: **USD (`$`)** *(with country/region tagging; FX rate handling documented as a Phase 2 scope decision)* | Ensures clean, auditable enterprise financial consolidation. |
| **Historical Horizon** | **3–4 Full Fiscal Years** (e.g., FY2022–FY2025, calendar fiscal year Jan–Dec) + **12-Month Forward Forecast** | Provides sufficient history for YoY comparisons, seasonality extraction, and out-of-sample forecast validation. |
| **Transaction Scale** | Target **100,000+ sales transactions** + monthly departmental expenses & budgets | Demonstrates realistic BI query performance, Star Schema efficiency, and DAX optimization. |

---

## 3. Business Problem Statement

NEXORA GLOBAL's leadership faces five recurring financial visibility gaps:

1. **Fragmented Reporting & Slow Close**: Regional teams compile P&L figures in separate Excel workbooks with inconsistent KPI formulas (e.g., averaging row margins instead of ratio-of-sums), delaying monthly executive reviews.
2. **Opaque Variance Drivers**: Leadership can see *that* net profit missed budget, but cannot rapidly isolate *whether* the variance came from volume decline, discounting, supplier COGS inflation, or departmental OpEx overruns.
3. **Hidden Concentration & Margin Leakage**: Without unified customer-product profitability, low-margin SKUs and over-reliance on top accounts remain invisible until a contract churns.
4. **Static, Untested Forecasts**: Financial projections rely on flat spreadsheet percentages with no seasonality adjustment and no formal accuracy evaluation (MAPE/WAPE).
5. **No Interactive Scenario Planning**: Executives cannot test "what-if" strategic levers (e.g., *+3% price increase vs. +6% supplier cost inflation vs. -5% OpEx optimization*) in real time during board discussions.

---

## 4. Proposed Solution & Strategic Value

FinSight solves these gaps through a disciplined **Single Source of Truth** architecture:

- **Trusted Data Layer (PostgreSQL Star Schema)**: Separates immutable raw records, cleaned staging views, and conformed dimensional tables (`FactSales`, `FactExpenses`, `FactBudget` linked to `DimDate`, `DimCustomer`, `DimProduct`, `DimDepartment`, `DimGeography`, `DimSupplier`).
- **Standardized Semantic & KPI Layer (Power BI + DAX)**: Encodes every financial metric once as an explicit, reconciled DAX measure aligned with accounting conventions.
- **Decision-First Visual Layer (Power BI + FinSight Design System)**: Delivers uncluttered, Bloomberg/enterprise-grade dashboards tailored to specific audiences, passing a mandatory Design Review Gate (including 3 design alternatives for the Executive Dashboard).
- **Decision-Ready Executive Narratives**: Translates validated analytics into concise monthly and quarterly management reports with quantified root causes and actionable recommendations.

---

## 5. Portfolio & Career Positioning

For the project owner (B.Sc. in Informatics, M.Sc. candidate in Information Systems Engineering), FinSight is deliberately architected to prove job-ready competence across four target roles:

| Target Role | Core Capabilities Demonstrated by FinSight |
| :--- | :--- |
| **Business Intelligence Analyst** | Star schema design, Power BI semantic modeling, Power Query ETL, DAX time intelligence, UX-driven dashboard design, stakeholder discovery. |
| **Data Analyst** | Six-dimension data quality auditing, SQL analytical queries (CTEs, window functions, reconciliation), customer/product segmentation, anomaly root-cause analysis. |
| **Financial Data Analyst** | P&L modeling, Budget vs. Actual variance analysis (`$` / `%` / `bps`), polarity-aware KPIs, financial forecasting with accuracy backtesting, Best/Base/Worst scenario modeling. |
| **Junior BI Analyst** | Clean documentation, GitHub portfolio discipline, Excel-to-BI reconciliation, clear business communication, and end-to-end project lifecycle execution. |

---

## 6. Key Project Decisions & Alternatives Considered

| Decision Area | Recommended Choice | Alternatives Considered | Why Recommended |
| :--- | :--- | :--- | :--- |
| **Primary Interface** | **Microsoft Power BI** (Desktop / `.pbip` + Excel validation) | Custom React/Web Dashboard; Tableau; Excel-only | Aligns directly with enterprise BI hiring demand, avoids unnecessary web app engineering, and showcases Power Query + DAX + Star Schema mastery. |
| **Analytical Database** | **PostgreSQL** (local relational warehouse) | CSV files directly into Power BI; SQLite; Cloud DW (Snowflake/BigQuery) | PostgreSQL is free, industry-standard, supports rich analytical SQL (window functions, CTEs, views, numeric precision), and proves real SQL/DW skills without cloud billing risk. |
| **Fictional Industry** | **B2B Industrial & Commercial Tech Group** (Hardware + Software + Services) | Pure Retail/E-commerce; Pure SaaS; Banking | Pure SaaS lacks physical suppliers and COGS supply-chain dynamics; pure retail lacks enterprise B2B concentration & departmental R&D/OpEx richness. A multi-BU tech group naturally activates every requested dimension (including `DimSupplier`). |
| **Project Scope Discipline** | **11-Phase Incremental Delivery** with approval gates | Building everything at once | Prevents analytical errors, builds genuine beginner mastery step by step, and produces verifiable portfolio artifacts at every milestone. |

---

## 7. Next Step & Approval Gate

This proposal initiates **Phase 1: Business Discovery**. No dataset downloads, SQL tables, or Power BI files will be built until Phase 1 deliverables (`FS-P1-01` through `FS-P1-10`) are reviewed and explicitly approved by the project owner.
