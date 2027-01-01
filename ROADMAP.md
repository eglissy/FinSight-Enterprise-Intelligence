# Product Roadmap — FinSight Enterprise Intelligence

**Current Release**: **`v1.0.0`** *(All 11 Core Phases & 6 Modules Shipped, Verified Live & Reconciled to `$0.00`)*

---

## Shipped — `v1.0.0` (Core Enterprise BI & Financial Intelligence Suite)
- [x] **Data Engineering & Quality**: Deterministic ERP generator (`seed=42`, `150,220` rows), 6-dimension audit (`100%` Recall/Precision vs. `1,177`-row ground truth), immutable raw/staging/quarantine ETL, and Excel control-total reconciliation.
- [x] **PostgreSQL 19.0 Star Schema Warehouse**: `staging → dw → mart` (`9` dimensions, `4` facts, `8` analytical views, `$0.00` SQL QA).
- [x] **5 Native Power BI Dashboards (`132` DAX Measures, `21` Active Star Schema Links)**: Executive Overview, Financial Performance (18-account P&L), Customer & Product Margin Diagnostics (`-698 bps` supplier shock, FR/UK discounting), Backtested Financial Forecasting (`2.53%` unseen holdout WAPE), and Interactive What-If Strategic Scenarios (`+1%` Tornado sensitivity).
- [x] **Executive Reporting & CI Governance**: CFO Monthly Report, Q4 FY2025 QBR, Excel Executive Financial Model, and automated GitHub Actions CI (`ci-qa.yml`).

---

## Planned — `v1.1` (Enterprise Governance & Automation)
- [ ] **Row-Level Security (RLS) by Region & Business Unit**: Add dynamic TMDL security roles restricting Regional Directors to their assigned geography while preserving Executive Board consolidated access.
- [ ] **Left Navigation Rail Page Action Buttons**: Add native PBIR `actionButton` overlays on the `188px` Navy rail for single-click Power BI Service navigation.
- [ ] **Deal-Desk Discount Governance Alerts (`>8.0%`)**: Automate threshold monitoring flags for France & UK discounting leakage (`INS-03`).
- [ ] **Incremental Refresh Partitioning**: Partition `dw.fact_sales` by fiscal quarter for multi-million-row enterprise scaling.

---

## Planned — `v2.0` (Cash Flow, Working Capital & Automated Reporting)
- [ ] **13-Week Rolling Cash Flow & Working Capital Module**: Add `FactCashFlow`, Accounts Receivable/Payable aging, DSO, DPO, and Cash Conversion Cycle (`CCC`) KPIs.
- [ ] **Multi-Currency FX Translation Layer**: Add `DimCurrency` and daily `FactExchangeRates` for constant-currency vs. reported USD variance decomposition.
- [ ] **Automated Monthly PDF Executive Briefing Export**: Scheduled Power BI paginated report export delivering the CFO Monthly Close pack automatically.
