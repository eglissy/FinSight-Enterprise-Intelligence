# Changelog — FinSight Enterprise Intelligence

All notable changes, milestones, documentation updates, and verified deliverables for **FinSight Enterprise Intelligence** are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) conventions.

---

## [1.0.0] - 2027-01-01 — Full Enterprise BI Portfolio Release (All 11 Phases Complete)

### Added (Phases 9–11 Finalization)
- **Phase 9 — Executive Reporting (`BQ-20`)**:
  - Published **Monthly Financial Performance Report — December 2025 & FY2025 Close** (`documentation/phase-9-executive-reporting/01-monthly-financial-report-dec-2025.md`) and **Quarterly Business Review — Q4 FY2025 & FY2026 Strategic Outlook** (`02-quarterly-business-review-q4-fy2025.md`), 100% reconciled to PostgreSQL `finsight_dw` (`Dec 2025 $25.68M Rev / $4.82M NP`, `Q4 $69.63M Rev / $12.18M NP`, `FY2025 $243.84M Rev / $39.49M NP`).
  - Expanded `documentation/business-insights.md` with `INS-05` (Pricing `2.0×` Volume Tornado Leverage) and `INS-06` (Q4 APAC `-5.3%` Watchlist).
- **Phase 10 — Master Quality Assurance (`QA-08` PASS)**:
  - Built and executed `scripts/run_master_qa_audit.py` verifying **`7 / 7` automated governance gates PASS** (PBIP `78/78` JSONs & `132` DAX measures, `5/5` real Power BI screenshots linked in `README.md`, `17/17` canonical docs with `0` placeholders, `10/10` synthetic disclosures, `$0.00` end-to-end reconciliation, `0` secret hits, `0` oversized/disallowed tracked files).
- **Phase 11 — Portfolio Preparation**:
  - Published `documentation/phase-11-portfolio-prep/01-portfolio-case-study.md` (Executive Case Study, CV bullets & LinkedIn post) and `02-interview-defense-guide.md` (10 deep technical & consulting interview Q&As grounded in FinSight).

