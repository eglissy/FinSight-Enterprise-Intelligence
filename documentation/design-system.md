# FinSight Enterprise Intelligence — Design System

**Document Status**: Active Foundation Standard  
**Owner**: FinSight Enterprise Intelligence  
**Applies To**: All Power BI reports, executive wireframes, interactive HTML prototypes, financial tables, and executive visual exports.

---

## 1. Visual Direction & Design Philosophy

**Theme**: *Premium Enterprise Financial Intelligence*

FinSight dashboards are engineered for C-suite executives, CFOs, FP&A leaders, and business unit directors who make high-stakes capital and operational decisions. Every pixel serves clarity, precision, and trust.

### Visual Benchmarks
- **Bloomberg-style Financial Analytics**: High analytical credibility, crisp tabular precision, disciplined hierarchy, and zero fluff.
- **Modern Enterprise Power BI Reports**: Clean card architecture, predictable slicer placement, and effortless drill-down workflows.
- **Premium SaaS Analytics Platforms**: Generous breathing room, hairline borders, calm neutral canvases, and restrained semantic accents.
- **Institutional Corporate Reporting**: Consistent accounting conventions, auditable subtotals, and unambiguous variance signaling.

### Strict Anti-Patterns (Prohibited)
- Generic AI-generated dashboard styles (neon glows, heavy drop shadows, glassmorphism, dark-mode gimmicks without executive need).
- Excessive or decorative gradients on cards, headers, or chart bars.
- Random, rainbow, or inconsistent color assignments across pages.
- Unnecessary animations, pulsing indicators, or spinning gauges.
- Overcrowded canvases packed edge-to-edge with tiny charts.
- Decorative charts added solely to fill empty space (every visual must answer a concrete business question).
- Inconsistent fonts, mixed text alignment, or unformatted raw numbers.

---

## 2. Color System & Contrast Refinements

The palette anchors on FinSight's institutional Navy, Teal, and Neutral foundation, with **WCAG AA contrast refinements** added specifically for small text readability on light surfaces.

### 2.1 Core Brand & Surface Tokens

| Token Name | Hex | Role & Approved Usage | Contrast Note |
| :--- | :--- | :--- | :--- |
| **Primary Navy** | `#14243A` | Top navigation rail, primary headers, primary chart series, primary dark ink on white. | ~15.4:1 on `#FFFFFF` (AAA) |
| **Secondary Navy** | `#203954` | Secondary headers, active nav hover, secondary chart series, sub-headers. | ~11.6:1 on `#FFFFFF` (AAA) |
| **Accent Teal** | `#14B8A6` | Active nav indicator bar (on `#14243A`), chart highlight series, focus accents. | ~6.6:1 on `#14243A` (AA+); *do not use for small text on white (~2.3:1)* |
| **Accent Teal Dark** *(Refined)* | `#0F766E` | Interactive links, active tab labels, and highlighted metric callouts on white surfaces. | ~5.4:1 on `#FFFFFF` (AA) |
| **Neutral Background** | `#F4F6F8` | Main report canvas background (glare-free separation from cards). | Canvas layer |
| **Surface White** | `#FFFFFF` | KPI cards, chart containers, financial tables, filter bar surfaces. | Elevated card layer |
| **Subtle Surface** *(Refined)* | `#F8FAFC` | Table header fills, subtotal row backgrounds, alternating subtle striping. | Structural tint |

### 2.2 Neutral Text & Border Scale

| Token Name | Hex | Usage |
| :--- | :--- | :--- |
| **Ink Primary** | `#14243A` | Page titles, hero KPI values, table totals, primary labels. |
| **Ink Secondary** | `#475569` | Card subtitles, table body text, slicer labels (~7.6:1 on white). |
| **Ink Muted** | `#64748B` | Axis tick labels, metadata, timestamps, synthetic data footers (~4.8:1 on white). |
| **Border Subtle** | `#E2E8F0` | 1px card outlines, horizontal chart gridlines, table row dividers. |
| **Border Strong** | `#CBD5E1` | Input/slicer borders, table header underlines, section dividers. |

