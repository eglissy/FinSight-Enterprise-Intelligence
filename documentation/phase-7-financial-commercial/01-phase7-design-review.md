# Phase 7: Financial Performance & Customer/Product Dashboards — Three Visual Design Alternatives Review

**Document ID**: `FS-P7-01`  
**Status**: Design Review Gate — Awaiting Project Owner Selection Before Power BI Implementation  
**Interactive Visual Mockup**: [phase7-design-alternatives.html](./phase7-design-alternatives.html) *(Design Wireframe Only — Final Deliverable Built in Microsoft Power BI)*  
**Design System Reference**: [documentation/design-system.md](../design-system.md) · [.agents/rules/dashboard-design.md](../../.agents/rules/dashboard-design.md)  
**Inherited Suite Architecture**: `ADR-015` — Unified `188px` Left Primary Navy (`#14243A`) Navigation Rail with `#14B8A6` Teal active indicator across all `1280 × 720` report pages.

> **Data & Deliverable Disclosure**: Every number shown in this specification and its wireframes is extracted directly from validated **FY2022–FY2025 NEXORA GLOBAL Simulated / Synthetic Portfolio Data (`seed=42`)**, reconciled to `$0.00` against PostgreSQL `finsight_dw`. Per FinSight governance, HTML mockups are **visual design review artifacts only**—approved layouts will be implemented as native Power BI PBIR pages inside `powerbi/FinSight_Enterprise_Intelligence.pbip`.

---

## PART A — Module 2: Financial Performance Analytics (`BQ-05` to `BQ-08`)

### 1. Dashboard Foundations

- **Target Audience**: Chief Financial Officer (CFO), FP&A Lead, Corporate Controller, and Department Heads.
- **Business Purpose**: Move from the Executive Dashboard's high-level summary into granular **P&L line-item variance accountability**, **departmental OpEx governance**, **fixed vs. variable cost behavior**, and **multi-year operating leverage tracking**—answering `BQ-05`, `BQ-06`, `BQ-07`, and `BQ-08`.
- **Target Canvas**: `1280 × 720` (16:9), inheriting `ADR-015` Left Navy Rail (`Financial Performance` active), FinSight color tokens, tabular numerals, and explicit expense polarity (**Over Budget = Unfavorable ▲ Red `#B91C1C`**, **Under Budget = Favorable ▼ Green `#15803D`**).

### Verified FY2025 Analytical Baseline (Module 2)

| Metric / Analytical View | Verified FY2025 Actual | FY2025 Budget | Variance (Polarity) | Key Business Finding |
| :--- | :---: | :---: | :---: | :--- |
| **Total Revenue (3 Accounts)** | `$243.84M` | `$239.18M` | `+$4.66M / +1.9%` (**Fav ▲**) | Software beat plan by `+6.8%` (`+$4.35M`); Hardware slightly below (`-0.4%`). |
| **Total COGS (3 Accounts)** | `$125.81M` | `$122.46M` | `+$3.35M / +2.7%` (**Unfav ▲**) | Hardware COGS overrun (`+2.3%`) + volume-driven Cloud COGS (`+7.1%`) compressed GM `-40 bps`. |
| **Operating Expenses (10 Accounts)** | `$66.11M` | `$66.55M` | `-$0.44M / -0.7%` (**Fav ▼**) | 5 of 6 departments beat budget (`Ops -$0.31M`, `Sales -$0.17M`); only Marketing over (`+$0.12M / +1.4%`). |
| **Operating Profit (EBIT)** | `$51.91M` | `$50.17M` | `+$1.75M / +3.5%` (**Fav ▲**) | Operating leverage improved `-70 bps` since FY2022 (`OpEx %`: `27.8% → 27.1%`). |
| **Cost Behavior Mix (OpEx)** | `38.0%` Fixed (`$25.09M`) | `37.5%` Semi-Var (`$24.78M`) | `24.6%` Variable (`$16.24M`) | High fixed/semi-variable base amplifies EBIT expansion as revenue scales. |

