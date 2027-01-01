# SQL & Data Warehouse Documentation — FinSight Enterprise Intelligence

**Status**: Pending Phase 4 (SQL & Data Warehouse)  
**Last Updated**: 2027-01-01  
**Standards Reference**: [.agents/rules/bi-analysis.md](../.agents/rules/bi-analysis.md) · `sql-analytics` skill

> **Status Note**: PostgreSQL DDL, ETL transformations, analytical views, and reconciliation queries will be implemented and documented in **Phase 4** after Phase 1 approval, Phase 2 Data Research, and Phase 3 Data Quality validation.

---

## 1. Planned PostgreSQL Schema Architecture

| Schema | Purpose | Key Standards |
| :--- | :--- | :--- |
| `staging` | Cleaned, typed staging tables loaded from validated source files | Explicit types (`NUMERIC(18,2)`, `DATE`), immutable raw backup preserved outside DB. |
| `dw` | Conformed Star Schema (`dim_*` and `fact_*` tables) | Integer surrogate keys, enforced PK/FK constraints, explicit grain documentation, indexes on FK & date keys. |
| `mart` | Pre-reconciled analytical & reporting views for validation and Excel consumption | Modular CTEs (`WITH`), zero `SELECT *`, `NULLIF` zero-safe division, window functions for YoY/YTD/Pareto checks. |

## 2. Planned SQL Script Inventory (Phase 4)

- `sql/01_create_schemas.sql` — Create `staging`, `dw`, and `mart` schemas.
- `sql/02_staging_tables.sql` — Staging table DDL & data load commands.
- `sql/03_dw_dimensions.sql` — Dimension tables + contiguous `dim_date` generation.
- `sql/04_dw_facts.sql` — Fact tables (`fact_sales`, `fact_expenses`, `fact_budget`) with FK constraints & indexes.
- `sql/05_analytical_marts.sql` — P&L summary, Budget vs. Actual variance, Customer Pareto, and Product/Supplier margin views.
- `sql/06_reconciliation_checks.sql` — Automated fan-out, orphan key, uniqueness, and monetary control-total tie-out queries.

*Actual verified queries, execution notes, and reconciliation results will be documented here in Phase 4.*