### 2.3 Semantic Performance Tokens (With Accessibility Refinements)

> **Design Rationale**: Base `#16A34A` (~3.1:1 on white) and `#DC5656` (~4.0:1 on white) work well for graphical bars, icons, and large KPI figures (≥18pt bold, meeting WCAG ≥3:1), but fall slightly below the 4.5:1 threshold required for small 11–13px badge text. We retain both exact base tokens for charts/icons and pair them with darker accessible text tokens and soft badge fills.

| Semantic State | Primary Graphic / Chart | Accessible Small Text *(Refined)* | Soft Pill Fill *(Refined)* | Usage |
| :--- | :--- | :--- | :--- | :--- |
| **Positive / Favorable** | `#16A34A` | `#15803D` (~4.9:1 on white) | `#ECFDF5` | Favorable variance, target achieved, margin expansion. |
| **Negative / Unfavorable** | `#DC5656` | `#B91C1C` (~6.5:1 on white) | `#FEF2F2` | Unfavorable variance, budget overrun, margin compression. |
| **Warning / Watchlist** *(Refined)* | `#D97706` | `#B45309` (~5.0:1 on white) | `#FFFBEB` | Approaching threshold, partial-period caution, moderate risk. |
| **Neutral / Informational** | `#64748B` | `#475569` (~7.6:1 on white) | `#F1F5F9` | Flat performance (within materiality band), budget/prior-year reference series. |

### 2.4 Data Visualization Series Palette (Ordered)

Always assign multi-series chart colors in strict order—never pick random colors:

1. **Series 1 (Primary Actuals / Focus)**: `#14243A` (Primary Navy)
2. **Series 2 (Secondary / Highlight Driver)**: `#14B8A6` (Accent Teal)
3. **Series 3 (Tertiary Category)**: `#3B6E9C` (Steel Blue)
4. **Series 4 (Comparison / Budget / Prior Year)**: `#94A3B8` (Cool Slate — recedes visually behind Actuals)
5. **Series 5 (Additional Category)**: `#203954` (Secondary Navy)
6. **Series 6 (Other / Catch-all)**: `#CBD5E1` (Light Slate)

*Rule*: If a chart requires more than 5–6 categorical colors, group minor items into **"Other"** or use a ranked horizontal bar chart in a single color (`#14243A`) with one highlighted focus bar (`#14B8A6`).

---

## 3. Typography

### 3.1 Font Family Stack
- **Power BI Reports (Native Standard)**: `Segoe UI` (headings/body) or `Aptos` (modern Microsoft 365 / Power BI clean corporate sans-serif), paired with `Segoe UI Semibold` for hierarchy. Both `Segoe UI` and `Aptos` deliver crisp, reliable rendering across Power BI Desktop, Microsoft Excel, and corporate exports.
- **HTML Prototypes / Web Mockups**: `'Inter', 'Segoe UI', 'Aptos', -apple-system, BlinkMacSystemFont, sans-serif`.
- **Numeric Tabular Alignment**: Always enable `font-variant-numeric: tabular-nums` in HTML/CSS and select consistent fixed-width decimal alignment in Power BI matrices/tables so columns of numbers align vertically by decimal point.

### 3.2 Typographic Scale

