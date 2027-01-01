# Stakeholder Analysis — FinSight Enterprise Intelligence

**Document ID**: `FS-P1-04`  
**Status**: Phase 1 Draft — Pending Approval  
**Company Scenario**: NEXORA GLOBAL *(Fictional Multinational Enterprise)*

---

## 1. Purpose

Understanding **who** consumes each report, **how frequently** they review it, and **what decisions** they make ensures every FinSight dashboard page has the right level of detail—preventing executive pages from becoming overcrowded and operational pages from lacking drill-down depth.

---

## 2. Stakeholder Matrix

| Stakeholder Role | Organizational Level | Primary Analytical Needs | Key Modules Used | Cadence & Depth | Success Criteria |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Chief Executive Officer (CEO) & Board** | Executive / C-Suite | Consolidated growth, profitability, strategic health, high-level regional/BU drivers, and Best/Base/Worst risk outlook. | Module 1 (Executive BI)<br>Module 5 (Scenarios)<br>Module 6 (Executive Reports) | Monthly & Quarterly · High-level summary, scannable in <60 seconds | Clear headline KPIs, zero clutter, concise narrative takeaways. |
| **Chief Financial Officer (CFO)** | Executive / Finance Sponsor | Full P&L integrity, Budget vs. Actual variance drivers, margin preservation (`bps`), forecast credibility, and pricing/cost trade-offs. | All 6 Modules (Primary Sponsor) | Weekly / Monthly Close · Summary + drill-down into P&L & variances | 100% reconciled numbers, clear polarity signaling, auditable formulas. |
| **FP&A Manager / Financial Analysts** | Corporate Finance | Granular Budget vs. Actual variance decomposition, departmental spend tracking, seasonality modeling, forecast backtesting, and Excel reconciliation. | Module 2 (Financial Perf.)<br>Module 4 (Forecasting)<br>Module 5 (Scenarios) | Daily / Weekly during Close · Detailed tables, slicers, exports | Fast slicer filtering, drill-through to account/dept detail, transparent MAPE/WAPE. |
| **Business Unit Directors & Regional VPs** | Senior Operational Leadership | Performance of their specific Business Unit or Country vs. Budget, product margin drivers, and customer concentration risk. | Module 1 (filtered)<br>Module 2 (filtered)<br>Module 3 (Customer & Product) | Bi-weekly / Monthly · BU & Region-specific views | Rapid isolation of underperforming SKUs, markets, or accounts. |
| **Department Heads (Sales, R&D, Ops, Marketing, HR)** | Functional Management | Tracking actual departmental operating expenses against allocated budget and preventing year-end overruns. | Module 2 (Cost & Dept. Perf.) | Monthly · Department-level OpEx views | Clear budget remaining, favorable/unfavorable spend alerts, trend visibility. |
| **VP of Sales & Product Management** | Commercial Leadership | Customer segmentation, Top-10 account concentration, SKU profitability, discounting impact, and supplier COGS pressure. | Module 3 (Customer & Product)<br>Module 5 (Pricing Scenarios) | Weekly / Monthly · SKU, customer, and supplier detail | Actionable margin visibility to guide pricing and account retention. |

---

## 3. Stakeholder Communication & Design Implications

1. **Two-Tier Depth Strategy**:
   - **Executive Tier (CEO, Board, CFO)**: Clean 4–6 KPI cards, high-signal variance bridges, and executive reports with Bottom Line Up Front summaries.
   - **Analytical Tier (FP&A, BU Directors, Commercial Leads)**: Structured financial matrices, customer Pareto analysis, product margin tables, interactive What-If parameters, and drill-through detail.
2. **Trust Through Reconciliation**: The CFO and FP&A Manager will immediately reject any BI platform if a single subtotal disagrees with source records. Every milestone therefore includes a formal SQL-to-Excel-to-Power-BI reconciliation check.
3. **Zero Ambiguity on Polarity**: Department heads and executives must immediately see that **OpEx under budget is favorable (green)** while **Revenue under budget is unfavorable (red)**—enforced globally via the FinSight Design System.
4. **Governance & Security Readiness**: While this portfolio build operates locally in Power BI Desktop, the Star Schema (`DimGeography`, `DimDepartment`, `DimProduct`) will be designed cleanly so **Row-Level Security (RLS)** could be applied effortlessly for Regional VPs or Department Heads in a live Power BI Service deployment.
