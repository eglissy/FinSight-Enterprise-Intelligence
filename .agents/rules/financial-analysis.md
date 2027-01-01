---
trigger: model_decision
description: Apply whenever defining, calculating, auditing, or reporting financial KPIs, P&L, balance sheet, cash flow metrics, budgets, forecasts, variances, margins, or financial ratios.
---

# Financial Analysis & Reporting Standards

## 1. Financial Calculation Accuracy

- **Ratio of Sums, Never Average of Ratios**: Always compute margins, yields, and ratios as the ratio of aggregated numerators to aggregated denominators (e.g., `SUM(GrossProfit) / SUM(Revenue)`), never by averaging row-level percentages.
- **Safe Division**: Protect every division against divide-by-zero (`DIVIDE()` in DAX, `NULLIF(denominator, 0)` in SQL) and define explicitly how zero/missing denominators display (`—` or `N/A`, never `Infinity`, `NaN`, or misleading `0%`).
- **Time-Period Alignment**: Ensure apples-to-apples comparisons across periods (e.g., same number of trading days/months for YTD vs. Prior Year YTD; clearly label partial periods such as *MTD through Day 15* or *YTD Actuals*).
- **Sign & Accounting Conventions**: Document sign conventions explicitly for every financial dataset (e.g., whether expenses are stored as negative or positive numbers, credit vs. debit signs in General Ledger extracts) before writing formulas.

## 2. Mandatory KPI Documentation

Every important financial KPI or metric introduced in FinSight must be clearly explained and documented with:

1. **Metric Name & Business Meaning**: What business performance it measures in plain English (plus Albanian explanation in chat when helpful for learning).
2. **Exact Formula**: Both conceptual formula and technical SQL/DAX definition.
3. **Grain & Source**: Underlying tables/accounts and time basis (accrual vs. cash, flow vs. point-in-time balance).
4. **Favorable Polarity**: Whether an increase is favorable (`Higher is Better`, e.g., Revenue, Gross Margin, Free Cash Flow) or unfavorable (`Lower is Better`, e.g., OpEx Ratio, DSO, Churn, Debt-to-Equity).
5. **Formatting Standard**: Currency unit, scaling (`K`, `M`, `B`), decimal precision, `%`, `bps`, or multiple (`x`).
6. **Caveats & Edge Cases**: Known exclusions, one-off items, seasonality, or accounting nuances.

## 3. Variance & Performance Conventions

- **Always Express Variance in Both Absolute & Relative Terms** where meaningful (e.g., `+$1.2M / +8.4% vs. Budget`).
- **Basis Points (`bps`) for Rate Changes**: Express changes in percentages or margins in percentage points (`pp`) or basis points (`bps`, where `100 bps = 1.00 pp`) rather than ambiguous percentage-of-percentage changes (e.g., Gross Margin rose from `42.0%` to `43.5%` → `+150 bps` or `+1.5 pp`).
- **Polarity-Aware Labeling**: Label variances as **Favorable (Fav / F)** or **Unfavorable (Unfav / U)**—not just "up" or "down"—so expenses running under budget are accurately presented as favorable (green).
- **Flow vs. Balance Rules**:
  - **Income Statement & Cash Flow (Flow metrics)**: Additive across time (`SUM`).
  - **Balance Sheet & Headcount (Snapshot/Semi-additive metrics)**: Non-additive across time; aggregate using period-ending (`LASTDATE` / `CLOSINGBALANCEMONTH`) or period-average logic, never raw sums across months.

## 4. Financial Reconciliation Gate

Before accepting any financial report or dashboard measure:
- [ ] Total Revenue, COGS, Gross Profit, OpEx, EBITDA, and Net Income tie out exactly to trial balance / source ledger totals.
- [ ] Subtotals equal the exact sum of their displayed line items (no hidden rounding drift left unexplained).
- [ ] Variance formulas (`Actual - Budget`, `Actual - Prior Year`) follow consistent favorable/unfavorable sign rules.
- [ ] Balance sheet equation (`Assets = Liabilities + Equity`) or cash roll-forward (`Opening + Net Change = Closing`) reconciles when applicable.