### Three Distinct Visual Design Alternatives — Module 2

#### Alternative 2A — "Institutional P&L Command" *(Asymmetric Hero P&L Matrix + Right Cost Drivers)*
- **Layout & Visual Focus**:
  - **Top KPI Band (4 Cards)**: `Total OpEx vs. Budget` (`$66.11M`, `-0.7% Fav`), `Gross Margin vs. Plan` (`48.4%`, `-40 bps Unfav`), `Operating Leverage (OpEx %)` (`27.1%`, `-70 bps vs FY22`), `Top Overrun Account` (`Hardware COGS +$1.73M`).
  - **Main Split (62% Left / 38% Right)**:
    - **Left Hero Panel**: Complete **18-Account Structured P&L Statement Matrix** (ordered strictly by `dim_account[display_order]` 10–180: Revenue → COGS → Gross Profit → OpEx → EBIT → Non-Op & Tax → Net Profit) displaying `Actual`, `Budget`, `Var $`, `Var %`, and `Margin %`.
    - **Right Stacked Visuals**: **Departmental OpEx Variance vs. Budget Bar** (`BQ-06`, highlighting Marketing `+$0.12M` Red vs. Ops `-$0.31M` Green) on top + **4-Year Cost Structure & Operating Leverage Trend (`COGS %` / `OpEx %` / `EBIT %`)** (`BQ-07`) below.
- **Advantages**:
  - Gives CFOs and FP&A leaders the institutional, scannable line-by-line P&L tie-out immediately without vertical scrolling fatigue.
  - Visually connects every P&L variance directly to its departmental owner (`BQ-06`) and multi-year leverage trajectory (`BQ-07`).
  - Translates 1:1 into native Power BI `pivotTable` + `clusteredBarChart` + `lineAndStackedColumnChart` with zero clutter.
- **Disadvantages / Trade-Offs**:
  - 18-row P&L matrix requires compact row padding (`10.5–11px` font) to fit all rows cleanly on a `720px` canvas without vertical scrolling.
  - Monthly OpEx seasonality (`BQ-08`) is accessed via cross-filtering or tooltip rather than its own dedicated chart on the page.
- **Best-Fit Stakeholder Use Case**: Monthly Financial Close Reviews and CFO/FP&A variance accountability meetings.

#### Alternative 2B — "Variance & Cost Governance Split" *(Balanced 2-Band Analytical Dashboard)*
- **Layout & Visual Focus**:
  - **Top KPI Band (5 Cards)**: `Total COGS`, `Gross Margin %`, `Total OpEx`, `EBIT Margin %`, `Fixed Cost Share %`.
  - **Middle Band (50% / 50%)**: **Departmental OpEx Actual vs. Budget Variance Bar** (`BQ-06`) left + **Monthly OpEx Pacing vs. Budget Trend (`Jan–Dec`)** (`BQ-08`) right.
  - **Bottom Band (65% / 35%)**: **Collapsible P&L Statement Matrix** (section-level default with drill-down to 18 accounts, `BQ-05`) left + **OpEx Cost Behavior Breakdown (`Fixed / Semi-Variable / Variable`)** (`BQ-07`) right.
- **Advantages**:
  - Explicitly surfaces monthly OpEx pacing (`Jan–Dec`, showing Q1 slight overspend vs. Q4 `-0.25M` savings) and fixed/variable cost structure on the canvas simultaneously.
  - Clean, airy card proportions with generous whitespace; zero cramped table rows because the P&L matrix starts rolled up by section.
- **Disadvantages / Trade-Offs**:
  - Requires clicking `+` expand buttons in Power BI to inspect all 18 individual P&L accounts—less immediate for a CFO wanting a printed/screenshot P&L view.
  - Splits attention across 4 mid/bottom visuals instead of anchoring around one hero P&L statement.
- **Best-Fit Stakeholder Use Case**: Department Heads and Operational Controllers tracking monthly OpEx pacing and spend discipline.

