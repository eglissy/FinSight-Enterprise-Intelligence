# Testing & Validation Log — FinSight Enterprise Intelligence

**Status**: Active Living QA Log  
**Last Updated**: 2027-01-01  
**Governance Reference**: [GEMINI.md](../GEMINI.md) · [.agents/rules/data-quality.md](../.agents/rules/data-quality.md)

---

## 1. Verification Gates Across the Project Lifecycle

| Gate | Target Phase | Validation Scope | Pass Criteria | Current Status |
| :--- | :--- | :--- | :--- | :--- |
| `QA-00` | Phase 0 (Workspace Setup) | Rule files, skill frontmatter, file size budgets (<24 KB per rule), relative links, WCAG contrast token audit. | All 13 foundation files valid; zero broken links; compliant frontmatter. | **Passed (2027-01-01)** |
| `QA-01` | Phase 1 (Business Discovery) | Completeness of all 10 discovery deliverables, 41 KPI specifications, Mermaid syntax, zero `TBD`/`TODO` placeholders, synthetic data disclosure. | All 10 deliverables + index verified; zero fabricated financial results. | **Passed (2027-01-01)** |
| `QA-02` | Phase 0/1 (Git & Docs Automation) | Presence of all 16 canonical docs, root `README.md`, `CHANGELOG.md`, `.gitignore`, secret scan (zero tokens/credentials), clean Git commit. | All required files verified; zero secrets staged; clean local commit verified. | **Passed (2027-01-01)** |
| `QA-02B` | Phase 2 (Data Research) | Verification of 5 public dataset specs via live web search, public industrial-tech financial benchmarks, logical schema blueprint, zero placeholders, secret scan. | All Phase 2 deliverables verified; zero fabricated data; synthetic disclosure explicit. | **Passed (2027-01-01)** |
| `QA-02C` | Phase 2 (Generation & Baseline QA) | `scripts/validate_phase2_generation.py`: record counts, `<1%` anomaly rates, FK integrity vs. ground truth, `$0.00` row-math errors, benchmark corridor, and dual-run SHA-256 reproducibility. | `6 / 6` validation checks passed (`OVERALL_PASSED = True`); `13 / 13` identical SHA-256 hashes. | **Passed (2027-01-01)** |
| `QA-03` | Phase 3 (Data Quality) | Six-dimension Data Quality Audit + Raw-to-Staging row & monetary control-total tie-out + SHA-256 raw immutability + Ground-Truth Recall/Precision + Excel audit workbook. | Zero unresolved Blocker defects; `100%` reconciliation (`$0.00` diff); `100%` Recall/Precision. | **Passed (2027-01-01)** |
| `QA-04` | Phase 4 (PostgreSQL DW) | Live PostgreSQL 19.0 8-gate reconciliation (`sql/06_reconciliation_checks.sql`): PK/FK constraints, zero orphan keys, zero 7-way join fan-out, exact tie-out to Phase 3 Excel totals. | `8 / 8` gates `PASS`; `$0.00` variance across all facts & marts. | **Passed (2027-01-01)** |
| `QA-05` | Phase 5 (Power BI Model) | Three-way reconciliation: PostgreSQL vs. Excel vs. Power BI DAX measures across totals & slicers. | `0.00%` unexplained discrepancy (`$847,945,543.61` Rev, `$133.77M` Net Profit). | **Passed (2027-01-01)** |
| `QA-06` | Phase 6 (Executive Dashboard) | Design System compliance, 3-option Executive review sign-off (`ADR-015`), live Power BI Desktop verification, post-build visual comparison & 6 polish refinements applied. | Live Power BI layout & reconciled totals verified; screenshot archived. | **Passed (2027-01-01)** |
| `QA-06B` | Phase 7 (Financial & Commercial BI) | 3-option design review (`ADR-016`, `ADR-017`), `86`-measure PBIP static integrity (`53/53` JSONs), PostgreSQL M `CreateNavigationProperties=false` fix, live Power BI Desktop visual audit & screenshot capture for Modules 2 & 3. | Live Power BI layouts, rankings, 100% stacked leverage chart, supplier shock (`-698 bps`), and `$0.00` totals verified; screenshots archived. | **Passed (2027-01-01)** |
| `QA-07` | Phase 8 (Forecast & Scenarios) | Holdout backtest evaluation (`2.53%` WAPE vs `2.76%` Naive), PostgreSQL `dw.fact_forecast` (`6,912` rows, `$0.00` tie-out), `132`-measure PBIP integrity (`78/78` JSONs), live Power BI Desktop verification & visual polish of Modules 4 & 5. | Honest out-of-sample metrics; exact `$0.00` PostgreSQL & Power BI What-If tie-out; screenshots archived. | **Passed (2027-01-01)** |
| `QA-08` | Phases 9–11 (Reports, Master QA & Portfolio) | Fact-check of Monthly/QBR executive reports + automated 7-gate Master QA audit (`scripts/run_master_qa_audit.py`: PBIP, 5 real screenshots, zero placeholders, synthetic disclosure, `$0.00` tie-out, secret scan, repo hygiene). | `7 / 7` automated gates `PASS`; 100% traceable numbers; unmistakable synthetic disclosure. | **Passed (2027-01-01)** |

