# Phase 6: Executive Dashboard — Three Visual Design Alternatives Review

**Document ID**: `FS-P6-01`  
**Status**: Design Review Gate — Awaiting Project Owner Selection Before Power BI Implementation  
**Interactive Visual Mockup**: [executive-dashboard-3-alternatives.html](./executive-dashboard-3-alternatives.html) *(Design Wireframe Only — Final Deliverable Built in Microsoft Power BI)*  
**Design System Reference**: [documentation/design-system.md](../design-system.md) · [.agents/rules/dashboard-design.md](../../.agents/rules/dashboard-design.md)

> **Data & Deliverable Disclosure**: All financial values displayed in the mockups reflect **reconciled FY2025 NEXORA GLOBAL Simulated / Synthetic Portfolio Data** (`$243.84M` Net Revenue, `$39.49M` Net Profit, `$0.00` variance vs. PostgreSQL `finsight_dw`). Per FinSight governance, HTML mockups are **visual design review artifacts only**—the approved layout will be implemented directly inside **Microsoft Power BI Desktop**.

---

## 1. Dashboard Foundations

- **Target Audience**: Chief Executive Officer (CEO), Chief Financial Officer (CFO), Executive Board, and Regional/Business Unit Directors.
- **Business Purpose**: Provide a single, uncluttered 60-second executive view of NEXORA GLOBAL's consolidated top-line growth, profitability, budget adherence, net profit variance drivers, and regional/BU performance—answering **`BQ-01`**, **`BQ-02`**, **`BQ-03`**, and **`BQ-04`**.
- **Target Canvas**: Standard Power BI 16:9 (`1280 × 720`), 12-column grid, FinSight theme (`#14243A`, `#203954`, `#14B8A6`, `#16A34A`/`#15803D`, `#DC5656`/`#B91C1C`, `#F4F6F8`, `#FFFFFF`, `Segoe UI` / `Aptos`, tabular numerals).

### Core Executive KPIs Mapped (Verified FY2025 Baseline)

| KPI | DAX Measure | Verified FY2025 Actual | FY2025 Budget | Variance (Polarity) | YoY vs. FY2024 |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Total Revenue** | `[Total Revenue]` | `$243.84M` | `$239.18M` | `+$4.66M / +1.9%` (**Fav ▲ Green**) | `+10.4%` |
| **Gross Profit & Margin** | `[Gross Profit]` / `[Gross Margin %]` | `$118.03M` (`48.4%`) | `$116.72M` (`48.8%`) | `+$1.31M` / `-40 bps` *(Mix/COGS watch)* | `+10.7%` / `+13 bps` |
| **Operating Expenses** | `[Operating Expenses]` / `[OpEx Ratio %]` | `$66.11M` (`27.1%`) | `$66.55M` (`27.8%`) | `-$0.44M / -0.7%` (**Fav ▼ Green**) | `+8.9%` |
| **Operating Profit (EBIT)** | `[Operating Profit (EBIT)]` / `[Operating Margin %]` | `$51.91M` (`21.3%`) | `$50.17M` (`21.0%`) | `+$1.75M / +3.5%` (**Fav ▲ Green**) | `+13.1%` |
| **Net Profit & Margin** | `[Net Profit]` / `[Net Profit Margin %]` | `$39.49M` (`16.2%`) | `$38.00M` (`15.9%`) | `+$1.49M / +3.9%` (**Fav ▲ Green**, `+31 bps`) | `+13.6%` |

---

## 2. Three Distinct Visual Design Alternatives

### Alternative A — "Executive Boardroom" *(Classic Top-Down Narrative Grid + Left Navy Rail)*

- **Layout Architecture**:
  - Dedicated **Left Navy Navigation Rail** (`188px`, `#14243A`) with `#14B8A6` Teal active module bar.
  - Clean **Top Header + Global Filter Bar** (`Fiscal Year`, `Region`, `Business Unit`, `Reset`).
  - **Band 1**: 5 uniform executive KPI cards (`Revenue`, `Gross Profit`, `OpEx`, `EBIT`, `Net Profit`) with Budget variance pills & polarity arrows.
  - **Band 2 (8/4 Split)**: Monthly Revenue vs. Budget & Net Margin % combo chart (left) + **Budget-to-Actual Net Profit Waterfall Bridge** (`$38.00M → +$4.66M Rev → -$3.35M COGS → +$0.44M OpEx → -$0.25M Tax → $39.49M Actual`, right).
  - **Band 3 (6/6 Split)**: Business Unit Revenue & Gross Margin % comparison (left) + Regional Performance Summary Table (right).
- **Advantages**:
  - Effortless top-to-bottom executive reading flow (scannable in under 30 seconds by a CEO or Board member).
  - Left Navy navigation rail scales seamlessly across all 6 FinSight modules (Executive BI, Financial Perf., Customer & Product, Forecasting, Scenarios, Reports).
  - The Budget-to-Actual Net Profit Waterfall Bridge immediately exposes the core FY2025 story (*Revenue beat + OpEx savings overcame the -$3.35M Hardware COGS overrun*).
  - Easiest to build cleanly and maintain pixel-perfect alignment in native Power BI Desktop.
