# Phase 6: Executive Dashboard (Alternative A) — Power BI Build & Visual Verification Guide

**Document ID**: `FS-P6-02`  
**Approved Design**: **Alternative A — "Executive Boardroom"** *(Approved by Project Owner, 2027-01-01)*  
**Canvas Size**: `1280 × 720` (16:9)  
**Theme File**: [powerbi/theme/finsight-theme.json](../../powerbi/theme/finsight-theme.json)  
**Canvas Background Asset**: [powerbi/assets/finsight_exec_boardroom_bg.svg](../../powerbi/assets/finsight_exec_boardroom_bg.svg)  
**Phase 6 TMDL Add-On**: [powerbi/tmdl/04_phase6_executive_dashboard_extras.tmdl](../../powerbi/tmdl/04_phase6_executive_dashboard_extras.tmdl)

---

## 1. Step 1: Load the Phase 6 Waterfall Bridge & KPI UX Measures (15 Seconds)

1. In PowerShell, copy the Phase 6 TMDL add-on to clipboard:
   ```powershell
   Get-Content -Raw -Encoding UTF8 C:\Users\User\Desktop\FinSight-Enterprise-Intelligence\powerbi\tmdl\04_phase6_executive_dashboard_extras.tmdl | Set-Clipboard
   ```
2. Inside your open **Power BI Desktop** (`FinSight_Enterprise_Intelligence`):
   - Open **TMDL view** → click **`+`** (new tab) → paste (`Ctrl + V`) → click **Apply** → click **Refresh now**.
   - This adds `dim_waterfall_bridge` (5 bridge steps sorted by `step_order`) plus 8 UX/Waterfall measures under `_Measures → 06_Executive_Dashboard_UX`.

---

## 2. Step 2: Configure Canvas & Background (30 Seconds)

1. Rename Page 1 (or add a new page) to **`Executive Overview`**.
2. Click empty canvas → **Format your report page**:
   - **Canvas settings**: Type = `16:9` (`1280 × 720`).
   - **Canvas background**: Image → **Browse** → select `powerbi\assets\finsight_exec_boardroom_bg.svg` → Image fit = **Fit**, Transparency = **`0%`**.
   - Immediately you have the exact Left Navy Navigation Rail (`#14243A`), Teal active indicator (`#14B8A6`), header title, KPI accent strips, and Synthetic Data Disclosure footer!

---

## 3. Step 3: Exact Visual Layout Blueprint (Pixel Coordinates for 1280×720)

Place each visual at these exact **General → Properties → Position & Size** coordinates so alignment matches approved **Alternative A** pixel-for-pixel:

### A. Header Subtitle & Top Slicer Bar (`Y = 16..62`)

| Visual Type | Position `(X, Y)` | Size `(W × H)` | Fields / Measures | Formatting Notes |
| :--- | :---: | :---: | :--- | :--- |
| **Card (Subtitle)** | `(204, 38)` | `480 × 22` | `Dynamic Exec Subtitle` | Callout `9.5pt` `#64748B`, Category label OFF, Background & Border OFF. |
| **Slicer — Year** | `(740, 16)` | `155 × 44` | `dim_date[fiscal_year]` | Style = **Dropdown**, Single select = OFF (default filter `2025` for FY25 view). |
| **Slicer — Region** | `(905, 16)` | `170 × 44` | `dim_geography[region_name]` | Style = **Dropdown**, Title = `Region`. |
| **Slicer — BU** | `(1085, 16)` | `179 × 44` | `dim_business_unit[bu_code]` | Style = **Dropdown**, Title = `Business Unit`. |

### B. Band 1 — 5 Uniform KPI Hero Cards (`Y = 75, H = 96`)

Use Power BI's **Card (new)** visual (or standard Card + Reference Label) for all 5 KPIs:

| # | Card Title | `(X, Y)` | `(W × H)` | Callout Value | Reference Label (Sublabel) | Color Rule (FX → Field Value) |
| :-: | :--- | :---: | :---: | :--- | :--- | :--- |
| 1 | **Total Revenue** | `(204, 75)` | `204 × 96` | `Total Revenue` | `KPI Revenue Sublabel` | `Revenue Var Color` |
| 2 | **Gross Profit** | `(418, 75)` | `204 × 96` | `Gross Profit` | `KPI Gross Profit Sublabel` | `Revenue Var Color` |
| 3 | **Operating Expenses** | `(632, 75)` | `204 × 96` | `Operating Expenses` | `KPI OpEx Sublabel` | `OpEx Var Color` *(Lower = Green!)* |
| 4 | **Operating Profit (EBIT)** | `(846, 75)` | `204 × 96` | `Operating Profit (EBIT)` | `KPI EBIT Sublabel` | `Net Profit Var Color` |
| 5 | **Net Profit** | `(1060, 75)` | `204 × 96` | `Net Profit` | `KPI Net Profit Sublabel` | `Net Profit Var Color` |