| Element | Size | Weight | Color | Line Height / Tracking |
| :--- | :--- | :--- | :--- | :--- |
| **Report Page Title** | `20px` (15pt PBI) | SemiBold (600) | `#14243A` | `1.25` / `-0.01em` |
| **Page Subtitle / Scope** | `12px` (9pt PBI) | Regular (400) | `#64748B` | `1.4` |
| **Section Header** | `14px` (10.5pt PBI) | SemiBold (600) | `#203954` | `1.3` / uppercase optional at `11px` + `0.06em` tracking |
| **Card / Visual Title** | `13px`–`14px` (10pt PBI) | SemiBold (600) | `#14243A` | `1.3` |
| **Card Subtitle (Unit / Period)** | `11px` (8.5pt PBI) | Regular (400) | `#64748B` | `1.35` |
| **KPI Hero Value** | `26px`–`30px` (20–24pt PBI) | Bold (700) | `#14243A` | `1.15` / tabular numerals |
| **KPI Variance Badge** | `12px` (9pt PBI) | SemiBold (600) | Semantic Text | `1.2` |
| **Table Header** | `11px`–`12px` (9pt PBI) | SemiBold (600) | `#475569` | `1.3` |
| **Table Body / Data Cell** | `12px`–`13px` (9–10pt PBI) | Regular (400) | `#14243A` | `1.4` / tabular numerals |
| **Axis Labels / Footnotes** | `11px` (8–8.5pt PBI) | Regular (400) | `#64748B` | `1.3` |

---

## 4. Spacing & Spatial Rhythm

FinSight uses a strict **8px base spacing unit** (`4px` micro-step allowed only for tight icon/label pairing).

| Spacing Token | Value | Usage |
| :--- | :--- | :--- |
| `space-1` | `4px` | Gap between directional arrow and variance value; title-to-subtitle gap. |
| `space-2` | `8px` | Compact label spacing, slicer pill gaps, compact table cell vertical padding. |
| `space-3` | `12px` | Gutter between KPI cards; tighter Power BI canvas gutters on `1280×720`. |
| `space-4` | `16px` | Standard card internal padding; standard gutter between charts; canvas outer margin. |
| `space-5` | `20px` | Separation between major horizontal dashboard bands (KPI strip → Charts → Table). |
| `space-6` | `24px` | Large layout breathing room in widescreen (`1440px+`) executive layouts. |

### Card Container Styling
- **Background**: `#FFFFFF`
- **Border**: `1px solid #E2E8F0`
- **Border Radius**: `6px`–`8px` (subtle, architectural—never pill-shaped cards)
- **Shadow**: None or ultra-subtle flat elevation (`0 1px 2px rgba(20, 36, 58, 0.04)`)—rely on `#F4F6F8` canvas vs. `#FFFFFF` card contrast and crisp `1px` borders instead of heavy drop shadows.
- **Whitespace Rule**: Maintain 20–25% visual breathing room across every page so executives can scan without cognitive overload.

---

## 5. Dashboard Grid & Page Architecture

### 5.1 Canvas Standards
- **Power BI Standard Canvas**: `1280 × 720` (16:9) for universal laptop/projector compatibility, or `1440 × 810` (16:9) for high-density executive financial models.
- **Grid System**: **12-column logical grid** with uniform `12px`–`16px` gutters and `16px` outer margins. Every card's left and right edges must snap strictly to grid columns—never allow misaligned "staircase" edges.

### 5.2 Executive Visual Hierarchy (Top-to-Bottom Scan)

```text
+----------------------------------------------------------------------------+
| [Nav] | Page Title · Period · Scope          [Global Slicers] [Reset]      |
+-------+--------------------------------------------------------------------+
|       | [ KPI 1 ]   [ KPI 2 ]   [ KPI 3 ]   [ KPI 4 ]   [ KPI 5 ]          |
|       +--------------------------------------------------------------------+
|  Nav  | [ Primary Trend / Variance Bridge (8 cols) ] [ Drivers (4 cols) ]  |
|  Rail |                                                                    |
|       +--------------------------------------------------------------------+
|       | [ Segment Breakdown (5 cols) ] [ Financial Matrix / Table (7 cols)]|
|       +--------------------------------------------------------------------+
|       | Footer: Data Freshness · Currency/Units · Data Provenance Notice   |
+-------+--------------------------------------------------------------------+
```