#### Alternative 2C — "FP&A Deep-Dive Workbench" *(3-Column High-Density Financial Cockpit)*
- **Layout & Visual Focus**:
  - **Header Compact KPI Strip**: Inline 4-metric financial ticker integrated below the header bar.
  - **Three Equal-Height Analytical Columns (30% / 42% / 28%)**:
    - **Left Column**: Departmental OpEx Budget Attainment (`6` departments) stacked above Cost Behavior split.
    - **Center Column**: Full 18-Account P&L Statement (`Actual`, `Budget`, `Var %`).
    - **Right Column**: Annual Operating Leverage (`FY22–FY25`) stacked above a **Top Variances Watchlist** (top 3 Unfavorable vs. top 3 Favorable accounts).
- **Advantages**:
  - Bloomberg-style information density: all 4 business questions (`BQ-05`–`BQ-08`) plus automated variance highlights visible at a single glance.
  - Explicitly calls out the largest variances (`Hardware COGS +$1.73M`, `Software Rev +$4.35M`, `Marketing +$0.12M`) so reviewers never miss key exceptions.
- **Disadvantages / Trade-Offs**:
  - Three columns inside the remaining `1092px` width (after the `188px` Left Navy Rail) leave narrower horizontal space for the center P&L table (must drop either `Var $` or `Margin %`).
  - Visually busier for beginner Power BI maintenance and executive board presentations.
- **Best-Fit Stakeholder Use Case**: Power-user FP&A analysts conducting rapid variance triage across multiple dimensions.

---

## PART B — Module 3: Customer & Product Intelligence (`BQ-09` to `BQ-13`)

### 1. Dashboard Foundations

- **Target Audience**: VP of Sales, Product Line Directors, Commercial Operations Lead, and Strategic Procurement / Supply Chain Lead.
- **Business Purpose**: Diagnose **where commercial value is created and where margin is leaking** across customer concentration (`BQ-09`), customer segments (`BQ-10`), product categories & low-margin SKUs (`BQ-11`), supplier cost shocks (`BQ-12`), and country pricing/discounting discipline (`BQ-13`).
- **Target Canvas**: `1280 × 720` (16:9), inheriting `ADR-015` Left Navy Rail (`Customer & Product` active).

### Verified FY2025 Analytical Baseline (Module 3)

| Commercial Dimension | Verified FY2025 Metric | Verified Business Signal (Zero Invented Numbers) |
| :--- | :---: | :--- |
| **Customer Base & Concentration (`BQ-09`)** | `2,355` Active Cust · `16.8%` Top-10 Share | Top 20 = `22.8%`; Top 100 (`4.2%`) = `51.0%`; Top 500 (`21.2%`) = `83.6%`. Healthy diversified B2B base (`ARPC $103.5K`). |
| **Customer Segments (`BQ-10`)** | Enterprise `63.2%` (`47.6%` GM) | Mid-Market (`27.0%`, `49.7%` GM) & SMB (`9.8%`, `49.8%` GM) deliver `+210 bps` higher margin than Enterprise. |
| **Product Mix & Low-Margin SKUs (`BQ-11`)** | Software `74.3%` vs. Hardware `34.2%` GM | `NX-HW-002 PLC-800 Pro` (`$13.68M`, `31.2%` GM) & `NX-HW-012 Actuator` (`$8.40M`, `28.3%` GM) dilute corporate margin. |
| **Supplier COGS Shock (`BQ-12`)** | `SUP-001` `-698 bps` · `SUP-004` `-696 bps` | Post-Jul 2024 unit cost surge at Apex Semiconductor (`37.0% → 30.0%`) & Kuroda Micro-Actuators (`37.1% → 30.2%`). |
| **Country Discounting Leakage (`BQ-13`)** | Avg Discount `6.84%` (`FR 10.5%`, `UK 9.3%`) | France (`45.1%` GM) & UK (`45.7%` GM) trail US (`50.4%`, `5.6%` disc) & Germany (`50.3%`, `5.5%` disc) by `~500 bps`! |

