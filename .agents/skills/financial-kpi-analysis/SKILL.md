---
name: financial-kpi-analysis
description: >-
  Defines, calculates, reconciles, and explains enterprise financial KPIs,
  margins, variances, ratios, and statement metrics (P&L, Balance Sheet, Cash
  Flow). Use whenever creating a KPI catalog, authoring financial SQL or DAX
  measures, performing budget-vs-actual variance analysis, or explaining
  financial formulas and performance metrics.
---

# Financial KPI Analysis

## Purpose

Ensure every financial KPI, ratio, and variance calculation in FinSight is mathematically accurate, accounting-sound, reconciled to source totals, and clearly explained so both executives and beginners understand exactly what the numbers mean.

## Instructions

- **Follow Financial Standards**: Strictly enforce [.agents/rules/financial-analysis.md](../../rules/financial-analysis.md) and [documentation/design-system.md](../../../documentation/design-system.md) formatting standards.
- **Ratio of Sums Only**: Always calculate margins, growth rates, and ratios from aggregated totals (`SUM(Numerator) / SUM(Denominator)`), never by averaging pre-computed percentages.
- **Zero-Safe Math**: Protect all divisions with `NULLIF(x, 0)` (SQL) or `DIVIDE(a, b, BLANK())` (DAX). Never output `Infinity`, `NaN`, or misleading `0.0%` when a denominator is zero.
- **Flow vs. Point-in-Time Discipline**: Never sum balance sheet or headcount snapshots across months; use closing balance or period average logic as appropriate.
- **Polarity Awareness**: Always define whether higher values are favorable (`Higher is Better`) or unfavorable (`Lower is Better`, e.g., OpEx Ratio, Cost of Revenue %, DSO, Churn) so variance signs and color indicators are never inverted.
- **Teach Every KPI**: For each important KPI, explain the business intuition, formula, and interpretation clearly (using Albanian in chat when helpful; keeping formal KPI catalog entries in English).
- **Never Invent Numbers**: Compute all metrics exclusively from validated data; clearly flag synthetic/simulated datasets.

## Workflow

1. **Clarify Financial Scope (PLAN)**:
   - Identify the financial domain (P&L / Profitability, Budget vs. Actuals, Cash Flow & Liquidity, Working Capital, SaaS/Revenue Economics, or Departmental Cost Control).
   - Confirm fiscal calendar, reporting currency, sign conventions (debit/credit or positive/negative expenses), and baseline comparisons (Budget, Forecast, Prior Period, Prior Year).
2. **Design KPI Specifications (REVIEW & APPROVE)**:
   - Draft a structured KPI specification table containing:
     - **KPI Name & Code**
     - **Business Definition**
     - **Exact Formula** (conceptual + SQL/DAX)
     - **Data Grain & Source Tables/Accounts**
     - **Aggregation Type** (Additive Flow vs. Semi-Additive Snapshot vs. Non-Additive Ratio)
     - **Favorable Polarity** (`Higher = Favorable` or `Lower = Favorable`)
     - **Display Format** (e.g., `$#,##0.0M`, `0.0%`, `+#,##0 bps`, `0.0x`)
     - **Caveats / Edge Cases**
   - Review the definitions with the user and confirm alignment before writing production measures.
3. **Implement Calculations (IMPLEMENT)**:
   - Build clean, modular SQL views or DAX measures (using base measures composed into derived measures—e.g., `Total Revenue`, `COGS`, `Gross Profit = [Total Revenue] - [COGS]`, `Gross Margin % = DIVIDE([Gross Profit], [Total Revenue])`).
   - Implement absolute variance (`Actual - Comparison`), relative variance (`(Actual - Comparison) / ABS(Comparison)`), and rate variance in `pp` / `bps`.
4. **Reconcile & Edge-Test (VALIDATE)**:
   - Tie every base measure (`Revenue`, `COGS`, `OpEx`, `Net Income`, `Cash`) back to raw source/ledger totals.
   - Verify subtotal roll-ups (e.g., segments sum to total company; months sum to YTD).
   - Test boundary scenarios: zero prior-year base, negative prior-year net income (where standard `% YoY` breaks and should show `N/M` — Not Meaningful — alongside dollar variance), partial months, and multi-entity filtering.
5. **Document & Explain (DOCUMENT)**:
   - Update the FinSight KPI Dictionary / Metrics Catalog in `documentation/` in professional English.
   - Summarize key calculation insights and teaching notes for the user.

## Acceptance Criteria

- [ ] Every KPI has a complete specification (definition, formula, grain, polarity, formatting, caveats).
- [ ] All ratios use ratio-of-sums logic and divide-by-zero protection.
- [ ] Flow and balance metrics follow correct temporal aggregation rules.
- [ ] Variance signs and favorable/unfavorable polarity are verified for both revenue and cost metrics.
- [ ] Edge cases (zero base, negative-to-positive flips, partial periods) are explicitly handled and tested.
- [ ] Reconciled totals tie out to validated source data with zero unexplained discrepancies.
- [ ] KPI catalog documentation is updated in English and key concepts are explained clearly.
