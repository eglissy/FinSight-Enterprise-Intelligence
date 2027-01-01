# DAX & Power BI Semantic Model Documentation — FinSight Enterprise Intelligence

**Status**: Phase 5 Semantic Model & 59-Measure DAX Library Built (Static QA Passed — Ready for Live Power BI Desktop Refresh & 3-Way Reconciliation)  
**Last Updated**: 2027-01-01  
**Target Platform**: Microsoft Power BI Desktop (`2.161.851.0` verified locally) + PostgreSQL `19.0` (`finsight_dw`, Import Mode)  
**Executable TMDL Scripts**:
- [01_load_star_schema_tables.tmdl](../powerbi/tmdl/01_load_star_schema_tables.tmdl)
- [02_star_schema_relationships.tmdl](../powerbi/tmdl/02_star_schema_relationships.tmdl)
- [03_finsight_dax_measures.tmdl](../powerbi/tmdl/03_finsight_dax_measures.tmdl)
- Human-readable reference: [powerbi/dax/finsight_measures.dax](../powerbi/dax/finsight_measures.dax)
- Visual theme: [powerbi/theme/finsight-theme.json](../powerbi/theme/finsight-theme.json)

---

## 1. Semantic Model Architecture (Pure Kimball Star Schema)

### 1.1 Tables Loaded (`12` PostgreSQL `dw` Tables + `_Measures`)
- **9 Conformed Dimensions**: `dim_date` (`dataCategory: Time`, single `isKey` on `full_date` for DAX Time Intelligence, `month_name`/`month_short` sorted by `month_num`), `dim_geography`, `dim_business_unit`, `dim_department`, `dim_account` (`account_name` & `account_code` sorted by `display_order`), `dim_scenario`, `dim_supplier`, `dim_product`, `dim_customer`.
- **3 Active Facts (Import Mode, `decimal` fixed precision)**: `fact_sales` (`149,880` rows), `fact_expenses` (`4,600` rows), `fact_budget` (`6,912` rows). All raw surrogate FKs and raw fact numeric columns are marked `isHidden` so report visuals must exclusively use explicit DAX measures.
- **Dedicated Measure Table**: `_Measures` organized into 5 Display Folders.

### 1.2 Relationship Governance (`16` Active `1:*` Single-Direction Links)
- **`fact_sales` (7 links)**: `dim_date`, `dim_customer`, `dim_product`, `dim_business_unit`, `dim_supplier`, `dim_geography`, `dim_account`.
- **`fact_expenses` (4 links)**: `dim_date`, `dim_geography`, `dim_department`, `dim_account`.
- **`fact_budget` (5 links)**: `dim_date`, `dim_geography`, `dim_business_unit`, `dim_department`, `dim_account`.
- **Zero Snowflake Ambiguity**: No dimension-to-dimension links (`dim_business_unit -> dim_product`, `dim_supplier -> dim_product`, `dim_geography -> dim_customer`, `dim_department -> dim_account`) are created in Power BI, preventing ambiguous diamond filter paths and ensuring every one of the 16 relationships remains **Active** and **Single-Direction (`oneDirection`)**.

---

## 2. Explicit DAX Measure Catalog (`59` Measures across `5` Folders)

| Display Folder | Measure Count | Key Measures & Design Pattern |
| :--- | :---: | :--- |
| **`01_Core_PnL`** | 11 | `Total Revenue`, `Gross Sales`, `Total Discounts`, `COGS`, `Gross Profit`, `Operating Expenses`, `R&D Expenses`, `Operating Profit (EBIT)`, `Non-Operating & Tax`, `Net Profit`, `Total Units Sold` |
| **`02_Margins_and_Growth`** | 15 | Ratio-of-sums `DIVIDE()` margins (`Gross Margin %`, `Operating Margin %`, `Net Profit Margin %`, `OpEx Ratio %`, `R&D % of Revenue`, `Avg Discount Rate %`) + Time Intelligence (`Revenue PY`, `Revenue YoY $`, `Revenue YoY %`, `Revenue PM`, `Revenue MoM %`, `Revenue YTD`, `Net Profit PY`, negative-base-guarded `Net Profit YoY %`, `Gross Margin YoY (bps)`) |
| **`03_Budget_and_Variance`** | 21 | Budget baselines (`Budget Revenue`, `Budget COGS`, `Budget Gross Profit`, `Budget OpEx`, `Budget EBIT`, `Budget Non-Op & Tax`, `Budget Net Profit`, `Total Budget (All P&L)`), variances (`$`, `%`, `bps`), `Dept Budget Utilization %`, `Dept Share of Total OpEx %`, and `PnL Line Actual` / `PnL Line Budget` / `PnL Line Variance $` / `PnL Line Variance %` |
| **`04_Customer_and_Product`** | 8 | `Active Customers`, `Order Count`, `ARPC`, `Top 10 Customers Revenue` (`KEEPFILTERS(TOPN(...))`), `Top 10 Customer Concentration %`, `BU Revenue Mix %`, `Supplier COGS Share %`, `Regional Revenue Share %` |
| **`05_UX_and_Polarity`** | 4 | WCAG AA conditional formatting color measures (`Revenue Var Color`, `OpEx Var Color` with inverted cost polarity, `Net Profit Var Color`) returning `#15803D` / `#B91C1C` / `#475569` + `Data Disclosure Footer` |

---

## 3. Key DAX Modeling Patterns Explained

1. **Cross-Account P&L Matrix Pattern (`PnL Line Actual`)**:
   - In `dw.fact_sales`, `account_key` maps to Revenue accounts (`1–3`), while COGS accounts in `dim_account` are `4–6`. Inside a Power BI Matrix grouped by `dim_account[account_name]`, `PnL Line Actual` uses `SWITCH(SELECTEDVALUE(dim_account[statement_section]), ...)` and for `"COGS"` executes `CALCULATE([COGS], REMOVEFILTERS(dim_account), KEEPFILTERS(dim_business_unit[business_unit_key] = _acctKey - 3))`—preserving user BU slicers while accurately placing Hardware, Software, and Services COGS on their exact P&L rows.
2. **Polarity-Aware Conditional Formatting (`OpEx Var Color`)**:
   - `Revenue Var Color` returns Green (`#15803D`) when `Actual > Budget` (`> +0.5%`), whereas `OpEx Var Color` returns Green (`#15803D`) when `Actual < Budget` (`< -0.5%`, i.e., cost savings) and Red (`#B91C1C`) on budget overruns.
3. **Negative Base Protection (`Net Profit YoY %`, `Net Profit Var vs Budget %`)**:
   - Returns `BLANK()` (displayed as `—` or `N/M`) whenever the prior-year or budget profit denominator is `≤ 0`, preventing misleading sign flips.