- **Maximum Visual Density**: Limit each page to **4–6 KPI cards** in the top strip plus **3–5 analytical visuals/tables** below. If a page needs more, split into a dedicated analytical tab or drill-through page.

---

## 6. KPI Card Standards

Every KPI card in FinSight follows a standardized, scannable 4-part anatomy:

1. **Header Row**: Concise KPI label (`12px` SemiBold `#475569`) + optional unit/timeframe context (`YTD`, `FY26`).
2. **Hero Value**: Primary formatted figure (`26px`–`30px` Bold `#14243A`, tabular numerals).
3. **Variance / Benchmark Row**: Paired comparison against Budget, Forecast, or Prior Year showing:
   - Directional indicator (`▲` or `▼`)
   - Semantic variance pill or text (`+$1.4M / +8.2%` or `+140 bps`)
   - Explicit baseline label (`vs. Budget`, `vs. PY`)
4. **Optional Micro-Context**: Either a clean 1-line target note (`Target: $18.0M`) or a restrained sparkline (`1.5px` stroke `#203954` / `#14B8A6`, no axes/gridlines).

**Card Discipline**:
- Never place a standalone number on a KPI card without a benchmark/comparison context.
- Keep all KPI cards in a row identical in height, alignment, and label structure.
- Use a subtle `3px` top accent bar only if needed to distinguish primary headline KPIs—avoid rainbow borders on every card.

---

## 7. Chart Standards

### 7.1 Business-Question Chart Selection Matrix

| Analytical Purpose | Approved Chart Types | Avoid |
| :--- | :--- | :--- |
| **Trend over time** | Line chart, subtle area chart (low-opacity fill ≤10%) | Vertical bars for >12 time points; 3D lines |
| **Category comparison / Ranking** | Horizontal bar chart (sorted descending), vertical column chart | Pie/donut charts with >4 categories; radar charts |
| **Financial bridge / Variance walk** | Waterfall chart (Start `#14243A`, Increase `#16A34A`, Decrease `#DC5656`, Total `#203954`) | Stacked columns trying to show net walk |
| **Actual vs. Budget / Target** | Clustered bar/column with reference marker, bullet chart, or variance lollipop/bar | Dual unrelated y-axes |
| **Part-to-whole composition** | 100% stacked bar (≤5 segments), donut chart (strictly ≤4 segments with total in center) | Exploded pie charts, 3D pies, >5 slices |
| **Exact multi-line financial figures** | Structured financial table / matrix with subtotal hierarchy | Cramming 20 values onto a busy chart |

### 7.2 Chart Styling Rules
- **Titles**: State what the visual measures or answers (e.g., *"Revenue vs. Budget by Month"* or *"Operating Margin Improved +140 bps Driven by Enterprise Mix"*), with a muted subtitle noting unit & scope (`USD Millions · FY2026 YTD`).
- **Zero Baseline**: Bar and column charts **must start at zero** so visual length is honest. Line charts may use a non-zero baseline only when clearly labeled and analytically necessary (e.g., tight margin movements).
- **Gridlines & Axes**: Use light horizontal gridlines (`#E2E8F0`, dashed or 1px subtle) only; remove vertical gridlines on bar/column charts; remove redundant axis titles when units are clearly stated in the subtitle.
- **Direct Labeling**: Label key values cleanly on bars/endpoints; hide redundant y-axis if every bar is directly labeled and clutter-free.
- **Legends**: Place legends top-left directly under the chart subtitle (or label lines directly at the right endpoint). Never bury legends at the bottom where eyes must jump back and forth.
- **Dual-Axis Caution**: Avoid dual y-axes unless comparing two tightly linked metrics (e.g., Revenue bars + Gross Margin % line) with unmistakable color-coded axis labels.

---

## 8. Financial Table & Matrix Standards

Financial tables (P&L summaries, Departmental OpEx, Cash Flow statements, Account Drill-Downs) are core to FinSight and must look like institutional financial statements:

