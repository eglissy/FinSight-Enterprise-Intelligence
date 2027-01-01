# Benchmark Sources, Assumptions & Generator Methodology — Phase 2

**Document ID**: `FS-P2-03`  
**Status**: Approved Pre-Generation Methodology (`RANDOM_SEED = 42`)  
**Data Classification**: **Simulated / Synthetic Portfolio Data (Benchmark-Calibrated)**

> **Mandatory Benchmark Transparency Disclosure**: The publicly filed financial metrics below are used **solely to calibrate realistic economic ratios and structural assumptions** for the fictional multinational company **NEXORA GLOBAL**. No generated transaction, customer, supplier, expense, or budget record represents actual corporate data from Schneider Electric, Rockwell Automation, Honeywell, or any real organization.

---

## 1. Verified Public Industry Benchmark Registry

| Company | Official Source Document | Fiscal Period Covered | Publication / Filing Date | Verified Public Financial Figures | Reference Source |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Schneider Electric SE** | Full Year 2024 Results & **2024 Universal Registration Document (URD)** | FY2024 (ended Dec 31, 2024) | Results: **Feb 20, 2025**<br>2024 URD: **Mar 26, 2025** | Revenue: `€38,153M` (`+6.3%` reported / `+8.4%` organic)<br>Gross Margin: **`42.6%`** (`+80 bps` organic)<br>Adjusted EBITA: `€7,083M` (**`18.6%`** margin)<br>R&D Investment: **`5.9%` of sales**<br>Net Income (Group Share): `€4,269M` (**`11.2%`** margin) | Schneider Electric Investor Relations (`se.com`) / 2024 URD |
| **Rockwell Automation, Inc.** | **FY2024 Form 10-K** (SEC Annual Report) | FY2024 (ended Sep 30, 2024) | Filed with SEC: **Nov 12, 2024** | Revenue: `$8,264.0M`<br>Gross Profit: `$3,851.0M` (**`46.6%`** Gross Margin)<br>GAAP Operating Income: `$1,192.0M` (**`14.4%`** margin)<br>Total Segment Operating Margin (Non-GAAP): **`19.3%`** (*Software & Control* `24.2%`, *Intelligent Devices* `18.4%`, *Lifecycle Services* `16.1%`)<br>R&D Expense (10-K note; GAAP-classified inside Cost of Sales): `$477.3M` (**`5.8%`** of sales) | SEC Form 10-K / Rockwell Automation IR (`rockwellautomation.com`) |
| **Honeywell International Inc.** | **2024 Form 10-K** (SEC Annual Report) | FY2024 (ended Dec 31, 2024) | Filed with SEC: **Feb 2025** *(Q4/FY24 earnings release Feb 6, 2025)* | Net Sales: `$38,498M` (`+5%` YoY)<br>Cost of Products & Services Sold: `$21,184M` → Gross Profit `$17,314M` (**`45.0%`** Gross Margin)<br>Operating Income: `$7,441M` (**`19.3%`** Operating Margin)<br>Company-funded R&D: `$1,536M` (**`4.0%`** of sales; total incl. customer-sponsored `$2,641M` = `6.9%`)<br>SG&A: `$5,466M` (**`14.2%`** of sales) | SEC Form 10-K (`sec.gov`) / Honeywell IR (`honeywell.com`) |

---

## 2. Benchmark-to-NEXORA Assumption Mapping

Every synthetic financial assumption in `scripts/generator_config.json` maps directly to the verified benchmark corridor above:

