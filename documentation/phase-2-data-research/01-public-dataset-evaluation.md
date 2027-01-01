# Public Dataset Evaluation & Industry Benchmark Research — Phase 2

**Document ID**: `FS-P2-01`  
**Status**: Phase 2 Deliverable — Pending Approval  
**Company Scenario**: NEXORA GLOBAL *(Fictional Multinational B2B Industrial & Commercial Technology Group)*  
**Standards Reference**: [.agents/rules/data-quality.md](../../.agents/rules/data-quality.md) · [06-initial-data-strategy.md](../phase-1-business-discovery/06-initial-data-strategy.md)

---

## 1. Research Objective

Per FinSight's **Research-First Data Strategy**, we evaluated **five prominent public BI/commercial datasets** and **three public multinational industrial-technology financial benchmarks** before designing or generating any project data. The goal is to verify whether an existing public dataset satisfies all six FinSight modules—or whether a hybrid or benchmark-calibrated synthetic design is analytically superior.

---

## 2. Public Dataset Candidate Evaluation

### 2.1 Candidate Overview (Verified Public Specifications)

| Dataset | Scale & Granularity | Structure | License | Key Financial / BI Limitations for FinSight |
| :--- | :--- | :--- | :--- | :--- |
| **1. SQLBI Contoso Data Generator** | Scalable (10K to 100M+ orders; ~2× line items) | Retail Star Schema (`Sales`, `Product`, `Customer`, `Store`, `Date`, `Currency`) | Open Source (MIT / SQLBI terms) | **B2C retail focus**: lacks `FactExpenses`, `FactBudget`, `DimDepartment`, `DimAccount` (P&L hierarchy), and B2B `DimSupplier` COGS exposure. |
| **2. Microsoft AdventureWorksDW** | `FactInternetSales` (~60,398 rows), `FactFinance` (~39,409 rows) | Classic Star Schema (Sales + GL Finance + Resellers) | MIT / Microsoft Sample | **Below 100k sales target** (~60k internet sales), bicycle-retail domain, heavily overused in entry-level portfolios, dated fiscal years. |
| **3. DataCo Smart Supply Chain (Kaggle)** | **180,519 rows**, 53 columns | Single flat denormalized CSV table | CC0: Public Domain | **No corporate P&L**: lacks departmental `FactExpenses`, multi-year `FactBudget`, `DimAccount`, and clean multi-BU B2B margin structure. |
| **4. Olist Brazilian E-Commerce (Kaggle)** | **112,650 order items** across 9 relational CSVs | Relational marketplace schema (orders, items, payments, sellers, reviews) | CC BY-NC-SA 4.0 | **Single-country (Brazil) B2C marketplace**: no COGS, no Gross Margin, no Operating Expenses, no Financial Budgets, non-commercial license nuance. |
| **5. Global Superstore (Kaggle / Tableau)** | **51,290 rows**, 24–27 columns | Single flat CSV table | Educational / Public Sample | **Below 100k target**, flat schema, widely considered cliché in BI portfolios, no departmental OpEx, no Budget, no Suppliers. |

### 2.2 Weighted Evaluation Scorecard (1 = Poor, 5 = Excellent)

| Criterion (Weight) | Contoso Generator | AdventureWorksDW | DataCo Supply Chain | Olist E-Commerce | Global Superstore |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **1. Scale (100k+ rows, 4 full yrs)** (20%) | 5 | 2 | 5 | 4 | 2 |
| **2. Dimensional Richness (Countries, BUs, Depts, Suppliers)** (25%) | 3 | 3 | 3 | 2 | 2 |
| **3. B2B Financial & Margin Realism** (20%) | 3 | 3 | 2 | 1 | 2 |
| **4. Multi-Fact P&L Coherence (Sales + OpEx + Budget)** (25%) | 2 | 4 | 1 | 1 | 1 |
| **5. Licensing & Portfolio Differentiation** (10%) | 4 | 2 | 3 | 3 | 1 |
| **Weighted Total (out of 5.00)** | **3.15** | **2.95** | **2.65** | **2.05** | **1.65** |

### 2.3 Key Research Finding
**No single unmodified public dataset supports all six FinSight modules.** Even the highest-scoring public candidate (**SQLBI Contoso**, 3.15/5.00) is a B2C retail model missing departmental Operating Expenses (`FactExpenses`), approved Corporate Budgets (`FactBudget`), P&L account hierarchies (`DimAccount`), and B2B Supplier linkages (`DimSupplier`). Using any of these unmodified would either break Modules 2, 4, and 5 or force artificial workarounds.

---