- **Alignment**:
  - Text dimensions (Account, Department, Region): **Left-aligned**.
  - Numeric columns (Actual, Budget, Variance `$`, Variance `%`, Margin `%`): **Right-aligned** with tabular numerals and identical decimal precision within each column.
  - Column headers: Match the alignment of the data below them (left for text, right for numbers).
- **Hierarchy & Subtotals**:
  - Detail line items: Regular (`400`), slight left indent (`12px`–`16px`) under category headers.
  - Subtotals (e.g., Gross Profit, Total OpEx, EBITDA): SemiBold (`600`), `#F8FAFC` background, `1px solid #CBD5E1` top border.
  - Grand Total (e.g., Net Income): Bold (`700`), `#F1F5F9` background, `1.5px solid #14243A` top border and double/crisp bottom border.
- **Row Density**: Comfortable row height (`32px`–`36px`) with crisp `1px solid #E2E8F0` horizontal dividers and no vertical cell grid clutter.
- **Restrained Conditional Formatting**: Highlight **variance columns only** using accessible semantic text (`#15803D` / `#B91C1C`), subtle variance pills, or clean inline data bars. Never turn entire tables into rainbow heatmaps.

---

## 9. Filter Placement & Interaction Conventions

- **Global Slicer Zone**: Place report-wide filters (Fiscal Year, Period/Quarter, Entity/Region, Scenario/Version) in a single predictable location:
  - **Option A (Preferred for Executive Pages)**: Dedicated **Top Filter Bar** directly beneath or inline with the page header (`44px`–`48px` height, `#FFFFFF` or subtle `#F8FAFC` bar with dropdown slicers).
  - **Option B (Preferred for Deep-Dive / FP&A Pages)**: **Collapsible Left Filter Rail** (`220px`–`240px`) when 5+ filters are required.
- **Never Scatter Slicers**: Do not place stray slicers floating randomly between charts.
- **Active Filter Transparency**: Always display active selections clearly (e.g., dropdown showing `FY2026 · All Entities · USD`) and provide a clear **Reset Filters** control.
- **Slicer Sync & Cross-Filtering**:
  - Sync global time and entity slicers consistently across pages where analytically appropriate.
  - Edit Power BI visual interactions intentionally: default cross-filtering to **Filter** (not partial Highlight) on bar/line charts where partial highlighting creates unreadable slivers.

---

## 10. Navigation Conventions

- **Primary Navigation**:
  - **Left Vertical Sidebar** (`200px`–`220px` wide in `#14243A` Primary Navy, collapsible to `56px` icon rail) for multi-page enterprise suites (5+ pages), OR
  - **Clean Horizontal Top Tab Strip** for compact executive packs (3–5 pages).
- **Active State Styling**:
  - On dark `#14243A` rail: `#203954` active surface fill + `3px` left `#14B8A6` Accent Teal bar + `#FFFFFF` SemiBold label.
  - On light top bar: `#14243A` SemiBold label + `2px` bottom `#0F766E` / `#14B8A6` indicator bar.
- **Page Naming**: Short, executive-domain names (2–3 words max): e.g., `Executive Overview`, `P&L Analysis`, `Cash & Liquidity`, `Expense Control`, `Variance Deep Dive`.
- **Drill-Through & Back Navigation**: Every hidden drill-through page must display a consistent top-left `← Back` button and a dynamic header showing the filtered entity/account context.

---

## 11. Financial Number Formatting Standards

Consistent formatting builds immediate executive trust. Apply these conventions across every KPI card, chart label, tooltip, and table:

| Metric Type | Display Format | Examples | Rules |
| :--- | :--- | :--- | :--- |
| **Headline Currency (Large)** | Scaled to `B`, `M`, or `K` | `$142.8M`, `$4.65M`, `$840K` | Use consistent scale across a single chart or table column; 1–2 decimals for `M`/`B`, 0–1 for `K`. |
| **Exact Table Currency** | Whole currency or `$K` noted in header | `$1,245,890` or `1,246` *(in $K)* | Always declare scale in column/table subtitle (`USD in Thousands`). |
| **Negative Currency** | Accounting parentheses in tables; consistent sign in KPIs | `($420K)` in tables; `-$420K` or `($420K)` in KPI deltas | Never mix `-$420K` and `($420K)` within the same table or visual. |
| **Percentages (Margins / Shares)** | `0.0%` | `42.6%`, `8.4%` | Consistently 1 decimal place for financial margins and growth rates. |
| **Margin / Rate Variances** | Basis points (`bps`) or percentage points (`pp`) | `+140 bps`, `-65 bps`, `+1.4 pp` | Always use `bps` (`100 bps = 1.00 pp`) or `pp` for changes in percentages—never ambiguous `% of %`. |
| **Multiples / Ratios** | `0.0x` or `0.00x` | `2.4x`, `1.35x` | Use for Leverage (`Debt/EBITDA`), Current Ratio, Inventory Turnover. |
| **Days / Operational Counts** | Whole integer with unit | `42 days`, `1,280` | Use thousand separators for counts ≥1,000 (e.g., DSO, Headcount, Orders). |
| **Zero / Missing / Not Meaningful** | `—` or `N/M` | `—` (zero/blank), `N/M` (negative prior-year `%` base) | Never display `NaN`, `Infinity`, `(Blank)`, or misleading `+9,999%`. |

---

## 12. Positive & Negative Performance Indicators (Polarity Rules)

Never hardcode "Up = Green, Down = Red." Financial analytics requires **polarity-aware signaling**:

| Metric Polarity | Examples | Movement Above Baseline (`+`) | Movement Below Baseline (`-`) |
| :--- | :--- | :--- | :--- |
| **Higher is Better** | Revenue, Gross Profit, Gross Margin %, EBITDA, Net Income, Free Cash Flow, Cash Balance | **Favorable** — Green (`#15803D` / `#16A34A`) + `▲` | **Unfavorable** — Red (`#B91C1C` / `#DC5656`) + `▼` |
| **Lower is Better** | COGS, Operating Expenses (OpEx), OpEx % of Revenue, DSO, Churn Rate, Debt/EBITDA | **Unfavorable** — Red (`#B91C1C` / `#DC5656`) + `▲` | **Favorable** — Green (`#15803D` / `#16A34A`) + `▼` |
| **Neutral / Materiality Band** | Variances within `±0.5%` or purely informational metrics (e.g., FX rates, headcount plan) | **Neutral** — Slate (`#475569` / `#64748B`) | **Neutral** — Slate (`#475569` / `#64748B`) |

### Mandatory Dual Encoding
Always pair color with a **non-color cue** (`▲`/`▼` directional triangle AND explicit `+`/`-` or `Fav`/`Unfav` label) so users with red-green color vision deficiency interpret every KPI effortlessly.

---

## 13. Accessibility & Readability Standards

- **WCAG 2.1 AA Contrast**:
  - Normal text (`<18px`): minimum **4.5:1** contrast ratio (enforced via `#14243A`, `#475569`, `#64748B`, `#0F766E`, `#15803D`, `#B91C1C` on `#FFFFFF`).
  - Large text (`≥24px` or `≥18.6px` bold) and UI/chart elements: minimum **3.0:1** contrast ratio.
- **Colorblind Safety**: Never rely solely on green vs. red to encode meaning—pair with arrows (`▲`/`▼`), explicit signs (`+`/`-`), or text tags (`Fav`/`Unfav`).
- **Minimum Font Sizes**: Never set readable report text below `11px` (`8pt` in Power BI); body and table cells should sit at `12px`–`13px` (`9–10pt`).
- **Power BI Accessibility Hygiene**:
  - Configure logical **Tab Order** matching top-to-bottom visual reading order.
  - Populate **Alt Text** on key visuals summarizing what the chart tracks (or dynamic DAX alt text where supported).
  - Keep high-contrast borders (`#E2E8F0` / `#CBD5E1`) visible in print and PDF exports.