| Financial Dimension | Verified Peer Corridor | NEXORA GLOBAL Calibration Target | Modeling Rationale |
| :--- | :---: | :---: | :--- |
| **Consolidated Gross Margin %** | `42.6%` – `46.6%` | **`45.0%` – `47.5%`** | Blended across 3 distinct Business Units: Industrial Hardware (~`35–37%` GM), Aftermarket Parts & Services (~`45–47%` GM), and Enterprise Software & Cloud (~`73–75%` GM). |
| **Operating Margin (EBIT %)** | `14.4%` – `19.3%` | **`16.5%` – `19.5%`** | Reflects healthy B2B industrial-tech profitability with operating leverage as higher-margin Software grows share from FY2022 to FY2025. |
| **R&D Intensity (% of Revenue)** | `4.0%` – `5.9%` *(5.8%–5.9% at Rockwell & Schneider)* | **`5.5%` – `5.9%`** | Anchored in dedicated `R&D` department lines inside `fact_expenses` (Management P&L places R&D cleanly under Operating Expenses rather than buried inside COGS). |
| **Total Operating Expenses (% of Revenue)** | `~21%` – `29%` | **`27.0%` – `28.5%`** | Allocated across 6 departments: Sales & Commercial (~`9.3%`), R&D (~`5.7%`), Operations & Supply Chain (~`4.4%`), Marketing (~`3.5%`), Finance & Legal (~`2.3%`), HR & G&A (~`2.5%`). |
| **Management Net Profit Margin %** | `~11.2%` – `13.5%` | **`12.5%` – `14.8%`** | Modeled cleanly as `EBIT - Net Interest (~0.9% of Rev) - Corporate Tax (~21% effective rate on positive EBT)` so full Management P&L reconciles to bottom-line Net Profit. |
| **Organic Annual Revenue Growth** | `+5.0%` – `+8.4%` *(with cyclic variation)* | **`+7%` – `+11%` annually** | Differentiated by BU (Software `+16–19%`, Services `+7–9%`, Hardware `+4–6%`) and by region (North America & Germany outperforming; France/UK experiencing FY2024–2025 pricing pressure). |

---

## 3. Deterministic Generator Methodology (`seed=42`)

The generator script (`scripts/generate_nexora_erp_data.py`) reads all parameters from `scripts/generator_config.json` and uses **strictly seeded pseudo-random generators** (`numpy.random.default_rng(42)` and `random.Random(42)`):

1. **Zero Non-Determinism**: No `datetime.now()` timestamps, unordered `set` iterations, or unseeded randomness affect generated rows. Re-running the generator produces **byte-for-byte identical CSV files** (verified via SHA-256 checksum comparison in `scripts/validate_phase2_generation.py`).
2. **Non-Simplistic Statistical Distributions**:
   - **Customer Concentration (Pareto / Power-Law)**: Customer order weights follow a Pareto-calibrated lognormal distribution across segments (`Enterprise`, `Mid-Market`, `SMB / Distributor`) so the **Top 10 accounts drive ~18%–23% of revenue** and the **Top 20% of customers drive ~68%–75% of revenue**.
   - **Realistic Order Timing**: Monthly volumes follow an explicit **12-month enterprise seasonality curve** (Q1 dip `0.84–0.86`, mid-year `1.06`, Q4 CapEx flush `1.30` in December) combined with **business-day weighting** (~94% of B2B orders placed Mon–Fri, ~6% weekend EDI/portal orders) and subtle AR(1)-style monthly demand variation.
   - **Realistic Pricing, Discounting & Quantity**: Segment-specific order quantities (Enterprise orders larger unit quantities and higher-value SKUs; SMB orders smaller batches), segment-specific discount distributions (elevated discounting in France/UK during FY2024–2025), and exact two-decimal monetary rounding (`gross_sales = round(qty * unit_price, 2)`, `discount_amount = round(gross_sales * discount_rate, 2)`, `net_revenue = gross_sales - discount_amount`, `cogs_amount = round(qty * unit_cost, 2)`).
   - **Embedded Business Shock (Supplier COGS Inflation)**: Two primary hardware suppliers (`SUP-001`, `SUP-004`) experience a **+9% to +12% unit cost inflation wave starting July 2024**, visibly compressing margins on dependent Hardware SKUs for Module 3 & Module 5 analysis.
   - **Independent Annual Budgets**: Each fiscal year's `fact_budget_raw.csv` is generated *prospectively* from prior-year baseline × executive growth targets + planned seasonal phasing + modest cost efficiency assumptions (with FY2022 derived from a pre-FY2022 baseline)—producing authentic mixtures of favorable and unfavorable variances rather than artificially copying actuals.
3. **Immutable Raw Layer & Ground-Truth Anomaly Log**:
   - Clean mathematical baseline tables are generated first in memory; controlled anomalies (<1% of records) are then injected **strictly into the exported `data/01_raw/` CSVs**, while every single injected defect is logged verbatim into `data/00_ground_truth/anomaly_ground_truth_log.csv` with `anomaly_id`, `table_name`, `anomaly_category`, `record_identifier`, `column_name`, `original_value`, `injected_value`, and `reason_for_injection`.
   - `data/01_raw/` is treated as **strictly immutable**. Cleaning and transformation happen exclusively in **Phase 3** (`data/02_staging/`), allowing direct before/after comparison and 100% audit verification against the ground-truth log.