### Three Distinct Visual Design Alternatives — Module 3

#### Alternative 3A — "Commercial & Margin Diagnostics" *(2×2 Structured Quadrant Grid)*
- **Layout & Visual Focus**:
  - **Top KPI Band (5 Cards)**: `Active Customers` (`2,355`, `$103.5K ARPC`), `Top-10 Concentration` (`16.8%` share), `Average Discount %` (`6.84%`, `FR 10.5% watch`), `Software vs. Hardware GM` (`74.3% vs 34.2%`), `Supplier Shock Impact` (`-697 bps` on SUP-001/004).
  - **Middle Band (50% / 50%)**:
    - **Top-Left**: **Customer Segment Revenue & Gross Margin %** (Enterprise / Mid-Market / SMB bars + GM% labels + Top-5 Key Account concentration callout, `BQ-09` & `BQ-10`).
    - **Top-Right**: **Product Category Revenue & Gross Margin %** (Horizontal bar ranked by Revenue with GM% data labels contrasting `74.9%` SCADA vs. `32.7%` Smart PLC, `BQ-11`).
  - **Bottom Band (50% / 50%)**:
    - **Bottom-Left**: **Supplier COGS Shock Monitor** (Structured table comparing Pre- vs. Post-Jul 2024 GM% & `bps` delta for top COGS suppliers, `BQ-12`).
    - **Bottom-Right**: **Country Performance & Discount Leakage Matrix** (8 countries showing `Revenue`, `YoY %`, `Gross Margin %`, and `Avg Discount %` with conditional red flag on France `10.5%` & UK `9.3%`, `BQ-13`).
- **Advantages**:
  - Answers **all five** commercial business questions (`BQ-09`–`BQ-13`) cleanly with zero crowding—every quadrant maps 1:1 to a distinct executive decision.
  - Instantly spotlights both structural margin leaks (**Supplier Shock `-697 bps`** and **France/UK Discounting `10.5% / 9.3%`**) side-by-side at the bottom for immediate action.
  - 100% native Power BI visuals (`card`, `clusteredBarChart`, `tableEx`) with crisp alignment and high readability.
- **Disadvantages / Trade-Offs**:
  - Displays Top-10 concentration as a KPI + Top-5 key account summary rather than a full 2,355-customer Pareto cumulative curve.
  - Shows Product Categories rather than all 48 individual SKUs simultaneously (individual SKU drill-down available via tooltip or cross-filtering).
- **Best-Fit Stakeholder Use Case**: Executive Commercial & Procurement Reviews where Sales, Product, and Supply Chain leaders diagnose margin leakage together.

#### Alternative 3B — "Pareto & Margin Matrix Focus" *(Visual Diagnostic Curves + Exception Tables)*
- **Layout & Visual Focus**:
  - **Top KPI Band (4 Cards)**: `Active Customers`, `Top-10 / Top-20 Share`, `Avg Discount %`, `Bottom-Quartile SKU GM%`.
  - **Middle Band (50% / 50%)**:
    - **Top-Left**: **Customer Concentration Pareto Curve** (`Top 5 → Top 10 → Top 20 → Top 50 → Top 100 → Top 500` cumulative revenue curve hitting `83.6%`, `BQ-09`).
    - **Top-Right**: **SKU Profitability Quadrant Scatter Plot** (`Revenue` on X-axis vs. `Gross Margin %` on Y-axis across product categories/SKUs, exposing high-volume/low-margin hardware outliers in bottom-right quadrant, `BQ-11`).
  - **Bottom Band (50% / 50%)**: **Supplier COGS Exposure Table** (`BQ-12`) left + **Country Margin & Discounting Table** (`BQ-13`) right.
- **Advantages**:
  - High analytical sophistication—classic consulting Pareto curve and BCG/Margin scatter plot impress senior BI recruiters and commercial strategists.
  - Immediately distinguishes *high-volume margin diluters* (`NX-HW-002 PLC-800 Pro` at `$13.68M / 31.2% GM`) from niche low-margin parts.
