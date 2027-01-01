# Proposed Architecture & Conceptual Star Schema — FinSight Enterprise Intelligence

**Document ID**: `FS-P1-07`  
**Status**: Phase 1 Conceptual Proposal — Pending Approval  
**Company Scenario**: NEXORA GLOBAL *(Fictional Multinational Enterprise)*  
**Standards Reference**: [.agents/rules/bi-analysis.md](../../.agents/rules/bi-analysis.md)

> **Milestone Note**: This document defines the **Phase 1 Conceptual Architecture & Star Schema Design**. Final physical table columns, indexes, and PostgreSQL DDL scripts will be finalized in **Phase 4** after Phase 2 Data Research and Phase 3 Data Quality Validation confirm exact source attributes.

---

## 1. End-to-End Platform Architecture

FinSight follows a classic, enterprise-proven **Modern BI Layered Architecture**—deliberately avoiding unnecessary web application layers so **Microsoft Power BI** serves as the authoritative analytical experience.

```mermaid
flowchart LR
    subgraph SRC["1. Source Layer (Immutable)"]
        PUB["Public Benchmark Datasets"]
        SYN["Calibrated Synthetic Tables (Labeled)"]
    end

    subgraph STG["2. Quality & Staging Layer"]
        AUD["6-Dimension Data Quality Audit (Python / SQL)"]
        CLN["Reproducible Cleaning & Type Enforcement"]
    end

    subgraph DWH["3. PostgreSQL Data Warehouse"]
        STG_SCH["staging schema (Raw / Cleaned)"]
        DW_SCH["dw schema (Star Schema: Facts + Dims)"]
        MRT_SCH["mart schema (Reconciliation & Reporting Views)"]
    end

    subgraph SEM["4. Semantic & Analytics Layer"]
        PQ["Power Query (Minimal Folding & Typing)"]
        PBI_M["Power BI Star Schema Model (1:* Single-Dir)"]
        DAX["Explicit DAX Measures & What-If Parameters"]
        PYF["Python Forecasting Engine (Backtested)"]
    end

    subgraph PRES["5. Consumption & Governance"]
        PBI_R["Power BI Dashboards (6 Modules)"]
        XLS["Excel Financial Validation & Ad-Hoc Pack"]
        RPT["Executive Reports (Monthly / Quarterly)"]
        GIT["GitHub Repo (SQL, Docs, Themes, Audits)"]
    end

    PUB --> AUD
    SYN --> AUD
    AUD --> CLN
    CLN --> STG_SCH
    STG_SCH --> DW_SCH
    DW_SCH --> MRT_SCH
    DW_SCH --> PYF
    PYF --> DW_SCH
    DW_SCH --> PQ
    PQ --> PBI_M
    PBI_M --> DAX
    DAX --> PBI_R
    MRT_SCH --> XLS
    PBI_R --> RPT
    DW_SCH -.-> GIT
    PBI_R -.-> GIT
    RPT -.-> GIT
```

---

## 2. Technology Stack & Tool Responsibilities

| Layer | Technology | Exact Role in FinSight | Why This Tool |
| :--- | :--- | :--- | :--- |
| **Data Warehouse** | **PostgreSQL + SQL** | Stores `staging`, `dw` (Star Schema), and `mart` views; enforces constraints, foreign keys, exact `NUMERIC(18,2)` math, and reconciliation queries. | Free, enterprise-grade relational DB; proves real SQL engineering (CTEs, window functions, schema design). |
| **ETL & Transformation** | **SQL (Primary) + Power Query (M)** | Heavy cleaning, joins, surrogate keys, and aggregations happen upstream in PostgreSQL SQL; Power Query performs light query-folded ingestion and clean typing into Power BI. | Follows Roche's Maxim of Data Transformation (*"Transform data as far upstream as possible, and as far downstream as necessary"*). |
| **Semantic & BI Platform** | **Microsoft Power BI + DAX** | Primary analytical interface: Star Schema model, explicit DAX KPIs, time intelligence, What-If scenario parameters, and interactive executive dashboards. | Leading enterprise BI tool directly aligned with BI Analyst & Financial Data Analyst job markets. |
| **Validation & Finance** | **Microsoft Excel** | Control-total reconciliation workbook, P&L tie-out schedules, and executive ad-hoc financial model checks (e.g., Power Pivot / PivotTable checks). | Finance stakeholders (CFO/FP&A) live in Excel; demonstrating SQL ↔ Excel ↔ Power BI reconciliation is a huge hiring differentiator. |
| **Targeted Analytics** | **Python (Secondary)** | Used strictly where analytically justified: automated 6-dimension profiling, deterministic synthetic supplementary generation, and statistical forecasting/backtesting (ETS/Prophet/SARIMA vs. baseline). | Clean separation of concerns—no over-engineering and no unnecessary web app. |
| **Version Control & Portfolio** | **GitHub** | Version-controls SQL scripts, documentation, design system, Power BI Project files (`.pbip` / theme JSON), Python notebooks/scripts, and executive reports. | Demonstrates professional engineering discipline and clean public portfolio presentation. |