- **Disadvantages / Trade-Offs**:
  - Left navigation rail consumes ~15% of horizontal canvas width (`188px`), leaving less space for wide multi-column financial tables.
  - Shows high-level Regional summary rather than full line-by-line P&L statement detail (which lives on Module 2).
- **Best-Fit Use Case**: Flagship landing page for a multi-page enterprise BI suite presented to CEOs, Boards, and portfolio recruiters.

---

### Alternative B — "Bloomberg CFO Cockpit" *(High-Density Analytical + Top Tab Strip)*

- **Layout Architecture**:
  - Sleek **Top Navy Header + Inline Module Tab Strip** (reclaiming full `1280px` horizontal width!).
  - **Band 1**: Compact **6-Card Inline KPI Ticker** (adds `R&D % of Rev` or `YoY Growth` alongside the 5 P&L KPIs) with subtle embedded sparklines.
  - **Main Split (5 cols Left / 7 cols Right)**:
    - **Left Focal Panel (5 cols)**: Institutional **Full Management P&L Statement Matrix** (Revenue → COGS → Gross Profit → OpEx → EBIT → Non-Op & Tax → Net Profit showing `Actual`, `Budget`, `Var $`, `Var %`, `Margin %`, bold subtotals).
    - **Right Stacked Visuals (7 cols)**: Monthly Actual vs. Budget Revenue & Net Profit Trend (top) + Regional & Business Unit Variance Horizontal Bars (bottom).
- **Advantages**:
  - Maximum financial precision: CFOs and FP&A leaders see the complete reconciled P&L statement *simultaneously* with trend and variance visuals on page 1.
  - Full-width `1280px` canvas eliminates side-rail width squeeze, allowing generous table column padding.
  - Strong "Bloomberg / institutional corporate finance" aesthetic that differentiates immediately from typical retail dashboards.
- **Disadvantages / Trade-Offs**:
  - Higher visual density—can feel intense for non-financial executives (e.g., commercial VPs or Board observers) who prefer visual variance bridges over full P&L rows.
  - Top tab bar becomes crowded if the suite later grows beyond 6–7 pages.
  - Duplicates some P&L matrix detail already planned for Module 2 (*Financial Performance Analytics*).
- **Best-Fit Use Case**: CFO-first FP&A monthly close reviews where line-item statement tie-out is the hero element.

---

### Alternative C — "Strategic Driver & Mix Focus" *(Asymmetric Hero + Executive Insights Rail)*

- **Layout Architecture**:
  - **Left Context & Slicer Rail** (`220px`, `#FFFFFF` / subtle `#F8FAFC`) containing vertical global slicers + a concise **Executive Takeaways Callout Card** (3 verified data bullets: Hardware COGS shock, Software 74.3% GM engine, APAC -3.6% watchlist).
  - **Top Analytical Hero (4/8 Asymmetric Split)**: Compact **2×2 Hero KPI Grid** (Revenue, Gross Margin %, OpEx & Ratio, Net Profit & Margin) on the left paired with an expanded **Full-Year Monthly Revenue vs. Budget Trajectory** on the right.
  - **Bottom 3-Column Driver Strip (4/4/4)**: Business Unit Profitability & Mix (left) + Regional Budget Attainment (center) + Departmental OpEx Discipline vs. Budget (right).
- **Advantages**:
  - Directly answers *"Why did performance move?"* by placing Business Unit, Regional, and Departmental drivers side-by-side in equal visual weight.
  - Built-in Executive Takeaways card guides non-technical executives directly to verified insights (high storytelling value).
  - Vertical left filter rail comfortably accommodates 4–6 filters without crowding the top header.
- **Disadvantages / Trade-Offs**:
  - Less traditional P&L bridge focus (no Net Profit waterfall on page 1).
  - Asymmetric 2×2 KPI cluster is slightly slower to scan linearly than a single horizontal 5-card KPI strip.
  - Narrative callout box requires dynamic DAX text measures (or Smart Narrative) to stay accurate under arbitrary slicer combinations.
- **Best-Fit Use Case**: Interactive Executive Committee & BU Director review sessions focused on cross-filtering drivers across regions, BUs, and departments.

---

## 3. Consultant Recommendation

- **Recommended Direction**: **Alternative A ("Executive Boardroom")**—or a **Hybrid A+C** (keeping Alternative A's Left Navy Navigation Rail, 5-card KPI strip, Monthly Combo Trend, and Net Profit Waterfall Bridge, while adopting Alternative B's crisp tabular regional/P&L precision on the bottom row).
- **Why**: Alternative A gives FinSight a unified **multi-module enterprise navigation shell** for Phases 6–8, keeps Module 1 focused on C-suite narrative clarity while letting Module 2 own the full 18-account P&L Matrix, and translates cleanly into native Power BI Desktop visuals with zero clutter.

---

## 4. Approval Gate

Please review the verified visual mockups (screenshots attached in our review & interactive file [executive-dashboard-3-alternatives.html](./executive-dashboard-3-alternatives.html)) and confirm:
- **Which design alternative do you select** (`Alternative A`, `Alternative B`, `Alternative C`, or a specific hybrid)?
- Once approved, we will implement the selected Executive Dashboard directly inside **Microsoft Power BI Desktop**, verify every visual against the approved mockup, and capture real Power BI screenshots for `documentation/screenshots/` and `README.md`.
