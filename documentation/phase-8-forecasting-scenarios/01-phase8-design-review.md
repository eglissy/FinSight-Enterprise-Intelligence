# Phase 8: Financial Forecasting & Strategic Scenarios — Three Visual Design Alternatives Review

**Document ID**: `FS-P8-04`  
**Status**: Design Review Gate — Awaiting Project Owner Selection Before Power BI Implementation  
**Interactive Visual Mockup**: [phase8-design-alternatives.html](./phase8-design-alternatives.html) *(Design Wireframe Only — Final Deliverable Built in Microsoft Power BI)*  
**Design System Reference**: [documentation/design-system.md](../design-system.md) · [documentation/forecasting-methodology.md](../forecasting-methodology.md)  
**Inherited Suite Architecture**: `ADR-015` — Unified `188px` Left Primary Navy (`#14243A`) Navigation Rail with `#14B8A6` Teal active indicator across all `1280 × 720` report pages.

> **Data & Deliverable Disclosure**: Every number in this specification and its HTML mockups is computed directly by `scripts/run_phase8_forecasting.py` (`seed=42`) from reconciled NEXORA GLOBAL simulated portfolio data (`$0.00` penny variance). HTML mockups are **design wireframes only**—approved layouts will be implemented as native Power BI PBIR pages inside `powerbi/FinSight_Enterprise_Intelligence.pbip`.

---

## PART A — Module 4: Financial Forecasting (`BQ-14`, `BQ-15`, `BQ-16`)

### 1. Dashboard Foundations

- **Target Audience**: CFO, FP&A Lead, Treasury & Supply Chain Planning Directors.
- **Business Purpose**: Present NEXORA GLOBAL's **12-month forward FY2026 Revenue & OpEx trajectory with 80% confidence bounds** (`BQ-14`), quantify **monthly seasonal peaks and troughs** (`BQ-15`), and earn executive trust through **honest out-of-sample FY2025 holdout accuracy metrics** (`WAPE`, `MAPE`, `Bias %` vs. Seasonal Naive benchmark, `BQ-16`).

### Verified Baseline Metrics (Module 4)
- **FY2026 Base Forecast Revenue**: **`$265.78M`** (`+9.0%` YoY vs. FY2025 `$243.84M`, 80% band `$257.6M – $274.0M`)
- **FY2026 Base Forecast OpEx**: **`$71.05M`** (`26.7%` of Rev, `-38 bps` operating leverage vs. FY2025 `27.1%`)
- **FY2026 Base Forecast Net Profit**: **`$47.24M`** (`17.8%` Net Margin, `+19.6%` YoY)
- **FY2025 Unseen Holdout Accuracy (Champion ETS)**: Revenue WAPE **`2.53%`** (vs. `2.76%` Seasonal Naive), OpEx WAPE **`1.59%`**, Net Profit WAPE **`6.81%`**, Bias **`-1.68%`** *(conservative)*
- **Peak vs. Trough Seasonality**: December **`1.313×`** (`+31.3%`) vs. January **`0.841×`** (`-15.9%`)

### Three Visual Design Alternatives — Module 4

#### Alternative 4A — "Trajectory & Accuracy Command" *(Recommended — Hero Forecast Fan + Split Seasonality & Backtest)*
- **Layout**: Left Navy Rail (`Financial Forecasting` active) + 4 Forecast KPI cards (`FY26 Base Rev $265.8M`, `FY26 Base OpEx $71.1M`, `FY26 Base Net Profit $47.2M`, `Holdout Rev WAPE 2.53%`) → **Middle Full-Width Hero Chart**: Continuous **FY2022–FY2025 Actuals + FY2026 Base Forecast with 80% Confidence Band** (`BQ-14`) → **Bottom 50/50 Split**: Left **Monthly Seasonal Profile (`Jan–Dec` Revenue vs. OpEx Index, `BQ-15`)** + Right **FY2025 Holdout Backtest Actual vs. Forecast Table & Model Comparison (`BQ-16`)**.
- **Advantages**: Immediately gives the CFO the 5-year historical-to-forecast visual arc with clear visual separation (solid Navy Actuals vs. dashed Teal Forecast + shaded 80% band), while anchoring statistical credibility right below via Seasonality & Holdout Accuracy. Translates cleanly into native Power BI `lineChart` + `clusteredColumnChart` + `tableEx`.
- **Disadvantages**: Revenue & OpEx trajectories share space (OpEx forecast appears in KPIs/bottom seasonality rather than a second full-width line chart).
- **Best-Fit Use Case**: Executive Budget Planning & FP&A Quarterly Forecast Reviews.

