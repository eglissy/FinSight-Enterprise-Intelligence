---
name: data-quality-audit
description: >-
  Performs a systematic six-dimension data quality audit (completeness,
  uniqueness, validity, accuracy/reconciliation, consistency, and referential/
  temporal integrity) on raw or transformed datasets. Use before modeling,
  building SQL marts, calculating financial KPIs, or creating dashboards—and
  whenever investigating unexpected numbers or discrepancies.
---

# Data Quality Audit

## Purpose

Prevent garbage-in, garbage-out analytics by rigorously auditing every dataset across six enterprise data quality dimensions before any modeling, KPI calculation, or dashboard work begins.

## Instructions

- **Mandatory First Gate**: Always run a data quality audit before trusting a new or updated dataset. Never skip validation to move faster.
- **Evidence-Based Findings Only**: Report exact measured counts, percentages, min/max values, and sample offending keys—never estimate or gloss over anomalies.
- **Immutable Raw Sources**: Never overwrite raw input files during auditing. Document anomalies and handle cleaning in reproducible staging transformations.
- **Explicit Synthetic Data Verification**: Check provenance and explicitly confirm whether the dataset is real business data or synthetic/simulated data; record its classification clearly at the top of the audit report.
- **Severity Classification**: Classify every finding as:
  - **Blocker (Critical)**: Corrupts totals, breaks primary/foreign keys, causes double counting, or invalidates financial reporting (must fix before proceeding).
  - **Warning (Moderate)**: Partial missing attributes, minor naming inconsistencies, or edge-case outliers (must document and agree on handling rule).
  - **Info (Low)**: Cosmetic formatting or expected business nulls (document for transparency).
- **Beginner-Friendly Coaching**: Explain *why* each data issue matters for BI and financial accuracy (using Albanian in chat when helpful; writing the formal audit report in English).

## Workflow

1. **Inventory & Provenance Check (PLAN)**:
   - List all files/tables in scope, their row counts, column counts, file sizes, and data provenance (Real vs. Synthetic/Simulated).
   - Inspect schemas, data types, and expected grain for each table.
2. **Execute Six-Dimension Audit Checks (IMPLEMENT / INSPECT)**:
   - **Completeness**: Measure null/blank count and `%` per column; flag required columns (`id`, `date`, `amount`, `account`, `entity`) with any missing values.
   - **Uniqueness**: Test declared primary/natural keys for duplicates and report exact duplicate counts.
   - **Validity**: Check date parsing/ranges, numeric types, unexpected negative/zero values, currency symbols embedded in text, and out-of-domain categories.
   - **Accuracy & Reconciliation**: Capture baseline control totals (`COUNT(*)`, `SUM(amount)`, `MIN/MAX(date)`, debit/credit balance check if ledger data).
   - **Consistency**: Check casing/whitespace mismatches (`"EMEA"` vs `"emea "`), currency unit consistency, sign convention consistency, and alignment across related tables (e.g., Actuals vs. Budget).
   - **Integrity (Referential & Temporal)**: Check for orphan foreign keys between facts and dimensions, and check date coverage for missing months/days or out-of-range dates.
3. **Compile Audit Report & Remediation Plan (REVIEW)**:
   - Summarize findings in a structured English audit report with a pass/fail scorecard, severity ratings, exact evidence, and proposed cleaning/remediation rules.
   - Present trade-offs to the user and **wait for approval (APPROVE)** on remediation decisions that affect business logic (e.g., how to treat unmapped accounts or outliers).
4. **Verify Post-Cleaning Reconciliation (VALIDATE)**:
   - After cleaning transformations are applied, re-run all failed checks and prove that source-to-target row counts and monetary totals reconcile (accounting explicitly for every quarantined/excluded row).
5. **Save Audit Record (DOCUMENT)**:
   - Store or update the data quality log/report in `documentation/` so future work has a verified audit trail.

## Acceptance Criteria

- [ ] All six data quality dimensions have been executed with concrete measured evidence (no assumptions).
- [ ] Dataset provenance (Real vs. Synthetic/Simulated) is explicitly documented.
- [ ] Every Blocker issue is resolved or explicitly signed off with a documented remediation rule.
- [ ] Baseline and post-cleaning row counts and financial control totals are reconciled.
- [ ] Formal Data Quality Audit Report is saved/updated in professional English.