### 3. Public Industry Financial Benchmarks (Verified Official Filings)

To ensure NEXORA GLOBAL's simulated financials mirror genuine multinational B2B Industrial & Commercial Technology economics (rather than arbitrary random numbers), we verified audited FY2024 public filings from three real-world industry leaders (full citations, filing dates, and assumptions documented in [03-benchmark-sources-and-methodology.md](./03-benchmark-sources-and-methodology.md)):

| Benchmark Metric | **Schneider Electric** *(2024 URD, Mar 26, 2025)* | **Rockwell Automation** *(FY24 10-K, Nov 12, 2024)* | **Honeywell** *(2024 10-K, Feb 2025)* | **Target NEXORA GLOBAL Calibration Corridor** |
| :--- | :---: | :---: | :---: | :---: |
| **Consolidated Gross Margin %** | **42.6%** | **46.6%** (`$3,851M / $8,264M`) | **45.0%** (`$17,314M / $38,498M`) | **45.0% – 47.5%** *(blended across 3 BUs)* |
| **Operating / Segment Margin %** | **18.6%** *(Adj. EBITA)* | **14.4%** GAAP / **19.3%** Segment | **19.3%** (`$7,441M / $38,498M`) | **16.5% – 19.5%** *(EBIT Margin)* |
| **R&D Intensity (% of Revenue)** | **5.9%** | **5.8%** (`$477.3M` note; in COGS) | **4.0%** co-funded (`6.9%` total) | **5.5% – 5.9%** *(dedicated R&D OpEx)* |
| **Net / Pre-Tax Margin Reference** | **11.2%** *(Group Net Income)* | **13.3%** *(Pre-tax margin)* | — | **12.5% – 14.8%** *(Management Net Margin)* |
| **Segment Margin Divergence** | Energy Mgmt vs. Industrial Auto | Software & Control **24.2%**, Intelligent Devices **18.4%**, Lifecycle Services **16.1%** | Multi-industrial portfolio | **BU1 Hardware**: ~35%–37% GM<br>**BU2 Software/Cloud**: ~73%–75% GM<br>**BU3 Parts & Services**: ~45%–47% GM |

*Note: Benchmarks inform synthetic business assumptions only; generated records never represent actual company data.*

---

## 4. Data Strategy Decision: Recommended Approach & Alternatives

| Option | Description | Advantages | Disadvantages | Verdict |
| :--- | :--- | :--- | :--- | :---: |
| **Option A: Pure Public Dataset** | Load Contoso or AdventureWorksDW unmodified. | Zero generation code. | Missing `FactExpenses`, `FactBudget`, `DimSupplier`, and B2B NEXORA structure; fails core financial requirements. | **Rejected** |
| **Option B: Hybrid (Contoso Sales + Synthetic OpEx/Budget)** | Download Contoso retail sales CSVs and synthetically generate matching OpEx, Budgets, Departments, and Suppliers. | Real SQLBI sales distributions. | Awkward domain clash (Contoso sells retail cameras/TVs to consumers, which clashes with B2B industrial accounts, R&D departments, and enterprise supplier narratives). | **Runner-Up Alternative** |
| **Option C: Benchmark-Calibrated Synthetic Enterprise ERP Generator *(Recommended)*** | Build a transparent, fixed-seed (`seed=42`) Python generator calibrated directly to the **Schneider Electric / Rockwell Automation / Honeywell** financial benchmarks above, generating **150,000+ B2B sales line items** plus reconciled `FactExpenses`, `FactBudget`, and all 8 conformed dimensions—with controlled, realistic raw anomalies for Phase 3 cleaning practice. | 100% cohesive NEXORA GLOBAL multinational story; exact multi-BU margin realism; authentic seasonality, Pareto customer concentration, supplier inflation events, and realistic Budget vs. Actual variances; clean MIT/portfolio originality; 100% reproducible. | Strictly **Simulated / Synthetic Portfolio Data**—requires unmistakable labeling across all schemas, docs, and dashboard footers (already mandatory under FinSight governance). | **Recommended** |

---

## 5. Local Environment Readiness Check (Verified in Phase 2)

During Phase 2 inspection of the local Windows environment:
- **Python**: `Python 3.14.4` detected and ready for Phase 2/3 data generation & profiling scripts.
- **Git**: `Git 2.56.1` configured and linked to `origin` (`https://github.com/eglissy/FinSight-Enterprise-Intelligence.git`).
- **PostgreSQL (`psql`)**: Not yet detected on system `PATH`—will need PostgreSQL 16/17 installed (free local installer) prior to **Phase 4: SQL & Data Warehouse**.