---

## 2. Completed Validation Evidence

### `QA-00` — Workspace Optimization Verification (2027-01-01)
- Verified all 13 foundation files (`GEMINI.md`, 5 rules, 6 skills, `documentation/design-system.md`).
- Confirmed rule file sizes (`GEMINI.md` 8.5 KB; `.agents/rules/*.md` 2.4–4.4 KB each — well within Antigravity's 24 KB per-file limit and 20,000-token rules budget).
- Verified YAML frontmatter on all 5 rules (`trigger` + `description`) and all 6 skills (`name` + `description`).
- Verified WCAG AA contrast rationale for refined small-text tokens (`#0F766E`, `#15803D`, `#B91C1C`) paired with core brand tokens.

### `QA-01` — Phase 1 Business Discovery Verification (2027-01-01)
- Verified all 10 Phase 1 documents (`FS-P1-01` to `FS-P1-10`) plus index `README.md` under `documentation/phase-1-business-discovery/`.
- Executed automated scan confirming zero `TBD`, `TODO`, or `FIXME` placeholders across all Phase 1 documents.
- Verified zero fabricated analytical results and explicit fictional/simulated disclosures across proposal, strategy, and risks.

### `QA-02` — Automated GitHub & Documentation Setup Verification (2027-01-01)
- Verified root `README.md`, `CHANGELOG.md`, `.gitignore`, and all 16 canonical files under `documentation/`.
- Executed secret/credential pattern scan across workspace before staging (`0` sensitive tokens, passwords, or keys found).
- Verified local Git repository initialization (`main` branch) and clean working tree post-commit.
- Verified remote push status honestly (local commits preserved; GitHub remote URL not yet configured).

### `QA-02B` — Phase 2 Data Research Verification (2027-01-01)
- Verified real specifications (row counts, structures, licenses) for 5 public datasets (Contoso, AdventureWorksDW, DataCo, Olist, Global Superstore) and public financial ratios for Schneider Electric, Rockwell Automation, and Honeywell via web search.
- Verified all 3 Phase 2 documents (`FS-P2-01`, `FS-P2-02`, `README.md`) contain zero `TBD`/`TODO` placeholders and zero secret matches.
- Verified local Python (`3.14.4`) availability and documented missing PostgreSQL (`psql`) as a Phase 4 prerequisite.

### `QA-02C` — Phase 2 Deterministic Generation & SHA-256 Reproducibility Verification (2027-01-01)
- Executed `scripts/generate_nexora_erp_data.py` (`seed=42`) and `scripts/validate_phase2_generation.py`: **`6 / 6` checks passed (`OVERALL_PASSED = True`)**.
- Verified `150,220` raw sales rows (`150,000` clean + `220` duplicates), `4,620` raw expense rows, `6,912` raw budget rows, `48/48` consecutive monthly periods, and `1,177` ground-truth logged anomalies (`0.26%`–`0.76%` across fact tables).
- Verified `$0.00` max error across all 4 row-level financial identities (`gross_sales`, `discount_amount`, `net_revenue`, `cogs_amount`) and `0` unexpected orphan foreign keys.
- Verified **100% deterministic reproducibility**: dual independent runs matched on **`13 / 13` SHA-256 file checksums**. Full evidence in [04-data-quality-baseline-report.md](./phase-2-data-research/04-data-quality-baseline-report.md).

### `QA-03` — Phase 3 Six-Dimension Audit, Cleaning & Reconciliation Verification (2027-01-01)
- Executed `scripts/audit_raw_data_quality.py`, `scripts/clean_and_stage_data.py`, and `scripts/validate_phase3_cleaning.py`: **`5 / 5` QA gates passed (`PHASE3_OVERALL_PASSED = True`)**.
- Verified **100% raw immutability**: `12 / 12` SHA-256 checksums in `data/01_raw/` matched Phase 2 bit-for-bit.
- Verified **`0` remaining defects** across all 12 cleaned staging tables (`149,880` clean sales, `4,600` clean expenses, `6,912` clean budgets) and **`$0.00` unexplained USD variance** across Raw − Duplicates − Quarantined = Clean Staging.
- Verified **`1,177 / 1,177` (`100.00%` Recall & `100.00%` Precision)** against `anomaly_ground_truth_log.csv` with `0` missed anomalies and `0` false positives.
- Built and verified 4-sheet Excel audit workbook [FinSight_Phase3_Control_Total_Reconciliation.xlsx](../excel/FinSight_Phase3_Control_Total_Reconciliation.xlsx).

### `QA-04` — Phase 4 PostgreSQL 19.0 Star Schema & Mart Reconciliation (2027-01-01)
- Loaded `finsight_dw` on PostgreSQL `19.0` via `scripts/load_and_validate_postgres.ps1` (`staging` → `dw` → `mart`) and executed `sql/06_reconciliation_checks.sql`.
- Verified **`8 / 8` SQL gates `PASS`** with **`$0.00` variance** across staging-to-DW row counts (`149,880` sales, `4,600` expenses, `6,912` budget), PK uniqueness, 7-way Star Schema join fan-out check, exact tie-out to Phase 3 Excel totals (`$847,945,543.61` Net Revenue, `$438,886,914.07` COGS, `$275,292,551.76` Expenses, `$133,766,077.78` Net Profit, `$1,552,846,288.99` Budget), and mart view reconciliation (`mart.vw_executive_pnl_monthly`, `mart.vw_budget_vs_actual_pnl`, `mart.vw_customer_pareto_concentration`). Evidence archived in [phase4_postgres_reconciliation.csv](./phase-4-sql-warehouse/phase4_postgres_reconciliation.csv).

### `QA-05` & `QA-06` — Live Power BI Desktop Three-Way Reconciliation & Executive Dashboard Visual Audit (2027-01-01)
- Verified live inside **Microsoft Power BI Desktop `2.161.851.0`** connected to `localhost:5432 / finsight_dw`:
  - **Total Revenue**: `$847,945,543.61` (`$847.95M` card) — exact `$0.00` match to PostgreSQL & Excel.
  - **Gross Profit**: `$409.06M` (`48.2%` GM), **OpEx**: `$232.90M` (`27.5%`), **EBIT**: `$176.16M` (`20.8%`), **Net Profit**: `$133.77M` (`15.8%`).
- Compared live Power BI Executive Dashboard directly against approved **Alternative A** and resolved 6 visual refinements in PBIR/TMDL (`Y2` combo line binding for `Net Profit Margin %`, `$M` Waterfall label formatting removing `bnM` clash, taller 58px dropdown slicers, scrollbar-free subtitle card, hidden redundant axis titles with direct data labels, and clean executive column aliases in Regional Table).
- Archived verified real screenshot in [01-executive-dashboard-powerbi.png](./screenshots/01-executive-dashboard-powerbi.png) and embedded in `README.md`.

### `QA-06B` — Phase 7 Live Power BI Verification (Modules 2 & 3) & PostgreSQL M Fix (2027-01-01)
- Resolved two real production findings caught during live Power BI Desktop `2.161.851.0` testing:
  1. Replaced unsupported `stackedColumnChart` with native PBIR `hundredPercentStackedColumnChart` on Page 2 (`Financial Performance`) and added executive `sortDefinition` across Modules 1–3 visuals (`770a9e4`).
  2. Added `[CreateNavigationProperties=false]` to all 12 PostgreSQL M partitions in `01_load_star_schema_tables.tmdl` (`9e94707`), permanently eliminating the PostgreSQL foreign-key cyclic metadata evaluation error on `dim_customer` and speeding up cold refresh.
- Verified live inside Power BI Desktop across all 3 executive & analytical pages (`0` errors, `$0.00` variance):
  - **Module 1 (`Executive Overview`, polished)**: Teal `Net Profit Margin %` secondary line rendering cleanly on `Y2`, Waterfall Bridge `$136.58M → $133.77M`, ranked BU bars & Regional Table (`$847,945,543.61`).
  - **Module 2 (`Financial Performance`, Alt 2A)**: 4 KPIs (`$232.90M` OpEx, `48.2%` GM, `27.5%` OpEx %, `$438.89M` COGS), complete 18-account P&L (`4000–7200`), ranked Departmental OpEx Variance (`Marketing +$0.40M` top), and 4-year 100% Operating Leverage stack (`EBIT 19.85% → 21.29%`).
  - **Module 3 (`Customer & Product`, Alt 3A)**: 5 KPIs (`2,400` customers, `17.0%` Top-10, `6.6%` Avg Discount, `48.2%` GM, `-698 bps` Peak Supplier Shock), ranked Segments & Product Categories, Supplier Shock table with `Apex Semiconductor (-698 bps)` & `Kuroda Micro-Actuators (-696 bps)` at rows 1–2 (`$438,886,914.07` COGS total), and ranked Country table highlighting `France (9.5% disc / 45.5% GM)` & `UK (8.6% disc / 46.1% GM)` (`$847,945,543.61` Revenue total).
- Archived all 3 verified real screenshots (`01-executive-dashboard-powerbi.png`, `02-financial-performance-powerbi.png`, `03-customer-product-powerbi.png`) under `documentation/screenshots/` and embedded them in `README.md`.

### `QA-07` — Phase 8 Forecasting, Holdout Backtesting & Live Power BI Verification (Modules 4 & 5) (2027-01-01)
- Executed `scripts/run_phase8_forecasting.py` (`seed=42`) on unseen FY2025 holdout (`Train FY2022–FY2024 → Test FY2025`): `Champion Blended ETS` achieved **`2.53%` Rev WAPE** (vs `2.76%` Seasonal Naive), **`1.59%` OpEx WAPE**, and **`6.81%` Net Profit WAPE** (`-1.68%` conservative bias).
- Loaded `6,912` rows into PostgreSQL `dw.fact_forecast` and verified exact `$0.00` penny tie-out ([phase8_postgres_reconciliation.csv](./phase-8-forecasting-scenarios/phase8_postgres_reconciliation.csv)): FY2026 Base Rev `$265,783,073.50`, Base Net Profit `$47,235,983.53`, Best Net Profit `$57,535,214.79`, Worst Net Profit `$35,441,471.52`.
- Verified live inside Power BI Desktop `2.161.851.0` (`22` tables, `21` active Star Schema links, `132` DAX measures, `6` pages, `64` visuals):
  - **Module 4 (`Financial Forecasting`, Alt 4A)**: Confirmed `$265.78M` Rev, `$71.05M` OpEx, `$47.24M` Net Profit, `2.53%` Holdout WAPE, Monthly Seasonal Combo (`1.31x` Dec peak), and 4-model Holdout Scorecard. Upgraded `m4_09_forecast_line` X-axis to continuous `dim_date[month_start_date]` (`Scalar`) so all 60 months (`2022–2026`) render without horizontal scrolling.
  - **Module 5 (`Strategic Scenarios`, Alt 5A)**: Confirmed `$265.78M` Sim Rev, `49.6%` GM, `$60.86M` EBIT, `$47.24M` Net Profit, 4 What-If lever controls, Best/Base/Worst/Custom bars (`$35.44M ↔ $57.54M`), exact penny Scenario P&L Matrix (widened to `418px`), and `+1%` Tornado Sensitivity (`+$2.11M` Pricing, `+$1.06M` COGS, `+$1.05M` Volume, `+$0.56M` OpEx).
- Archived real screenshots (`04-financial-forecasting-powerbi.png`, `05-strategic-scenarios-powerbi.png`) under `documentation/screenshots/` and embedded all 5 live dashboard previews in `README.md`.

### `QA-08` — Phases 9–11 Master Quality Assurance & Final Release Sign-Off (`v1.0.0`, 2027-01-01)
- Fact-checked 100% of Dec 2025 (`$25.68M` Rev, `48.1%` GM, `$4.82M` NP), Q4 FY2025 (`$69.63M` Rev, `$12.18M` NP, APAC `-5.3%` watchlist), FY2025 (`$243.84M` Rev, `$39.49M` NP), and FY2026 forecast/scenario figures in both Phase 9 Executive Reports (`FS-P9-01`, `FS-P9-02`) directly against validated `data/02_staging/` and PostgreSQL `finsight_dw`.
- Executed `scripts/run_master_qa_audit.py`: **`7 / 7` Master QA Gates `PASS` (`OVERALL_STATUS = PASS`)**:
  1. `01_pbip_integrity`: `PASS` (`78/78` JSONs, `25/25` TMDLs, `132` DAX measures, `6` pages, `64` visuals, `0` errors).
  2. `02_real_screenshots`: `PASS` (`5 / 5` real Power BI screenshots archived and embedded in `README.md`).
  3. `03_docs_and_placeholders`: `PASS` (`17/17` canonical docs present, `0` `TBD`/`TODO`/`FIXME` placeholders).
  4. `04_synthetic_disclosure`: `PASS` (`10 / 10` key reports, docs & SVG dashboard footers carry explicit Simulated/Synthetic disclosure).
  5. `05_reconciliation_tieout`: `PASS` (`$847,945,543.61` 4-yr Rev, `$438,886,914.07` COGS, `$265,783,073.50` FY26 Base Rev = `$0.00` variance).
  6. `06_secret_scan`: `PASS` (`0` credential/token/key hits).
  7. `07_repo_hygiene`: `PASS` (`0` disallowed raw CSVs, `.pbi` cache binaries, or files `>2 MB` tracked).
