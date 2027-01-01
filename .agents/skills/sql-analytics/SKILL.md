---
name: sql-analytics
description: >-
  Guides the design, writing, optimization, and reconciliation of analytical SQL
  queries, dimensional views, star schema transformations, and financial
  aggregations. Use whenever writing SQL to explore data, build staging or
  mart layers, compute period-over-period financial metrics, or validate query
  results against source tables.
---

# SQL Analytics

## Purpose

Produce clean, readable, grain-safe, and fully reconciled analytical SQL that serves as a trustworthy foundation for BI semantic models, financial KPIs, and executive reporting.

## Instructions

- **Grain First, Join Second**: Always identify and declare the exact grain of every source table and CTE before writing a `JOIN` or `GROUP BY`. Never join two tables at different grains without aggregating one side first.
- **Readable Modular CTEs**: Structure complex queries with clearly named Common Table Expressions (`WITH raw_... AS (...), cleaned_... AS (...), aggregated_... AS (...)`) so each transformation step is transparent and easy for a beginner to read and audit.
- **Explicit Columns & Aliases**: Avoid `SELECT *` in production analytical views or marts. Explicitly list columns, cast financial values to fixed decimal/numeric types (e.g., `DECIMAL(18, 2)`), and use consistent snake_case naming.
- **Zero-Safe & Null-Safe Expressions**: Use `NULLIF(denominator, 0)` for all ratios and explicit `COALESCE(...)` only where `0` is business-accurate (never silently convert genuinely missing values into zero without documenting why).
- **Deterministic Filtering & Dates**: Filter dates using half-open ranges (`date_col >= '2026-01-01' AND date_col < '2027-01-01'`) or explicit fiscal calendar keys from `dim_date` rather than brittle string slicing.
- **No Unverified Queries**: Never assume a SQL query returns accurate results without verifying row counts, null behavior, and monetary control totals.
- **Teach SQL Concepts**: Briefly explain window functions, CTEs, join types, and grain prevention techniques in plain language (using Albanian in chat when helpful; keeping SQL comments and docs in English).

## Workflow

1. **Inspect Schema & Grain (PLAN)**:
   - Inspect existing SQL files, table schemas, primary/foreign keys, and sample rows before writing queries.
   - State the business question and the exact output grain (e.g., *one row per fiscal_month, entity_id, account_category*).
2. **Design Transformation Plan (REVIEW & APPROVE)**:
   - Outline the layered CTE/view flow (Staging → Enriched/Joined → Aggregated Mart) and verify with the user for major schema or mart changes.
3. **Author Clean Analytical SQL (IMPLEMENT)**:
   - Write modular CTEs with brief English comments explaining business logic (not obvious syntax).
   - Use standard SQL window functions (`SUM() OVER (...)`, `LAG()`, `ROW_NUMBER()`) cleanly for YTD running totals, MoM/YoY comparisons, and ranking.
   - Separate raw preservation from cleaned/curated analytical views.
4. **Reconcile & Test (VALIDATE)**:
   - Run **fan-out check**: compare row count before and after every `JOIN`.
   - Run **control-total check**: verify `SUM(amount)` in the final analytical output ties exactly to the source fact table (or explicitly accounts for documented exclusions).
   - Run **uniqueness check**: confirm the output grain has zero duplicate keys (`COUNT(*) = COUNT(DISTINCT grain_key)`).
   - Run **edge-case check**: inspect null join matches (`LEFT JOIN` orphans), divide-by-zero rows, and period boundaries.
5. **Document (DOCUMENT)**:
   - Document view grain, source dependencies, business filters, and validation totals in the appropriate `documentation/` file or schema catalog.

## Acceptance Criteria

- [ ] Output grain is explicitly declared and verified unique (zero duplicate grain rows).
- [ ] Modular CTE structure is clean, readable, and free of `SELECT *` in curated outputs.
- [ ] No unintended join fan-out or double counting exists.
- [ ] Financial control totals reconcile directly to validated source tables.
- [ ] All divisions use `NULLIF` and financial columns use exact decimal precision.
- [ ] SQL comments and updated documentation are written in professional English.