- **Disadvantages / Trade-Offs**:
  - Scatter plots in Power BI can become visually crowded with 48 overlapping SKU dots unless carefully aggregated or filtered by Business Unit.
  - Customer Segment (`Enterprise` vs. `Mid-Market` vs. `SMB`, `BQ-10`) becomes a secondary slicer/legend rather than a primary ranked visual.
- **Best-Fit Stakeholder Use Case**: Pricing Strategy Workshops and Portfolio Analytics showcases emphasizing advanced visual diagnostics.

#### Alternative 3C — "Two-Column Commercial Split" *(Left: Customer & Geo | Right: Product & Supply)*
- **Layout & Visual Focus**:
  - **Top Compact KPI Strip (4 Cards)**: `2,355 Customers`, `16.8% Top-10`, `48.4% Blended GM`, `6.84% Avg Discount`.
  - **Symmetric Vertical Split (50% Left / 50% Right)**:
    - **Left Pillar — Demand Side (Customers & Markets)**: Segment Share & Margin (`BQ-10`) → Top 5 Key Accounts (`BQ-09`) → Country Revenue & Discounting Table (`BQ-13`).
    - **Right Pillar — Supply Side (Products & Suppliers)**: BU & Category Profitability (`BQ-11`) → Bottom-5 Margin SKUs Alert List → Supplier COGS Shock Watchlist (`BQ-12`).
- **Advantages**:
  - Ultra-logical mental separation between **Demand / Go-to-Market** (Left: VP Sales) and **Product / Supply Cost** (Right: Product & Procurement).
  - Explicitly surfaces both Top-5 Key Accounts and Bottom-5 Low-Margin SKUs by name.
- **Disadvantages / Trade-Offs**:
  - Stacking 3 panels vertically in each column compresses each card's height (~165px each), making charts tighter than the 2×2 grid in Alternative 3A.
  - Harder to compare visual scales horizontally across left and right columns.
- **Best-Fit Stakeholder Use Case**: Joint Sales & Supply Chain S&OP meetings where each leadership team reviews its own vertical column.

---

## 3. Consultant Recommendation

- **Recommended Combination**: **Alternative 2A ("Institutional P&L Command")** for Module 2 + **Alternative 3A ("Commercial & Margin Diagnostics")** for Module 3.
- **Why**:
  1. **Unified Enterprise Suite**: Both inherit `ADR-015`'s exact `188px` Left Navy Navigation Rail, making switching between `Executive Overview`, `Financial Performance`, and `Customer & Product` inside Power BI feel like a single cohesive Bloomberg/enterprise BI application.
  2. **Maximum Business Storytelling**: `2A` makes the full 18-account P&L statement the unmistakable CFO hero alongside departmental accountability and operating leverage, while `3A` cleanly surfaces NEXORA GLOBAL's two biggest hidden margin leaks (**`SUP-001/SUP-004` `-697 bps` supplier shock** and **France `10.5%` / UK `9.3%` discounting leakage**) with crisp native Power BI visuals and zero visual clutter.
  3. **Optional Hybrid**: If you love the **Pareto curve / Margin Scatter** from `3B`, we can blend `3A` with a sleek Category/SKU Margin Scatter in Top-Right (`3A+3B Hybrid`).

---

## 4. Approval Gate

Please review the browser-verified interactive mockups ([phase7-design-alternatives.html](./phase7-design-alternatives.html)) and let us know:
1. **Module 2 (`Financial Performance`)**: Do you approve **Alternative 2A**, **2B**, **2C**, or a hybrid?
2. **Module 3 (`Customer & Product`)**: Do you approve **Alternative 3A**, **3B**, **3C**, or a hybrid?

Once approved, we will implement both pages directly inside `powerbi/FinSight_Enterprise_Intelligence.pbip` with all required DAX measures, page navigation buttons, and updated visual styling.