#### Alternative 4B — "Dual-Stream Forecast & Backtest Studio" *(Top: Rev Forecast | Mid: OpEx Forecast | Right: Model Scorecard)*
- **Layout**: Left Navy Rail + 5 compact KPIs → **Left 65% Stacked Trajectories** (Revenue Actual + FY26 Forecast top; OpEx Actual + FY26 Forecast bottom) + **Right 35% Statistical Trust Rail** (Model Benchmark Scorecard: Seasonal Naive vs. HW vs. Damped vs. Champion + Seasonal Peak/Trough Summary).
- **Advantages**: Shows both Revenue AND OpEx multi-year curves in equal visual prominence (`BQ-14`).
- **Disadvantages**: Splitting vertically halves each line chart's height (`~235px`), compressing confidence band visibility and leaving less room for monthly holdout error detail.
- **Best-Fit Use Case**: FP&A & Treasury teams monitoring monthly cash-in (Revenue) vs. cash-out (OpEx) side-by-side.

#### Alternative 4C — "Backtest-First Governance Cockpit" *(Equal 2×2 Analytical Grid)*
- **Layout**: Left Navy Rail + 4 KPIs → **2×2 Grid**: Top-Left **FY2026 Monthly Revenue Forecast (Base + Lower/Upper Bounds)**; Top-Right **FY2025 Unseen Holdout: Actual vs. Predicted Monthly Overlay**; Bottom-Left **Monthly Seasonal Indices (`0.84× – 1.31×`)**; Bottom-Right **Model Accuracy & Bias Scorecard Table**.
- **Advantages**: Maximum analytical auditability for technical data-science reviewers and BI hiring managers scrutinizing holdout rigor.
- **Disadvantages**: Separates FY2025 Actuals from FY2026 Forecast into two different panels instead of one continuous multi-year trajectory.
- **Best-Fit Use Case**: Model Governance Sign-Off & Data Science Portfolio Reviews.

---

## PART B — Module 5: Strategic Scenario Analysis (`BQ-17`, `BQ-18`, `BQ-19`)

### 1. Dashboard Foundations

- **Target Audience**: Executive Committee, CEO, CFO, and Corporate Strategy Lead.
- **Business Purpose**: Compare pre-calibrated **FY2026 Best, Base, and Worst Case P&L outcomes** (`BQ-17`), enable live **What-If stress-testing** across 4 interactive executive levers (`Volume Growth %`, `Pricing %`, `COGS Inflation %`, `OpEx Optimization %`, `BQ-18`), and rank which `1%` lever delivers the highest bottom-line impact (`BQ-19` Tornado Sensitivity).

### Verified Baseline Metrics (Module 5)
- **FY2026 Strategic Range**: Net Profit **`$35.44M` (Worst, `14.3%`)** ↔ **`$47.24M` (Base, `17.8%`)** ↔ **`$57.54M` (Best, `20.5%`)** — a **`$22.10M` (`624 bps`)** strategic profit swing!
- **Top `1%` Lever Ranking (Tornado, `20.76%` Tax Rate)**: `#1` Pricing `+$2.11M` → `#2` COGS `+$1.06M` → `#3` Volume `+$1.05M` → `#4` OpEx `+$0.56M`.

### Three Visual Design Alternatives — Module 5