### C. Band 2 — Primary Trend & Net Profit Bridge (`Y = 183, H = 260`)

| Visual Type | `(X, Y)` | `(W × H)` | Field Bindings | Key Design System Settings |
| :--- | :---: | :---: | :--- | :--- |
| **Line & Clustered Column Chart** | `(204, 183)` | `664 × 260` | **X-axis**: `dim_date[month_short]`<br>**Column Y**: `Total Revenue` (`#14243A`), `Budget Revenue` (`#CBD5E1`)<br>**Line Y**: `Net Profit Margin %` (`#14B8A6`) | Title: *Monthly Revenue vs. Budget & Net Margin %*<br>Subtitle: *USD Millions & Net Margin %*<br>Legend: Top-Left; Dashed `#E2E8F0` Y-gridlines. |
| **Waterfall Chart** | `(880, 183)` | `384 × 260` | **Category**: `dim_waterfall_bridge[bridge_step]`<br>**Y-axis**: `Net Profit Bridge Value` | Title: *Budget-to-Actual Net Profit Bridge*<br>Colors: Increase `#16A34A`, Decrease `#DC5656`, Total `#14243A` (Rename Total label to `Actual Net Profit`). |

### D. Band 3 — Business Unit & Regional Summary (`Y = 455, H = 228`)

| Visual Type | `(X, Y)` | `(W × H)` | Field Bindings | Key Design System Settings |
| :--- | :---: | :---: | :--- | :--- |
| **Clustered Bar Chart** | `(204, 455)` | `472 × 228` | **Y-axis**: `dim_business_unit[bu_name]`<br>**X-axis**: `Total Revenue`<br>**Tooltips**: `Gross Margin %`, `BU Revenue Mix %` | Title: *Business Unit Revenue & Gross Margin*<br>Direct data labels ON; sort descending by `Total Revenue`. |
| **Table Visual** | `(688, 455)` | `576 × 228` | **Columns**: `dim_geography[region_name]`, `Total Revenue`, `Budget Revenue`, `Regional Rev Var Label`, `Gross Margin %` | Title: *Regional Performance vs. Budget*<br>Apply conditional font color on `Regional Rev Var Label` using `Revenue Var Color` (Field Value). |

---

## 4. Step 4: Mandatory Post-Implementation Verification Checklist (Compare vs. Approved Alternative A)

Before marking **Phase 6** complete, verify all 7 points directly inside Power BI Desktop (filtered to `FY2025`):

- [ ] **Numbers Match 100% (`FY2025`)**: Revenue `$243.84M`, Gross Profit `$118.03M` (`48.4%`), OpEx `$66.11M`, EBIT `$51.91M` (`21.3%`), Net Profit `$39.49M` (`16.2%`).
- [ ] **Waterfall Bridge Ties Out**: `Budget Net Profit ($38.00M)` + `Revenue (+$4.66M)` + `COGS (-$3.35M)` + `OpEx (+$0.44M)` + `Tax (-$0.25M)` = **Total (`$39.49M`)**.
- [ ] **Polarity Check**: `Operating Expenses` under budget (`-0.7%`) displays in **Green (`#15803D`) with `▼`**; `APAC` revenue shortfall (`-3.6%`) displays in **Red (`#B91C1C`) with `▼`**.
- [ ] **Edit Interactions**: Set bar/table cross-filtering to **Filter** (not partial Highlight) on the Waterfall and Combo charts so filtered bridges recalculate cleanly.
- [ ] **Visual Alignment**: Zero overlapping text, zero clipped card values, crisp `#E2E8F0` borders, uniform gutters.
- [ ] **Save & Capture Real Screenshot**: Save `powerbi\FinSight_Enterprise_Intelligence.pbix` (`Ctrl + S`) and save a clean screenshot of the finished Power BI page to `documentation/screenshots/01-executive-dashboard.png` (so we can embed the real Power BI screenshot into `README.md`!).