### Fixed & Verified
- **Phase 8 (`QA-07`) Live Power BI Verification, Continuous Monthly Axis Polish & Screenshot Archival** (`2027-01-01`):
  - Verified Modules 4 (`Financial Forecasting`, Alt 4A) and 5 (`Strategic Scenarios`, Alt 5A) live in Power BI Desktop `2.161.851.0` (`$265.78M` FY26 Base Rev, `$47.24M` Net Profit, `2.53%` Holdout WAPE, `+$2.11M` Pricing Tornado #1, exact `$0.00` penny tie-out).
  - Upgraded `m4_09_forecast_line` to a continuous monthly `dim_date[month_start_date]` (`Scalar`) axis eliminating horizontal scrolling across all 60 months (`2022–2026`), and widened `m5_11_scenario_table` to `418px` so `NM %` fits cleanly.
  - Archived real Power BI screenshots (`04-financial-forecasting-powerbi.png`, `05-strategic-scenarios-powerbi.png`) and embedded all 5 live dashboard previews in `README.md`.

### Added
- **Phase 8 (Part 2): Live PostgreSQL `dw.fact_forecast` Verification & Native Power BI Implementation of Modules 4 (`4A`) & 5 (`5A`)** (`2027-01-01`):
  - Verified live PostgreSQL `dw.fact_forecast` load (`6,912` rows, `$0.00` tie-out: Base Rev `$265,783,073.50`, Base NP `$47,235,983.53`, Best NP `$57,535,214.79`, Worst NP `$35,441,471.52`) in `phase8_postgres_reconciliation.csv`.
  - Recorded approved design decisions **`ADR-018` (Module 4 Alternative 4A: Trajectory & Accuracy Command)** and **`ADR-019` (Module 5 Alternative 5A: Executive What-If Simulator)** in `documentation/design-system.md` and `documentation/technical-decisions.md`.
  - Authored `powerbi/tmdl/06_phase8_forecast_and_scenarios.tmdl` adding `fact_forecast`, 4 interactive What-If Parameter tables (`param_volume_growth`, `param_pricing_lever`, `param_cogs_inflation`, `param_opex_shift`), 3 analytical helper dims (`dim_backtest_models`, `dim_scenario_compare`, `dim_tornado_levers`), 5 active Star Schema relationships (`21` total), and 46 new DAX measures (`132` total).
  - Created `finsight_forecasting_bg.svg` & `finsight_scenarios_bg.svg` and rebuilt `powerbi/FinSight_Enterprise_Intelligence.pbip` with `6` pages & `64` native visuals (`validate_pbip_integrity.py` `PASS`: `78/78` JSONs, `25/25` TMDLs, `0` errors).
- **Phase 8 (Part 1): Python ETS Forecasting Engine, Holdout Backtesting, SQL `dw.fact_forecast` Loader & Modules 4–5 Design Review** (`2027-01-01`):
  - Built deterministic forecasting & backtesting engine (`scripts/run_phase8_forecasting.py`, `seed=42`) evaluating `Seasonal Naive (Drift)`, `Holt-Winters Multiplicative ETS`, and `Damped-Trend ETS` on a strict unseen `FY2025` holdout split (`Champion Blended ETS` won with `2.53%` Rev WAPE vs `2.76%` benchmark, `1.59%` OpEx WAPE, `6.81%` Net Profit WAPE, `-1.68%` conservative bias).
  - Generated `6,912` penny-reconciled rows (`$0.00` diff) in `data/02_staging/fact_forecast_clean.csv` + `data/samples/fact_forecast_sample.csv` covering FY2025 holdout predictions and FY2026 **Worst (`$35.44M` NP)**, **Base (`$47.24M` NP)**, and **Best (`$57.54M` NP)** scenarios plus `80%` prediction intervals and `BQ-19` Tornado sensitivities (`+1%` Pricing `+$2.11M` = `2.0×` Volume, `3.8×` OpEx).
  - Created PostgreSQL loader (`sql/07_load_fact_forecast.sql`, `sql/07b_promote_forecast.sql`, `scripts/load_phase8_forecast_postgres.ps1`) with 2 analytical mart views and 4-gate `$0.00` SQL verification.
  - Published complete `documentation/forecasting-methodology.md` (with explicit 48-month limitations) and browser-verified 3-option design review (`01-phase8-design-review.md`, `phase8-design-alternatives.html`, `6/6` tabs PASS).

### Fixed & Verified
- **Phase 7 (`QA-06B`) Live Power BI Desktop Verification, PostgreSQL M Fix & Screenshot Archival** (`2027-01-01`):
  - Replaced unsupported `stackedColumnChart` with native PBIR `hundredPercentStackedColumnChart` on Module 2 (`Financial Performance`) and added executive `sortDefinition` across Modules 1–3 visuals (`770a9e4`).
  - Added `[CreateNavigationProperties=false]` to all 12 PostgreSQL Power Query M partitions (`9e94707`), permanently eliminating the PostgreSQL FK cyclic metadata error on `dim_customer` and preserving local `.pbi/` cache across rebuilds.
  - Verified all 3 dashboards live inside Power BI Desktop `2.161.851.0` (`$0.00` variance, zero visual defects), archived spotless real screenshots (`01-executive-dashboard-powerbi.png`, `02-financial-performance-powerbi.png`, `03-customer-product-powerbi.png`), and embedded all 3 previews in `README.md`.

### Added
- **Phase 7 (Part 2): Native Power BI Implementation of Module 2 (`2A`) & Module 3 (`3A`) + Validated Business Insights** (`2027-01-01`):
  - Recorded approved design decisions **`ADR-016` (Module 2 Alternative 2A: Institutional P&L Command)** and **`ADR-017` (Module 3 Alternative 3A: Commercial & Margin Diagnostics)** in `documentation/design-system.md` and `documentation/technical-decisions.md`.
  - Authored `powerbi/tmdl/05_phase7_financial_commercial_measures.tmdl` adding **19 new Phase 7 DAX measures** (`COGS % of Revenue`, `PnL Line % of Revenue`, `PnL Line Var % Label`, `Pre-Jul2024 Gross Margin %`, `Post-Jul2024 Gross Margin %`, `Supplier Shock GM Delta (bps)`, `Supplier Shock Max (bps)`, `Customer Segment Share %`, and dynamic Module 2/3 subtitles & KPI sublabels — bringing total semantic model library to **`86` explicit DAX measures**).
  - Created matching `1280 × 720` unified `ADR-015` SVG backgrounds (`finsight_financial_perf_bg.svg`, `finsight_customer_product_bg.svg`) and upgraded `scripts/build_powerbi_pbip.py` to generate **Page 2 (`Financial Performance`, 11 visuals)** and **Page 3 (`Customer & Product`, 13 visuals)** inside `powerbi/FinSight_Enterprise_Intelligence.pbip` (now `4` pages, `41` native visuals total).
  - Created `scripts/validate_pbip_integrity.py` and verified `PASS` across `53/53` JSONs, `17/17` TMDLs, `86` DAX measures, `52` bound visual measures, and `0` schema/ASCII/indentation errors.
  - Published 4 auditable, reconciled business insights (`INS-01`–`INS-04`) in `documentation/business-insights.md` and updated `documentation/dax-documentation.md`.
- **Phase 7 (Part 1): Modules 2 & 3 — Three Visual Design Alternatives & Browser Verification** (`2027-01-01`):
  - Extracted reconciled FY2025 & 4-year metrics from validated staging data (`$66.11M` OpEx `-0.7%` Fav across 5/6 departments, `-70 bps` operating leverage since FY2022, `2,355` active customers, `16.8%` Top-10 share, `SUP-001/SUP-004` `-697 bps` post-Jul 2024 COGS shock, France `10.5%` & UK `9.3%` discounting leakage).
  - Authored formal Design Review Gate specification (`documentation/phase-7-financial-commercial/01-phase7-design-review.md` & `README.md`) presenting **3 distinct visual design alternatives** (with pros/cons & best-fit use cases) for **Module 2 (`2A`, `2B`, `2C`)** and **Module 3 (`3A`, `3B`, `3C`)**, all inheriting `ADR-015`'s unified `188px` Left Navy Rail.
  - Built browser-verified `1280 × 720` interactive HTML wireframes (`documentation/phase-7-financial-commercial/phase7-design-alternatives.html`) and resolved SVG label spacing and border alignment during browser visual QA (`0` console errors; zero overflow).

### Fixed & Verified
- **Phase 5 (`QA-05`) & Phase 6 (`QA-06`) Live Power BI Verification & Visual Polish** (`2027-01-01`):
  - Verified live three-way reconciliation (`PostgreSQL = Excel = Power BI`) inside Power BI Desktop `2.161.851.0` (`$847,945,543.61` Total Revenue, `$409.06M` Gross Profit / `48.2%`, `$232.90M` OpEx, `$176.16M` EBIT, `$133.77M` Net Profit / `15.8%`).
  - Applied 6 post-implementation design refinements comparing live Power BI output against approved Alternative A: bound `Net Profit Margin %` to combo chart `Y2` secondary axis, fixed Waterfall `$M` display units & data labels, increased top slicer & subtitle heights to eliminate clipping/scrollbars, hid redundant axis titles, enabled BU bar data labels, and added clean executive column aliases in Regional Table.
  - Archived real Power BI Desktop screenshot (`documentation/screenshots/01-executive-dashboard-powerbi.png`) and embedded preview in `README.md`.

### Added
- **Phase 6 (Part 3): Native PBIR Executive Dashboard (Alternative A) & QA Page Generated in `.pbip`** (`2027-01-01`):
  - Fixed root `.pbip` `$schema` (`pbipProperties/1.0.0/schema.json`) and bundled genuine Microsoft `CY24SU10.json` BaseTheme into `StaticResources/SharedResources/BaseThemes/`.
  - Upgraded `scripts/build_powerbi_pbip.py` to programmatically generate the full native Power BI Project (`powerbi/FinSight_Enterprise_Intelligence.pbip`) with 14 TMDL tables, 16 active `1:*` Star Schema relationships, 67 DAX measures, 13 native PBIR visuals on **Page 1 (`Executive Overview` — Approved Alternative A)**, and 4 visuals on **Page 2 (`QA Reconciliation`)**.
  - Validated all 27 JSON files, 17 TMDL files, 67 measures, 16 relationships, and 17 `visual.json` containers (`0` syntax or indentation defects).
- **Phase 6 (Part 2): Executive Dashboard (Alternative A) Power BI Build Pack** (`2027-01-01`):
  - Recorded approved Executive Dashboard design (**Alternative A: Executive Boardroom**, `ADR-015`) in `documentation/design-system.md` and `documentation/technical-decisions.md`.
  - Created `powerbi/tmdl/04_phase6_executive_dashboard_extras.tmdl` (`dim_waterfall_bridge` + 8 Executive UX & Net Profit Waterfall Bridge DAX measures reconciled to `$0.00`).
  - Created 1280×720 SVG canvas background (`powerbi/assets/finsight_exec_boardroom_bg.svg`) and pixel-accurate Power BI Desktop build & verification guide (`documentation/phase-6-executive-dashboard/02-powerbi-build-and-verification-guide.md`).
- **Phase 6 (Part 1): Executive Dashboard — Three Visual Design Alternatives & Browser Verification** (`2027-01-01`):
  - Fixed TMDL comment syntax and generated unified pure-ASCII `powerbi/tmdl/FinSight_ALL_IN_ONE.tmdl` (verified applied cleanly inside Power BI Desktop `2.161.851.0`: `13` tables, `16` relationships, `59` DAX measures).
  - Authored formal 3-option design review specification (`documentation/phase-6-executive-dashboard/01-executive-dashboard-design-review.md`) detailing audience, purpose, verified FY2025 KPIs, and pros/cons for **Alternative A (Executive Boardroom)**, **Alternative B (Bloomberg CFO Cockpit)**, and **Alternative C (Strategic Driver Focus)**.
  - Built 1280×720 interactive HTML design mockups (`documentation/phase-6-executive-dashboard/executive-dashboard-3-alternatives.html`) backed by reconciled FY2025 NEXORA figures (`$243.84M` Revenue, `$39.49M` Net Profit) and verified all 3 layouts in browser (fixed Alternative A chart label halo for crisp legibility).
- **Phase 5 (Part 1): Power BI Theme, TMDL Star Schema & 59-Measure DAX Library** (`2027-01-01`):
  - Verified local Microsoft Power BI Desktop `2.161.851.0` installation.
  - Created production Power BI JSON Theme (`powerbi/theme/finsight-theme.json`) implementing FinSight Design System tokens (`#14243A`, `#203954`, `#14B8A6`, `#16A34A`, `#DC5656`, `#F4F6F8`, `#FFFFFF`, `Segoe UI`).
  - Authored 3 validated TMDL scripts (`powerbi/tmdl/01_load_star_schema_tables.tmdl`, `02_star_schema_relationships.tmdl`, `03_finsight_dax_measures.tmdl`) defining 12 PostgreSQL M-partitioned tables, 16 active `1:*` single-direction Star Schema relationships (zero snowflake ambiguity), and 59 explicit DAX measures across 5 Display Folders, plus human-readable `powerbi/dax/finsight_measures.dax`.
  - Built and passed `scripts/validate_phase5_artifacts.py` (`4 / 4` static QA gates PASS) and authored `documentation/dax-documentation.md` & `documentation/phase-5-powerbi-modeling/README.md` (awaiting live Power BI Desktop refresh & 3-way reconciliation).
- **Phase 4: PostgreSQL Star Schema Data Warehouse & Analytical Marts Complete** (`2027-01-01`):
  - Authored 6 modular PostgreSQL scripts (`sql/01_create_schemas.sql` through `sql/06_reconciliation_checks.sql`) plus secure automated PowerShell loader (`scripts/load_and_validate_postgres.ps1`).
  - Built and populated `finsight_dw` on PostgreSQL `19.0` with `staging`, `dw` (9 Conformed Dimensions, `dw.fact_sales` `149,880` rows, `dw.fact_expenses` `4,600` rows, `dw.fact_budget` `6,912` rows, Phase 8 `dw.fact_forecast` shell, strict PK/FK/CHECK constraints, 16 B-tree indexes), and `mart` (6 analytical CTE/Window-Function SQL views).
  - Verified `8 / 8` SQL reconciliation gates (`PASS`, `$0.00` variance) proving zero join fan-out across a 7-way Star Schema join and exact penny tie-out to Phase 3 audited Excel control totals (`$847,945,543.61` Net Revenue, `$438,886,914.07` COGS, `$275,292,551.76` Expenses, `$133,766,077.78` Net Profit, `$1,552,846,288.99` Budget).
  - Finalized physical `documentation/data-dictionary.md` and `documentation/sql-documentation.md`.
- **Phase 3: Six-Dimension Data Quality Audit, Cleaning Pipeline & Excel Reconciliation Complete** (`2027-01-01`):
  - Built independent 6-dimension raw profiler (`scripts/audit_raw_data_quality.py`), reproducible cleaning & quarantine ETL (`scripts/clean_and_stage_data.py`), and post-cleaning QA + Excel builder (`scripts/validate_phase3_cleaning.py`).
  - Proved `12 / 12` immutable `data/01_raw/` SHA-256 matches, `0` remaining defects across all 12 cleaned staging tables (`149,880` clean sales, `4,600` clean expenses, `6,912` clean budgets), `$0.00` unexplained raw-to-staging variance, and `100.00%` Recall & Precision (`1,177 / 1,177` matched against ground truth).
  - Generated institutional FinSight-styled Excel reconciliation workbook (`excel/FinSight_Phase3_Control_Total_Reconciliation.xlsx`) with live formulas and cleaned FY2022–FY2025 P&L control totals (`$847.95M` Revenue, `48.24%` GM, `15.78%` Net Margin).
  - Published full audit report in `documentation/data-quality-report.md` and `documentation/phase-3-data-cleaning/README.md`.
- **Phase 2: Deterministic Raw Data Generation, Benchmark Registry & Baseline Validation** (`2027-01-01`):
  - Documented verifiable public FY2024 filings and publication dates (Schneider Electric 2024 URD, Rockwell Automation FY2024 Form 10-K, Honeywell 2024 Form 10-K) and explicit 48-month forecasting limitations in `documentation/phase-2-data-research/03-benchmark-sources-and-methodology.md` and `02-final-data-design-specification.md`.
  - Built deterministic generator (`scripts/generate_nexora_erp_data.py`, `scripts/generator_config.json`, `seed=42`) producing immutable raw datasets (`150,220` raw sales rows, `4,620` raw expense rows, `6,912` raw budget rows, 9 dimensions), 50-row GitHub preview samples (`data/samples/`), and a separate 1,177-row Anomaly Ground-Truth Log (`data/00_ground_truth/anomaly_ground_truth_log.csv`, strictly `<1.0%` on every fact table).
  - Built and passed 6-gate validation suite (`scripts/validate_phase2_generation.py`) confirming `$0.00` row-math error, exact FK integrity vs. ground truth, calibrated financial corridor (`48.24%` GM, `20.74%` EBIT, `5.61%` R&D, `15.71%` Net Margin), and `13 / 13` identical dual-run SHA-256 checksums (`04-data-quality-baseline-report.md`).
  - Updated `documentation/design-system.md` and `.agents/rules/dashboard-design.md` with `Aptos` font support and mandatory 3-option design review + post-build design comparison for every major dashboard.
- **Phase 2: Data Research Complete** (`2027-01-01`):
  - Evaluated and scored 5 public commercial/BI datasets (`SQLBI Contoso Data Generator`, `AdventureWorksDW`, `DataCo Smart Supply Chain`, `Olist Brazilian E-Commerce`, `Global Superstore`) in `documentation/phase-2-data-research/01-public-dataset-evaluation.md`.
  - Grounded NEXORA GLOBAL's financial calibration corridor in publicly reported industrial-technology financial ratios (Schneider Electric, Rockwell Automation, Honeywell).
  - Authored `documentation/phase-2-data-research/02-final-data-design-specification.md` specifying ~150,000 sales line items, monthly `fact_expenses`, monthly `fact_budget`, 8 conformed dimensions, seasonality profile, supplier COGS inflation & customer concentration signals, and controlled Phase 3 raw data anomalies (`RANDOM_SEED = 42`).
  - Verified local environment readiness (`Python 3.14.4` available; PostgreSQL `psql` flagged as Phase 4 prerequisite) and configured GitHub remote `origin`.
- **Automated GitHub & Documentation Governance** (`2027-01-01`):
  - Codified permanent GitHub Repository Manager and Documentation Manager rules in `GEMINI.md` and `.agents/rules/documentation.md`.
  - Added root `README.md`, root `CHANGELOG.md`, and security-focused `.gitignore`.
  - Initialized complete 16-document living documentation suite under `documentation/` (`project-overview.md`, `business-requirements.md`, `project-scope.md`, `architecture.md`, `data-dictionary.md`, `data-quality-report.md`, `kpi-definitions.md`, `financial-methodology.md`, `sql-documentation.md`, `dax-documentation.md`, `forecasting-methodology.md`, `business-insights.md`, `technical-decisions.md`, `testing-and-validation.md`, `project-progress.md`, `changelog.md`).
  - Initialized local Git repository (`main` branch) for automated milestone version control.
- **Phase 1: Business Discovery Complete** (`2027-01-01`):
  - Created full 10-document Phase 1 discovery suite under `documentation/phase-1-business-discovery/` (`FS-P1-01` through `FS-P1-10` plus index `README.md`).
  - Defined fictional multinational enterprise scenario **NEXORA GLOBAL** (3 Business Units, 6 Departments, 8 Countries across 3 Regions).
  - Specified 20 concrete business questions (`BQ-01`–`BQ-20`), 6 stakeholder groups, and **41 standardized KPIs** (`KPI-01`–`KPI-41`) across all 6 FinSight modules.
  - Authored Initial Data Strategy (research-first public evaluation + hybrid/synthetic labeling controls) and Conceptual Multi-Fact Star Schema ERD & Enterprise Bus Matrix.
  - Created 16-week, 11-phase Project Roadmap, tailored Learning Roadmap, and Risk & Assumptions Register with 5 Phase-1 approval decisions.
- **Phase 0: Antigravity Workspace Optimization & Design System** (`2027-01-01`):
  - Created root `GEMINI.md` project constitution with Senior BI Consultant standards, bilingual coaching policy, data integrity principles, and 6-stage lifecycle (`PLAN → REVIEW → APPROVE → IMPLEMENT → VALIDATE → DOCUMENT`).
  - Created 5 specialized agent rules under `.agents/rules/` (`bi-analysis.md`, `financial-analysis.md`, `data-quality.md`, `dashboard-design.md`, `documentation.md`).
  - Created 6 reusable agent skills under `.agents/skills/` (`power-bi-dashboard-design`, `financial-kpi-analysis`, `sql-analytics`, `data-quality-audit`, `executive-report-writing`, `business-insight-generation`).
  - Created enterprise design system in `documentation/design-system.md` with refined WCAG AA contrast tokens, typography, 12-column Power BI grid, financial number formatting, polarity rules, and starter Power BI JSON theme reference.
