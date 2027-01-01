# Detailed 16-Week Project Roadmap — FinSight Enterprise Intelligence

**Document ID**: `FS-P1-08`  
**Status**: Phase 1 Draft — Pending Approval  
**Duration**: 16 Weeks · 11 Structured Phases  
**Workflow Discipline**: `PLAN → REVIEW → APPROVE → IMPLEMENT → VALIDATE → DOCUMENT` at every phase gate.

---

## 1. Visual Delivery Timeline

```mermaid
flowchart LR
    P1["P1: Discovery (W1)"] --> P2["P2: Data Research (W2)"]
    P2 --> P3["P3: Data Quality (W3-4)"]
    P3 --> P4["P4: SQL & DW (W5-6)"]
    P4 --> P5["P5: Power BI Model (W7-8)"]
    P5 --> P6["P6: Exec Dashboard (W9-10)"]
    P6 --> P7["P7: Fin & Cust BI (W11-12)"]
    P7 --> P8["P8: Forecast & Scen (W13)"]
    P8 --> P9["P9: Exec Reporting (W14)"]
    P9 --> P10["P10: QA & Recon (W15)"]
    P10 --> P11["P11: Portfolio (W16)"]
```

---

## 2. Phase-by-Phase Execution Plan

| Phase | Weeks | Core Objectives | Key Deliverables | Skills Invoked | Mandatory Gate / Verification |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Business Discovery** *(Current)* | **Week 1** | Define NEXORA GLOBAL scenario, scope, requirements, stakeholders, KPI catalog, data strategy, conceptual Star Schema, roadmaps, and risks. | 10 Phase-1 Discovery Documents (`FS-P1-01` to `FS-P1-10`). | `financial-kpi-analysis` | **User Approval Gate** before touching any data. |
| **Phase 2: Data Research** | **Week 2** | Evaluate public commercial/financial datasets, score candidates, decide Hybrid vs. Benchmark-Calibrated Synthetic strategy, and finalize dataset specification & generation/acquisition plan. | Public Dataset Evaluation Matrix, Final Data Design Spec, Raw Source Acquisition / Seeded Generation Plan (explicitly labeled synthetic where applicable). | `data-quality-audit` | **User Approval Gate** on data sources, financial distributions, and assumptions. |
| **Phase 3: Data Cleaning & Quality** | **Weeks 3–4** | Ingest immutable raw files; run full 6-dimension Data Quality Audit; document anomalies; build reproducible cleaning & validation scripts; establish baseline control totals. | 6-Dimension Data Quality Audit Report, Cleaning Pipeline (`staging`), Quarantine Log, Excel Control-Total Baseline. | `data-quality-audit`, `sql-analytics` | **Data Quality Gate**: Zero unresolved Blocker issues; 100% raw-to-staging reconciliation. |
| **Phase 4: SQL & Data Warehouse** | **Weeks 5–6** | Build PostgreSQL `staging`, `dw` (Star Schema facts & dimensions), and `mart` views; enforce PK/FK constraints & numeric precision; write analytical & reconciliation SQL queries. | PostgreSQL DDL & ETL SQL scripts, Physical ERD/Star Schema diagram, Analytical SQL query pack, Warehouse Reconciliation Report. | `sql-analytics`, `financial-kpi-analysis` | **Warehouse Gate**: Zero orphan keys, zero join fan-out, exact tie-out to staging totals. |
| **Phase 5: Power BI Data Modeling** | **Weeks 7–8** | Connect Power BI to PostgreSQL via Power Query (query-folded); build clean `1:*` single-direction Star Schema; author core DAX KPI library & time intelligence; generate Power BI JSON theme. | Power BI Semantic Model, Complete DAX Measure Library (Modules 1–3), FinSight JSON Theme, Model Validation Matrix (PBI vs. SQL vs. Excel). | `financial-kpi-analysis`, `power-bi-dashboard-design` | **Semantic Model Gate**: 0.00% variance between Power BI DAX, PostgreSQL, and Excel. |
| **Phase 6: Executive Dashboard** | **Weeks 9–10** | Design & build Module 1 (Executive Business Intelligence). **First create 3 distinct visual design alternatives with pros/cons**; gather approval; implement and verify in Power BI. | 3 Executive Design Alternatives + Wireframes, Approved Executive Dashboard page in Power BI, Slicer/Interaction Audit. | `power-bi-dashboard-design` | **3-Option Design Review Gate** + Direct Power BI visual & number verification. |
| **Phase 7: Financial & Commercial Analytics** | **Weeks 11–12** | Design & build Module 2 (Financial Performance: P&L Matrix, Budget vs. Actual, Departmental OpEx) and Module 3 (Customer & Product Intelligence: Segmentation, Concentration, Product/Supplier Margin, Geography). | Wireframes (approved before build), Power BI Pages for Financial Performance, Cost/Dept Control, Customer Intelligence, and Product/Geography Analysis. | `power-bi-dashboard-design`, `financial-kpi-analysis`, `business-insight-generation` | **Design Review Gate** + Cross-filter, polarity, and P&L subtotal reconciliation check. |
| **Phase 8: Forecasting & Scenario Analysis** | **Week 13** | Build Python time-series revenue & expense forecasts with seasonality extraction and holdout backtesting (MAPE, WAPE, Bias); load `FactForecast`; build Power BI Forecasting & Interactive What-If Scenario (Best/Base/Worst) pages. | Python Forecasting & Backtesting Notebook/Script, `FactForecast` warehouse table, Power BI Forecasting & Strategic Scenario pages, Model Documentation. | `financial-kpi-analysis`, `power-bi-dashboard-design`, `business-insight-generation` | **Model Evaluation Gate**: Holdout accuracy documented; What-If formulas verified against Excel sensitivity check. |
| **Phase 9: Executive Reporting** | **Week 14** | Extract validated root-cause business insights across Modules 1–5; draft CFO-grade Monthly Financial Performance Report and Quarterly Business Review (QBR) pack in professional English. | Monthly Financial Report, Quarterly Business Review Report, Insights & Recommendations Log backed by exact reconciled numbers. | `business-insight-generation`, `executive-report-writing` | **Fact-Check Gate**: Every figure, `bps` delta, and claim verified against Power BI & SQL. |
| **Phase 10: Quality Assurance** | **Week 15** | End-to-end financial reconciliation across PostgreSQL, Excel, Power BI, and Executive Reports; accessibility & WCAG contrast audit; DAX performance check; synthetic-data disclosure audit. | Master QA Checklist & Sign-Off Report, Excel Master Reconciliation Workbook, Final Bug/Polish Log. | `data-quality-audit`, `financial-kpi-analysis`, `power-bi-dashboard-design` | **Final QA Sign-Off**: Zero open analytical, formatting, or reconciliation defects. |
| **Phase 11: Portfolio Preparation** | **Week 16** | Polish GitHub repository structure, executive root `README.md`, architecture/ERD visuals, high-resolution Power BI screenshots/walkthroughs, and interview talking points / case study summary. | Portfolio-ready GitHub Repo, Case Study Summary, Interview Q&A / Technical Defense Guide. | `executive-report-writing` | **Portfolio Readiness Check**: Clean links, zero dead assets, unmistakable synthetic disclosure, recruiter-ready clarity. |

---

## 3. Milestone Pacing & Flexibility Note

- Designed for roughly **8–12 focused hours per week** alongside Information Systems Engineering university coursework.
- Because every phase produces a self-contained, verified artifact, you can speed up or slow down any phase without losing momentum or corrupting prior work.
- **No phase begins until the previous phase's deliverables are verified and approved by you.**