---

## 14. Power BI Theme Token Reference (Starter Specification)

When FinSight enters the Power BI implementation phase, generate a dedicated Power BI JSON theme mapped directly to these verified tokens:

```json
{
  "name": "FinSight Enterprise Intelligence",
  "dataColors": [
    "#14243A",
    "#14B8A6",
    "#3B6E9C",
    "#94A3B8",
    "#203954",
    "#CBD5E1"
  ],
  "background": "#FFFFFF",
  "foreground": "#14243A",
  "tableAccent": "#14243A",
  "good": "#16A34A",
  "neutral": "#64748B",
  "bad": "#DC5656",
  "textClasses": {
    "title": { "fontFace": "Segoe UI Semibold", "fontSize": 10, "color": "#14243A" },
    "callout": { "fontFace": "Segoe UI Bold", "fontSize": 22, "color": "#14243A" },
    "header": { "fontFace": "Segoe UI Semibold", "fontSize": 9, "color": "#475569" },
    "label": { "fontFace": "Segoe UI", "fontSize": 9, "color": "#64748B" }
  }
}
```

---

## 15. Governance, Approved Design Decisions & Review Log

### Approved Dashboard Design Decisions
- **Module 1 — Executive Dashboard (`ADR-015`, Approved `2027-01-01`)**: Selected **Alternative A ("Executive Boardroom")** after reviewing three browser-verified alternatives (`01-executive-dashboard-design-review.md`).
  - **Approved Shell**: `1280 × 720` 16:9 canvas with `188px` Left Primary Navy (`#14243A`) navigation rail and `3.5px` Accent Teal (`#14B8A6`) active bar—adopted as the consistent navigation shell across all 6 FinSight Power BI modules.
  - **Approved Page 1 Structure**: Top Header + 3 Global Dropdown Slicers → 5 uniform KPI Hero Cards (with polarity-aware reference labels) → Monthly Revenue vs. Budget & Net Margin % Combo Chart + Budget-to-Actual Net Profit Waterfall Bridge → Business Unit Profitability Bars + Regional Performance Summary Table → Persistent Simulated-Data Disclosure Footer.
  - **Canvas Background Asset**: [powerbi/assets/finsight_exec_boardroom_bg.svg](../powerbi/assets/finsight_exec_boardroom_bg.svg).
- **Module 2 — Financial Performance Analytics (`ADR-016`, Approved `2027-01-01`)**: Selected **Alternative 2A ("Institutional P&L Command")** after reviewing three browser-verified alternatives (`01-phase7-design-review.md`).
  - **Approved Page 2 Structure**: Inherits `ADR-015` `188px` Left Navy Rail (Teal active highlight on `Financial Performance`) + 3 Global Dropdown Slicers (`Fiscal Year`, `Region`, `Department`) → 4 Financial Health KPI Cards (`Total OpEx`, `Gross Margin %`, `OpEx Ratio %`, `Total COGS`) → Left Hero `62%` Complete 18-Account P&L Statement Table (`4000`–`7200`, `totals=false` to prevent mixed-sign sum) + Right `38%` Stacked Drivers (Departmental OpEx Variance Bar + 4-Year Cost Structure & Operating Leverage `100%` Stacked Column).
  - **Canvas Background Asset**: [powerbi/assets/finsight_financial_perf_bg.svg](../powerbi/assets/finsight_financial_perf_bg.svg).
