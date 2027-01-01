# Initial Data Strategy — FinSight Enterprise Intelligence

**Document ID**: `FS-P1-06`  
**Status**: Phase 1 Draft — Pending Approval  
**Company Scenario**: NEXORA GLOBAL *(Fictional Multinational Enterprise)*  
**Governance Reference**: [.agents/rules/data-quality.md](../../.agents/rules/data-quality.md) · `data-quality-audit` skill

> **Synthetic Data Transparency Policy**: Any synthetic or simulated data generated or supplemented for NEXORA GLOBAL will be unmistakably labeled as **Simulated / Synthetic Portfolio Data** in raw folders, PostgreSQL table comments, documentation headers, and every Power BI report footer.

---

## 1. Strategic Objective

Build a realistic, financially coherent, enterprise-scale analytical dataset (**target: 100,000+ sales transactions** plus **36–48 months of departmental operating expenses and financial budgets**) that supports all six FinSight modules without broken math, unrealistic distributions, or silent data contradictions.

---

## 2. Research-First Acquisition Approach (Phase 2 Plan)

Per project governance, we will **never fabricate data prematurely**. In **Phase 2 (Data Research)**, we will first search, inspect, and score public enterprise/commercial datasets against FinSight's business requirements:

### 2.1 Candidate Public Datasets to Evaluate in Phase 2

| Candidate Public Source | Expected Strengths | Anticipated Gaps to Verify |
| :--- | :--- | :--- |
| **Microsoft Contoso / AdventureWorks DW** | Clean multinational Star Schema concepts, 100k+ sales rows, products, geographies, promotions, realistic unit costs. | Often lacks departmental OpEx (`FactExpenses`), realistic multi-year corporate budgets (`FactBudget`), and modern B2B supplier cost dynamics; widely overused if left unmodified. |
| **Kaggle / Open Commercial B2B & Supply Chain Datasets** (e.g., Global Superstore, DataCo Supply Chain, Olist) | Real-world messy data characteristics (great for Phase 3 cleaning), rich geographic/product transactions. | Frequently single-fact (orders only), weak P&L realism, inconsistent COGS/margin logic, or missing corporate OpEx & Budget tables. |
| **Public Financial Statement / FP&A Benchmark Ratios** (e.g., SEC/industry margin benchmarks) | Real-world Gross Margin %, OpEx % of Revenue, and seasonal patterns for B2B Tech/Industrial groups. | Aggregate annual/quarterly company statements only—no transaction-level grain. |

### 2.2 Evaluation Scorecard (Used in Phase 2)
Each candidate public dataset will be scored (1–5) on:
1. **Scale**: Can it support 100,000+ transaction rows across 3–4 full historical years?
2. **Dimensional Richness**: Countries, Business Units, Products, Customers, Suppliers, Departments.
3. **Financial Realism**: Realistic unit prices, discounts, COGS, and believable margins.
4. **Cross-Table Coherence**: Can Operating Expenses and Financial Budgets tie cleanly to the same entities, dates, and fiscal calendar?
5. **Licensing & Portfolio Ethics**: Open, permissively licensed for public GitHub portfolio use (no PII, no proprietary leaks).

---

## 3. Data Strategy Options & Recommended Hybrid Approach

| Option | Description | Pros | Cons |
| :--- | :--- | :--- | :--- |
| **Option A: Pure Public Dataset Only** | Use a single public dataset unmodified (e.g., Superstore or AdventureWorks). | Fast start; zero synthetic generation logic required. | Almost no single public dataset contains reconciled Sales + Departmental OpEx + Budgets + Suppliers + 4-year seasonality; risks looking like a generic tutorial portfolio. |
| **Option B: Hybrid Public-Grounded + Calibrated Synthetic Supplementary Data *(Recommended)*** | Use real public commercial datasets / industry financial benchmarks to calibrate real-world distributions (or adapt a public sales backbone), and generate **reproducible, financially consistent supplementary tables** (e.g., `FactExpenses`, `FactBudget`, `DimDepartment`, `DimSupplier`, or calibrated NEXORA transactions) via versioned Python scripts with a fixed random seed. | Achieves 100,000+ coherent rows, 100% realistic P&L reconciliation, authentic seasonality, supplier COGS linkages, and distinctive portfolio originality—while grounded in real benchmarks. | Requires disciplined generation documentation, explicit synthetic labeling, and strict validation so simulated logic has zero leaks or contradictions. |
| **Option C: Fully Custom Synthetic Enterprise Generator** | Generate every table from scratch in Python using documented financial parameters and real industry margin benchmarks. | Total control over schema cleanliness, multi-BU margin structures, controlled data quality issues for Phase 3, and zero licensing ambiguity. | Must be explicitly benchmarked against public financial ratios so distributions feel genuinely realistic rather than uniform/artificial. |

