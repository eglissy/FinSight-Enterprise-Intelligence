# System Architecture & Star Schema — FinSight Enterprise Intelligence

**Status**: Phase 1 Conceptual Architecture — Pending Approval (Physical DDL Finalized in Phase 4)  
**Last Updated**: 2027-01-01  
**Detailed Specification**: [Proposed Architecture & ERD (FS-P1-07)](./phase-1-business-discovery/07-proposed-architecture.md)

---

## 1. Layered Analytical Architecture

```mermaid
flowchart LR
    RAW["1. Raw Sources (Public + Labeled Synthetic)"] --> QA["2. 6-Dim Audit & Cleaning (Python / SQL)"]
    QA --> PG["3. PostgreSQL DW (staging / dw / mart)"]
    PG --> PY["4. Python Forecasting (Backtested)"]
    PY --> PG
    PG --> PBI["5. Power BI Semantic Model (Import + DAX)"]
    PBI --> DASH["6. Power BI Dashboards (Modules 1-5)"]
    PG --> XLS["Excel Reconciliation & Financial Audit"]
    DASH --> RPT["Executive Reports (Module 6)"]
```

## 2. Multi-Fact Star Schema Summary (Enterprise Bus Matrix)

FinSight separates business processes by grain into **4 Fact Tables** connected via **Conformed Dimensions** (`1:*` single-direction relationships in Power BI):

| Fact Table | Declared Grain | Primary Linked Dimensions |
| :--- | :--- | :--- |
| **`FactSales`** | 1 row per sales order line item per transaction date | `DimDate` (Daily), `DimCustomer`, `DimProduct`, `DimGeography`, `DimBusinessUnit`, `DimSupplier` |
| **`FactExpenses`** | 1 row per month × country × department × expense account | `DimDate` (Month-Start), `DimDepartment`, `DimGeography`, `DimAccount` |
| **`FactBudget`** | 1 row per month × country × BU/department × P&L account | `DimDate` (Month-Start), `DimGeography`, `DimBusinessUnit`, `DimDepartment`, `DimAccount` |
| **`FactForecast`** | 1 row per month × region/country × BU × P&L metric × scenario | `DimDate` (Month-Start), `DimGeography`, `DimBusinessUnit`, `DimAccount`, `DimScenario` |

## 3. Core Architectural Principles

1. **Roche's Maxim**: Heavy cleaning, typing, surrogate-key generation, and validation occur upstream in PostgreSQL SQL; Power Query performs minimal query-folded loading.
2. **Pure Star Schema in Power BI**: Direct foreign keys on facts avoid multi-hop snowflaking and bi-directional relationship traps.
3. **Import Mode Optimization**: At 100k–200k rows, Power BI Import Mode delivers optimal VertiPaq compression and instant DAX time intelligence.
4. **Honest Grain Boundaries**: Monthly facts (`FactExpenses`, `FactBudget`, `FactForecast`) remain anchored to Month-Start dates rather than artificially prorated into daily noise.

See [07-proposed-architecture.md](./phase-1-business-discovery/07-proposed-architecture.md) for the complete Mermaid ERD diagram and architectural trade-off matrix.