---

## 3. Conceptual Dimensional Model (Enterprise Star / Galaxy Schema)

Because FinSight tracks multiple financial business processes at **different grains** (daily sales transactions vs. monthly departmental expenses vs. monthly budgets vs. monthly forecasts), we use a **Kimball Multi-Fact Star Schema (Galaxy / Constellation Schema)** sharing **Conformed Dimensions**.

> **Beginner BI Concept Note**: Never dump Sales, Expenses, and Budget into one giant flat table! Sales happen *per transaction line*, while Budgets happen *per month*. Keeping separate Fact tables linked through shared Dimensions (`DimDate`, `DimGeography`, `DimDepartment`, `DimAccount`) prevents double-counting and join fan-out.

### 3.1 Conceptual ERD / Star Schema Diagram

```mermaid
erDiagram
    DimDate ||--o{ FactSales : "filters (1:*)"
    DimCustomer ||--o{ FactSales : "filters (1:*)"
    DimProduct ||--o{ FactSales : "filters (1:*)"
    DimGeography ||--o{ FactSales : "filters (1:*)"
    DimSupplier ||--o{ DimProduct : "supplies (1:*)"

    DimDate ||--o{ FactExpenses : "filters (1:*)"
    DimDepartment ||--o{ FactExpenses : "filters (1:*)"
    DimGeography ||--o{ FactExpenses : "filters (1:*)"
    DimAccount ||--o{ FactExpenses : "filters (1:*)"

    DimDate ||--o{ FactBudget : "filters (1:*)"
    DimDepartment ||--o{ FactBudget : "filters (1:*)"
    DimGeography ||--o{ FactBudget : "filters (1:*)"
    DimAccount ||--o{ FactBudget : "filters (1:*)"
    DimBusinessUnit ||--o{ FactBudget : "filters (1:*)"

    DimDate ||--o{ FactForecast : "filters (1:*)"
    DimGeography ||--o{ FactForecast : "filters (1:*)"
    DimAccount ||--o{ FactForecast : "filters (1:*)"
    DimScenario ||--o{ FactForecast : "filters (1:*)"
    DimBusinessUnit ||--o{ FactForecast : "filters (1:*)"

    DimBusinessUnit ||--o{ DimProduct : "groups (1:*)"

    DimDate {
        int date_key PK
        date full_date
        int fiscal_year
        int fiscal_quarter
        int month_num
        varchar month_name
        varchar year_month
    }

    DimCustomer {
        int customer_key PK
        varchar customer_id
        varchar customer_name
        varchar segment
        varchar industry
        date acquire_date
    }

    DimProduct {
        int product_key PK
        varchar sku_code
        varchar product_name
        varchar category
        int business_unit_key FK
        int supplier_key FK
        numeric list_price
        numeric standard_cost
    }

    DimSupplier {
        int supplier_key PK
        varchar supplier_id
        varchar supplier_name
        varchar supplier_region
        varchar tier
    }

    DimBusinessUnit {
        int business_unit_key PK
        varchar bu_code
        varchar bu_name
    }

    DimDepartment {
        int department_key PK
        varchar dept_code
        varchar dept_name
        varchar cost_center_type
    }

    DimGeography {
        int geography_key PK
        varchar country_code
        varchar country_name
        varchar region_name
    }

    DimAccount {
        int account_key PK
        varchar account_code
        varchar account_name
        varchar statement_section
        varchar cost_behavior
        int display_order
    }

    DimScenario {
        int scenario_key PK
        varchar scenario_name
        varchar model_version
    }

    FactSales {
        bigint sales_key PK
        int date_key FK
        int customer_key FK
        int product_key FK
        int geography_key FK
        varchar order_id
        int quantity
        numeric gross_sales
        numeric discount_amount
        numeric net_revenue
        numeric cogs_amount
    }

    FactExpenses {
        bigint expense_key PK
        int date_key FK
        int department_key FK
        int geography_key FK
        int account_key FK
        numeric expense_amount
    }

    FactBudget {
        bigint budget_key PK
        int date_key FK
        int geography_key FK
        int department_key FK
        int business_unit_key FK
        int account_key FK
        numeric budget_amount
    }

    FactForecast {
        bigint forecast_key PK
        int date_key FK
        int geography_key FK
        int business_unit_key FK
        int account_key FK
        int scenario_key FK
        numeric forecast_amount
        numeric lower_bound
        numeric upper_bound
    }
```

