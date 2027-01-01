# Project Scope — FinSight Enterprise Intelligence

**Status**: Phase 1 Baseline — Pending Approval  
**Last Updated**: 2027-01-01  
**References**: [Executive Proposal](./phase-1-business-discovery/01-executive-project-proposal.md) · [Detailed 16-Week Roadmap](./phase-1-business-discovery/08-detailed-project-roadmap.md) · [Risks & Assumptions](./phase-1-business-discovery/10-risks-and-assumptions.md)

---

## 1. In-Scope Deliverables

1. **Workspace & Governance Standards**: `GEMINI.md`, 5 specialized rules, 6 reusable skills, Enterprise Design System (`design-system.md`), and automated GitHub/documentation workflows.
2. **Data Research & Quality Pipeline**: Public dataset evaluation, calibrated multi-table dataset (100,000+ sales transactions + monthly OpEx & Budget, transparently labeled synthetic where applicable), 6-dimension Data Quality Audit, and reproducible cleaning pipeline.
3. **PostgreSQL Data Warehouse**: Layered schemas (`staging`, `dw`, `mart`) implementing a multi-fact Star Schema (`FactSales`, `FactExpenses`, `FactBudget`, `FactForecast` + conformed dimensions `DimDate`, `DimCustomer`, `DimProduct`, `DimDepartment`, `DimGeography`, `DimSupplier`, `DimAccount`, `DimBusinessUnit`, `DimScenario`).
4. **Power BI Analytical Suite**: Query-folded Power Query ingestion, clean `1:*` semantic model, explicit DAX measure library (41 KPIs), custom FinSight JSON theme, and dashboards covering Modules 1–5 (with 3-option design review for the Executive Dashboard).
5. **Statistical Forecasting & Scenario Modeling**: Python time-series forecasting with out-of-sample holdout validation (MAPE, WAPE, Bias) persisted to `FactForecast`, paired with interactive Power BI What-If scenario parameters.
6. **Excel & Executive Reporting**: Excel reconciliation & audit workbooks, Monthly Financial Report, Quarterly Business Review, and portfolio-ready GitHub presentation.

## 2. Explicitly Out of Scope

- **No Custom Web Application**: No React, Next.js, Django, or Flask frontend; Microsoft Power BI is the primary analytical interface.
- **No Real-Time Streaming / Operational ERP Write-Back**: Batch analytical cadence only.
- **No Statutory Tax / External GAAP-IFRS Legal Audits**: Management P&L & FP&A scope only.
- **No Undisclosed Synthetic Claims**: Synthetic or simulated data is never presented as real corporate data.

## 3. Schedule & Milestone Scope

- **Duration**: 16 Weeks across 11 structured phases (Phase 1 Business Discovery → Phase 11 Portfolio Preparation).
- **Change Control**: Any change to company scope, fiscal horizon, currency handling, or Star Schema tables is logged in [technical-decisions.md](./technical-decisions.md) and approved before implementation.