> **Recommendation**: Execute **Phase 2 Public Dataset Research** first. Based on verified findings, recommend either **Option B (Hybrid)** or **Option C (Benchmark-Calibrated Synthetic)** for your explicit approval before generating or ingesting a single row.

---

## 4. Target Dataset Specifications (Planned Scope)

| Table | Planned Row Scale | Time Coverage | Key Business Realism Rules |
| :--- | :--- | :--- | :--- |
| `FactSales` | **120,000 – 180,000 rows** | FY2022–FY2025 (48 months) | Multi-country orders across 3 BUs, realistic price/discount/COGS math (`Net Revenue = Qty × Unit Price - Discount`, `Gross Profit = Net Revenue - COGS`), Q4 enterprise procurement peak & Q1 softness, Pareto customer revenue distribution (~20% of customers driving ~65–75% of revenue). |
| `FactExpenses` | **4,000 – 8,000 rows** | FY2022–FY2025 (48 months) | Monthly departmental OpEx by Country, Business Unit/Corporate, Department (6 departments), and Expense Account (Payroll, Marketing, R&D, Logistics, Cloud/IT, G&A) scaling realistically with headcount/revenue plus targeted realistic variances (e.g., temporary logistics inflation or marketing campaign spend). |
| `FactBudget` | **3,000 – 6,000 rows** | FY2022–FY2025 (48 months) | Approved monthly Revenue, COGS, and OpEx targets at the exact conformed Budget grain (Month × Country/Region × BU/Department × Account), enabling true Budget vs. Actual variance analysis. |
| `FactForecast` | **600 – 1,500 rows** *(built in Phase 8)* | Holdout backtest (e.g., FY2025) + 12-month forward (FY2026) | Generated from validated historical actuals via transparent time-series modeling (trend + seasonality) with documented holdout MAPE/WAPE/Bias. |
| **Dimensions (8 tables)** | ~2,000–5,000 customers, 50 products, 25 suppliers, 8 countries, 6 departments, ~25 P&L accounts, 1,826 dates (5 yrs), 3+ scenarios | Conformed across all facts | Zero orphan keys, integer surrogate keys, clear business attributes. |

---

## 5. Data Lineage, Storage & Quality Governance

FinSight enforces a clean **three-zone data pipeline** so raw sources are never corrupted:

```text
[ 01_raw/ ]  (Immutable source extracts — never manually edited)
      │
      ▼  Phase 3: 6-Dimension Data Quality Audit + Reproducible Cleaning (SQL / Python)
[ 02_staging/ ]  (Cleaned, typed, standardized schemas — quarantine log for excluded rows)
      │
      ▼  Phase 4: Dimensional Modeling & Control-Total Reconciliation (PostgreSQL SQL)
[ 03_warehouse (PostgreSQL) ]  (Conformed Star Schema ready for Power BI & Excel)
```

### Mandatory Data Quality Controls (Enforced Before Phase 4 Sign-Off)
1. **Completeness**: Check null rates on all keys, dates, amounts, and categories.
2. **Uniqueness**: Verify zero duplicate primary keys and transaction grain keys.
3. **Validity**: Enforce `NUMERIC(18,2)` fixed decimal precision (never floats for financial money), ISO `YYYY-MM-DD` dates, and valid domain values.
4. **Accuracy & Reconciliation**: Prove `SUM(revenue)`, `SUM(cogs)`, `SUM(expenses)`, and `SUM(budget)` reconcile 100% across Raw → Staging → PostgreSQL → Power BI.
5. **Consistency**: Standardized country names, currency (`USD`), casing, and positive-magnitude accounting storage rules.
6. **Referential & Temporal Integrity**: Zero orphan foreign keys; contiguous 365/366-day `DimDate` table with no calendar gaps.