> **Star Schema Purity Note for Power BI (Phase 5)**: Notice `DimSupplier` and `DimBusinessUnit` above. In PostgreSQL (`dw`), normalizing them is clean and avoids duplication; in Power BI, we can either carry `supplier_key` and `business_unit_key` directly onto `FactSales` (eliminating snowflake hops for pure `1:*` Star Schema performance!) or flatten Supplier/BU attributes directly onto `DimProduct` where appropriate. **Recommended**: Keep `DimBusinessUnit` and `DimSupplier` directly linked via foreign keys on `FactSales` (pure Star Schema, zero snowflaking in Power BI!) so every relationship is a single-hop `1:*` filter from Dimension → Fact!

---

## 4. Enterprise Bus Matrix (Conformed Dimensions vs. Fact Granularity)

| Fact Table | Exact Declared Granularity | `DimDate` | `DimGeography` | `DimBusinessUnit` | `DimProduct` | `DimCustomer` | `DimSupplier` | `DimDepartment` | `DimAccount` | `DimScenario` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`FactSales`** | One row per sales order line item per transaction date | Daily (`date_key`) | Yes | Yes *(direct FK)* | Yes | Yes | Yes *(direct FK)* | — | Revenue/COGS *(optional map)* | — |
| **`FactExpenses`** | One row per month × country × department × expense account | Month-Start (`date_key`) | Yes | Optional / Corporate | — | — | — | Yes | Yes | — |
| **`FactBudget`** | One row per month × country × BU/department × P&L account | Month-Start (`date_key`) | Yes | Yes | — | — | — | Yes *(OpEx rows)* | Yes | — |
| **`FactForecast`** | One row per month × region/country × BU × P&L metric × scenario | Month-Start (`date_key`) | Yes | Yes | — | — | — | Optional | Yes | Yes |

### Why Adding `DimAccount` and `DimBusinessUnit` Matters
- **`DimAccount`** enables a true **CFO-grade Income Statement (P&L Matrix)** in Power BI sorted in exact financial order (`display_order`: Revenue → COGS → Gross Profit → Sales & Marketing → R&D → Operations → G&A → Operating Profit → Net Profit) rather than alphabetical sorting.
- **`DimBusinessUnit`** lets Budget (`FactBudget`), Forecast (`FactForecast`), and Actuals (`FactSales`) share a clean conformed dimension at the exact Business Unit grain without forcing fake SKU-level budgets.

---

## 5. Key Architectural Decisions & Alternatives

| Architectural Decision | Recommended Option | Alternative(s) Considered | Rationale & Trade-Offs |
| :--- | :--- | :--- | :--- |
| **Schema Pattern** | **Pure Multi-Fact Star Schema** (`1:*` single-direction relationships in Power BI) | Flat One-Big-Table (OBT); Snowflake Schema | Flat OBT causes massive duplication and breaks multi-grain Budget vs. Actual math. Pure Star Schema gives fast VertiPaq compression, clean DAX, and zero ambiguous filter paths. |
| **Power BI Storage Mode** | **Import Mode** from PostgreSQL | DirectQuery; Composite Model | At 100k–200k rows, Power BI Import Mode compresses data into memory for near-instant visual interaction and full DAX time-intelligence support. DirectQuery adds unnecessary latency for batch financial reporting. |
| **Power BI File Format** | **`.pbip` (Power BI Project)** + `.pbix` | `.pbix` binary only | `.pbip` stores report definitions and TMDL semantic models as text files—meaning real Git diffs in GitHub! (We can maintain `.pbip` alongside `.pbix` if Desktop preview settings allow.) |
| **Forecasting Engine** | **Python statistical models** (e.g., Holt-Winters / Seasonal Decomposition / SARIMA) written to `FactForecast` in PostgreSQL | Power BI built-in line-chart analytics pane only | Power BI's built-in forecast visual cannot feed downstream Scenario calculations, Budget comparisons, or formal holdout MAPE/WAPE scorecards. Persisting backtested forecasts in `FactForecast` makes forecasting auditable and enterprise-grade. |
| **Scenario Analysis Engine** | **Power BI What-If Parameters + DAX** layered over `FactForecast` + static Best/Base/Worst `DimScenario` benchmarks | Pre-calculated Excel tables only | Combines instantaneous executive interactivity (sliders for Growth %, Pricing %, COGS Inflation %, OpEx Optimization %) with auditable pre-defined Best/Base/Worst benchmarks. |
| **Cross-Grain Protection** | Keep `FactBudget` & `FactExpenses` at **Month-Start `date_key`** and guard daily slicers via DAX grain checks | Allocate monthly budget evenly across 30 days | Artificial daily budget allocation misleads executives on weekdays/weekends. Keeping monthly grain explicit is honest and financially standard. |
