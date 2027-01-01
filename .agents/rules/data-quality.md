---
trigger: always_on
description: Mandatory data validation, profiling, cleaning, reconciliation, and synthetic-data disclosure standards enforced on every dataset and analytical deliverable.
---

# Data Quality & Integrity Standards

## 1. Non-Negotiable Integrity Rules

- **Never Skip Data Validation**: Every raw, staged, or modeled dataset must pass profiling and validation checks before being used in KPIs, SQL views, DAX models, or dashboards.
- **Never Invent Data or Analytical Results**: Never fill in missing numbers with guesses, fabricated benchmarks, or unverified assumptions. Report gaps transparently.
- **Explicit Synthetic Data Disclosure**: Never present synthetic, simulated, mock, or educational datasets as real company data. If synthetic data is used in FinSight (for example, to build an enterprise BI portfolio/demo model), clearly label it as **Synthetic / Simulated Data** in:
  - Dataset documentation and README files
  - Data dictionary and pipeline headers
  - Dashboard footers or subtitles where executives or reviewers view numbers

## 2. Mandatory Six-Dimension Validation Framework

Before promoting any dataset into analytics or reporting, audit all six dimensions:

1. **Completeness**: Check null rates, blank strings, and missing required columns (especially keys, dates, amounts, and categories).
2. **Uniqueness**: Verify primary keys and natural keys have zero unintended duplicates.
3. **Validity**: Confirm data types, currency/date formats, allowed categorical domains, and realistic numeric bounds (e.g., no negative quantities where impossible, valid fiscal dates).
4. **Accuracy & Reconciliation**: Tie out row counts and financial control totals (`SUM(amount)`, `COUNT(*)`) from raw source through every transformation layer to final output.
5. **Consistency**: Check naming conventions, casing, currency units, sign conventions, and cross-table alignment (e.g., same entity ID maps consistently across Actuals and Budget).
6. **Integrity (Referential & Temporal)**: Check for orphan foreign keys (fact rows missing matching dimension records) and date continuity gaps (missing months, future typos, out-of-range posting dates).

## 3. Cleaning & Transformation Hygiene

- **Preserve Raw Data**: Treat raw source files/tables as immutable. Apply all cleaning in reproducible, documented transformation layers (e.g., Raw → Staging/Cleaned → Curated/Mart).
- **Document Every Cleaning Decision**: Record how nulls, duplicates, outliers, currency conversions, or malformed dates were handled and why.
- **Never Silently Drop Rows**: Any excluded, filtered, or quarantined rows must be counted, explained, and reconciled against source totals.
- **Schema & Type Discipline**: Enforce explicit types (fixed decimal/currency for monetary amounts—avoid floating-point rounding drift in financial ledgers; ISO `YYYY-MM-DD` for dates).

## 4. Validation Gate Before Reporting

No chart, KPI, or executive insight may be presented as complete until:
- [ ] Source-to-target row counts and monetary control totals are checked and reconciled.
- [ ] Nulls, duplicates, orphan keys, and outliers are inspected and resolved or explicitly documented.
- [ ] Any synthetic/simulated data status is prominently disclosed.
