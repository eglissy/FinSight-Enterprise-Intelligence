# Data Dictionary — FinSight Enterprise Intelligence

**Status**: Phase 2 Logical Column Blueprint Defined — Physical Verified DDL Populated in Phase 4  
**Last Updated**: 2027-01-01  
**Detailed Blueprint**: [Phase 2 Final Data Design Specification (FS-P2-02)](./phase-2-data-research/02-final-data-design-specification.md) · [Conceptual Architecture](./phase-1-business-discovery/07-proposed-architecture.md)

> **Integrity Note**: No raw CSV files or PostgreSQL tables have been generated yet (awaiting Phase 2 approval). Exact planned column names, PostgreSQL data types (`NUMERIC(18,2)`, `INT`, `DATE`), and mathematical identities are specified in [02-final-data-design-specification.md](./phase-2-data-research/02-final-data-design-specification.md) and will be verified against physical tables in Phases 3–4.

---

## 1. Planned Fact Tables (`dw` Schema)

| Table Name | Planned Grain | Key Measures | Status |
| :--- | :--- | :--- | :--- |
| `dw.fact_sales` | 1 row per sales order line item per transaction date | `quantity`, `gross_sales`, `discount_amount`, `net_revenue`, `cogs_amount` | Planned (Phase 4) |
| `dw.fact_expenses` | 1 row per month × country × department × account | `expense_amount` | Planned (Phase 4) |
| `dw.fact_budget` | 1 row per month × country × BU/department × account | `budget_amount` | Planned (Phase 4) |
| `dw.fact_forecast` | 1 row per month × region/country × BU × account × scenario | `forecast_amount`, `lower_bound`, `upper_bound` | Planned (Phase 8) |

## 2. Planned Dimension Tables (`dw` Schema)

| Table Name | Primary Key | Business Role | Status |
| :--- | :--- | :--- | :--- |
| `dw.dim_date` | `date_key` (`INT`, `YYYYMMDD`) | Contiguous 5-year calendar & fiscal hierarchy for time intelligence | Planned (Phase 4) |
| `dw.dim_customer` | `customer_key` (`INT`) | Customer name, segment (Enterprise/Mid-Market/SMB), industry, acquisition date | Planned (Phase 4) |
| `dw.dim_product` | `product_key` (`INT`) | SKU, product name, category, list price, standard cost | Planned (Phase 4) |
| `dw.dim_business_unit` | `business_unit_key` (`INT`) | 3 Business Units (Hardware, Software/Cloud, Parts & Services) | Planned (Phase 4) |
| `dw.dim_supplier` | `supplier_key` (`INT`) | Strategic/regional suppliers linked to product COGS | Planned (Phase 4) |
| `dw.dim_department` | `department_key` (`INT`) | 6 Corporate Departments (Sales, Marketing, R&D, Ops, Finance, HR/G&A) | Planned (Phase 4) |
| `dw.dim_geography` | `geography_key` (`INT`) | 8 Countries grouped into 3 Regions (North America, EMEA, APAC) | Planned (Phase 4) |
| `dw.dim_account` | `account_key` (`INT`) | Management P&L account hierarchy, cost behavior, and `display_order` | Planned (Phase 4) |
| `dw.dim_scenario` | `scenario_key` (`INT`) | Forecast & scenario versions (Actual, Base, Best, Worst) | Planned (Phase 8) |

*Detailed column-by-column dictionary tables will be added automatically upon completion of Phase 2 and Phase 4.*