#### Alternative 5A — "Executive What-If Simulator" *(Recommended — Left Interactive Levers + Right Scenario Comparison & Tornado)*
- **Layout**: Left Navy Rail (`Strategic Scenarios` active) + 4 Dynamic Simulated KPIs (`Simulated Revenue`, `Simulated Gross Margin`, `Simulated EBIT`, `Simulated Net Profit vs. Base`) → **Left 30% Interactive What-If Control Panel** (4 native Power BI `GENERATESERIES` sliders: `Volume Growth %`, `Pricing %`, `COGS Inflation %`, `OpEx Optimization %`) + **Right 70% Two-Band Outputs**: Top **Best / Base / Worst + Custom Simulated Clustered Bar (`BQ-17`)**; Bottom **50/50 Split**: **Strategic Scenario P&L Table (`Worst / Base / Best / Simulated`)** + **`+1%` Lever Tornado Sensitivity Bar (`BQ-19`, Pricing `+$2.11M` #1)**.
- **Advantages**: Unmistakably separates *Inputs* (Left What-If sliders) from *Outputs* (Right charts & P&L table), letting executives drag a `+5%` COGS shock slider and immediately test how much Pricing (`+2.5%`) or OpEx cut is needed to defend `17.8%` Net Margin (`BQ-18`). 100% native Power BI!
- **Disadvantages**: Fixed left slider column leaves ~70% horizontal width for output tables (requires clean `$M` compact formatting).
- **Best-Fit Use Case**: Live Boardroom Strategy Workshops & CFO Stress-Testing Sessions.

#### Alternative 5B — "Top Control Ribbon + Full-Width Scenario Matrix"
- **Layout**: Left Navy Rail → **Horizontal 4-Slider What-If Ribbon** across top → 4 KPIs → **Middle 50/50**: Best/Base/Worst Comparison Chart + Tornado Sensitivity Bar → **Bottom Full-Width**: Full Scenario P&L Table (`FY25 Act` | `FY26 Worst` | `FY26 Base` | `FY26 Best` | `Custom What-If`).
- **Advantages**: Full canvas width for the 5-column Scenario P&L comparison table.
- **Disadvantages**: 4 horizontal slider controls + KPI cards consume ~210px of vertical height at the top, compressing the middle charts.
- **Best-Fit Use Case**: Presentation decks where comparing all 5 P&L columns horizontally is the priority.

#### Alternative 5C — "Stress-Test Bridge & Risk Corridor"
- **Layout**: Left Navy Rail + 4 KPIs → **Top-Left**: Interactive What-If Sliders (2×2 compact panel); **Top-Right**: **Base-to-Simulated Net Profit Variance Bridge** (showing exact `$M` impact of Pricing, Volume, COGS & OpEx sliders!); **Bottom-Left**: Best / Base / Worst Monthly Net Profit Trajectory (`Jan–Dec FY26`); **Bottom-Right**: `1%` Lever Sensitivity Ranking Table.
- **Advantages**: Visually explains *how each individual slider moved Net Profit* from Base `$47.24M` to Simulated via a Waterfall Bridge.
- **Disadvantages**: Omits the side-by-side full P&L table (`Revenue / GP / OpEx / EBIT / Net Profit`) across Best/Base/Worst in favor of monthly profit lines.
- **Best-Fit Use Case**: Deep financial modeling reviews isolating interactive lever attribution.

---

## Consultant Recommendation

- **Recommended Combination**: **Alternative `4A` ("Trajectory & Accuracy Command")** for Module 4 + **Alternative `5A` ("Executive What-If Simulator")** for Module 5.
- **Why**:
  1. `4A` tells the entire forecasting story in one glance: **5-year Actual-to-FY26 Forecast trajectory with 80% bounds** (hero) + **Seasonality (`1.313×` Dec peak)** + **Honest FY25 Holdout Backtest (`2.53%` WAPE beating Seasonal Naive)**.
  2. `5A` delivers an unforgettable live portfolio centerpiece: **4 interactive Power BI What-If sliders on the left** wired live via DAX to **Best/Base/Worst comparison**, **Scenario P&L Table**, and the **`+1%` Tornado Sensitivity ranking (`Pricing +$2.11M = 2× Volume`)** on the right!