- **Module 3 — Customer & Product Intelligence (`ADR-017`, Approved `2027-01-01`)**: Selected **Alternative 3A ("Commercial & Margin Diagnostics")** after reviewing three browser-verified alternatives (`01-phase7-design-review.md`).
  - **Approved Page 3 Structure**: Inherits `ADR-015` `188px` Left Navy Rail (Teal active highlight on `Customer & Product`) + 3 Global Dropdown Slicers (`Fiscal Year`, `Segment`, `Business Unit`) → 5 Commercial KPI Cards (`Active Customers`, `Top-10 Concentration`, `Avg Discount %`, `Blended Gross Margin`, `Peak Supplier Shock`) → Balanced 2×2 Grid: Customer Segment Revenue & GM Mix + Product Category Revenue & Margin Profile (top) and Supplier COGS Shock Monitor + Country Revenue & Discounting Leakage Matrix (bottom).
  - **Canvas Background Asset**: [powerbi/assets/finsight_customer_product_bg.svg](../powerbi/assets/finsight_customer_product_bg.svg).
- **Module 4 — Financial Forecasting (`ADR-018`, Approved `2027-01-01`)**: Selected **Alternative 4A ("Trajectory & Accuracy Command")** after reviewing three browser-verified alternatives (`01-phase8-design-review.md`).
  - **Approved Page 4 Structure**: Inherits `ADR-015` `188px` Left Navy Rail (Teal active highlight on `Financial Forecasting`) + 3 Slicers (`Scenario`, `Region`, `Business Unit`) → 4 Forecast KPI Cards (`FY26 Forecast Rev`, `FY26 Forecast OpEx`, `FY26 Forecast Net Profit`, `FY25 Unseen Holdout WAPE`) → Full-Width 60-Month Actual-to-Forecast & 80% Confidence Band Line Chart → Bottom 50/50 Split (Monthly Seasonal Index Combo + FY25 Unseen Holdout Backtest Scorecard).
  - **Canvas Background Asset**: [powerbi/assets/finsight_forecasting_bg.svg](../powerbi/assets/finsight_forecasting_bg.svg).
- **Module 5 — Strategic Scenario Analysis (`ADR-019`, Approved `2027-01-01`)**: Selected **Alternative 5A ("Executive What-If Simulator")** after reviewing three browser-verified alternatives (`01-phase8-design-review.md`).
  - **Approved Page 5 Structure**: Inherits `ADR-015` `188px` Left Navy Rail (Teal active highlight on `Strategic Scenarios`) + prominent Simulated Stress Scenario badge → 4 Live Simulated KPI Cards (`Simulated Rev`, `Simulated GM %`, `Simulated EBIT`, `Simulated Net Profit vs Base`) → Left 30% Interactive What-If Control Panel (`Volume`, `Pricing`, `COGS`, `OpEx`) + Right 70% Scenario Net Profit Bar (`FY25 Act / Worst / Base / Best / Custom What-If`), Scenario P&L Matrix, and `+1%` Lever Tornado Sensitivity Chart.
  - **Canvas Background Asset**: [powerbi/assets/finsight_scenarios_bg.svg](../powerbi/assets/finsight_scenarios_bg.svg).

### Mandatory Design Review Workflow
- Every major dashboard page must pass the **Design Review Workflow** defined in [.agents/rules/dashboard-design.md](../.agents/rules/dashboard-design.md):
  1. Identify target audience, business purpose, and KPIs.
  2. Propose **three distinct design alternatives** with visual mockups and documented pros/cons.
  3. Review and wait for explicit approval.
  4. Implement in the actual target BI tool (**Microsoft Power BI**—never confuse an HTML prototype with a finished Power BI report).
  5. **Compare the final implementation against the approved design** and correct any spacing, typography, alignment, or visual inconsistencies.
  6. Document approved design decisions in this file, capture real screenshots under `documentation/screenshots/`, and update GitHub documentation & `README.md`.
- **Data Disclosure Footer**: Every page displaying simulated or synthetic data must include a clean, legible footer notice (e.g., *`FinSight Enterprise Intelligence · Simulated Dataset for Analytical Demonstration · USD`*).
