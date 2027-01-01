# Phase 5: Power BI Data Modeling & 3-Way Reconciliation Guide

**Status**: TMDL Model, 59 DAX Measures & FinSight JSON Theme Built & Statically Validated (`4 / 4` PASS) — Ready for Live Power BI Desktop Execution & 3-Way Verification  
**Power BI Desktop Version Verified**: `2.161.851.0` (`C:\Program Files\Microsoft Power BI Desktop\bin\PBIDesktop.exe`)

---

## 1. Step-by-Step Deployment Inside Power BI Desktop (~5 Minutes)

1. **Open Power BI Desktop** (`2.161.851.0`) and start a **Blank Report**.
2. **Import the FinSight Theme**:
   - Go to **View → Themes dropdown → Browse for themes** → select [powerbi/theme/finsight-theme.json](../../powerbi/theme/finsight-theme.json).
   - Verify canvas turns FinSight Neutral (`#F4F6F8`) and palette loads Navy (`#14243A`) & Teal (`#14B8A6`).
3. **Apply the 3 TMDL Scripts via TMDL View** *(left sidebar → **TMDL view** icon)*:
   - **Step 3a**: Copy contents of [01_load_star_schema_tables.tmdl](../../powerbi/tmdl/01_load_star_schema_tables.tmdl) → paste into TMDL View → click **Apply** → click **Refresh** (when prompted for PostgreSQL credentials for `localhost:5432 / finsight_dw`, choose **Database** authentication, enter `postgres` + your local password, and confirm encryption setting if prompted for localhost).
   - **Step 3b**: Open a new TMDL tab → paste [02_star_schema_relationships.tmdl](../../powerbi/tmdl/02_star_schema_relationships.tmdl) → click **Apply**.
   - **Step 3c**: Open a new TMDL tab → paste [03_finsight_dax_measures.tmdl](../../powerbi/tmdl/03_finsight_dax_measures.tmdl) → click **Apply**.
4. **Inspect Model View**:
   - Click **Model view** on the left sidebar and verify **16 active `1:*` single-direction arrows** flowing from Dimensions into `fact_sales` (7), `fact_expenses` (4), and `fact_budget` (5), with ZERO bi-directional arrows.
5. **Save as Power BI Project (`.pbip`)**:
   - Go to **File → Save As** → change file type to **Power BI project files (`*.pbip`)** → save as:
     `c:\Users\User\Desktop\FinSight-Enterprise-Intelligence\powerbi\FinSight_Enterprise_Intelligence.pbip`

---

## 2. Mandatory Three-Way Reconciliation Check (`PostgreSQL = Excel = Power BI`)

On Page 1 (temporarily named `QA_Reconciliation`), place a single **Table** visual with `dim_date[fiscal_year]` on rows and these 8 measures from `_Measures`:
`Total Revenue`, `COGS`, `Gross Profit`, `Gross Margin %`, `Operating Expenses`, `Operating Profit (EBIT)`, `Non-Operating & Tax`, `Net Profit`, plus a card for `Total Budget (All P&L)`.

Verify that **every single figure matches to `$0.00` exact variance**:

| Fiscal Year | Expected `Total Revenue` | Expected `COGS` | Expected `Gross Profit` | Expected `Operating Expenses` | Expected `EBIT` | Expected `Non-Op & Tax` | Expected `Net Profit` |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **2022** | `$181,875,431.89` | `$95,197,497.11` | `$86,677,934.78` | `$50,575,893.01` | `$36,102,041.77` | `$8,757,339.67` | `$27,344,702.10` |
| **2023** | `$201,379,744.62` | `$103,637,334.38` | `$97,742,410.24` | `$55,491,393.31` | `$42,251,016.93` | `$10,085,894.44` | `$32,165,122.49` |
| **2024** | `$220,850,987.20` | `$114,238,844.01` | `$106,612,143.19` | `$60,720,263.80` | `$45,891,879.39` | `$11,125,541.64` | `$34,766,337.75` |
| **2025** | `$243,839,379.90` | `$125,813,238.57` | `$118,026,141.33` | `$66,113,816.88` | `$51,912,324.45` | `$12,422,409.01` | `$39,489,915.44` |
| **Total** | **`$847,945,543.61`** | **`$438,886,914.07`** | **`$409,058,629.54`** | **`$232,901,367.00`** | **`$176,157,262.54`** | **`$42,391,184.76`** | **`$133,766,077.78`** |

- **`Total Budget (All P&L)` Expected Total**: **`$1,552,846,288.99`**
- **`Gross Margin %` Total**: **`48.2%`** (`48.24%`) | **`Net Profit Margin %` Total**: **`15.8%`** (`15.78%`)

Once you confirm these numbers tie out inside Power BI Desktop and save the `.pbip` project, Phase 5 achieves full **3-Way Reconciliation Sign-Off (`QA-05`)**, unlocking **Phase 6: Executive Dashboard (Three Design Alternatives Review)**!
