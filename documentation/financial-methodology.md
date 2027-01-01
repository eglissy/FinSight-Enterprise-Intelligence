# Financial Methodology — FinSight Enterprise Intelligence

**Status**: Phase 1 Active Standard  
**Last Updated**: 2027-01-01  
**Standards Reference**: [.agents/rules/financial-analysis.md](../.agents/rules/financial-analysis.md) · [design-system.md](./design-system.md)

---

## 1. Management P&L Hierarchy

FinSight reports NEXORA GLOBAL's financial performance using a standardized **Management Income Statement (P&L)** ordered via `DimAccount[display_order]`:

```text
  Net Revenue (Gross Sales - Discounts - Returns)
- Cost of Goods Sold (COGS)
= Gross Profit  [Gross Margin % = Gross Profit / Net Revenue]
- Operating Expenses (OpEx: Sales, Marketing, R&D, Operations, Finance, HR/G&A)
= Operating Profit (EBIT)  [Operating Margin % = EBIT / Net Revenue]
- Non-Operating Items & Tax (if explicitly modeled in Phase 2)
= Net Profit  [Net Profit Margin % = Net Profit / Net Revenue]
```

## 2. Sign & Accounting Storage Conventions

- **Positive-Magnitude Storage**: `net_revenue`, `cogs_amount`, and `expense_amount` are stored as positive `NUMERIC(18,2)` USD amounts (returns/credits recorded explicitly as negative revenue or dedicated return amounts). Subtraction is executed cleanly in SQL/DAX measures so sign bugs cannot silently invert totals.
- **Flow vs. Semi-Additive Rule**: Income Statement and expense metrics are **additive flows** across time (`SUM`). Point-in-time metrics (e.g., Active Customers, Balance/Headcount snapshots if added later) are never naively summed across months.

## 3. Variance & Polarity Methodology

| Metric Type | Variance Formula | Positive Result (`> 0`) | Negative Result (`< 0`) | Visual Encoding |
| :--- | :--- | :--- | :--- | :--- |
| **Revenue / Profit** | `Actual - Baseline` | **Favorable** (`Fav`) | **Unfavorable** (`Unfav`) | Green `▲` for Fav; Red `▼` for Unfav |
| **COGS / OpEx** | `Actual - Baseline` | **Unfavorable** (Over Budget) | **Favorable** (Under Budget / Savings) | Red `▲` for Overrun; Green `▼` for Savings |
| **Margins (`%`)** | `(Actual % - Baseline %) × 10,000` | **Favorable** (`+bps`) | **Unfavorable** (`-bps`) | Reported in `bps` or `pp` |

- **Negative Baseline Guard**: When Prior Year or Budget Net Profit is `≤ 0`, `%` variance displays as `N/M` (*Not Meaningful*) while the exact dollar variance (`$`) is always shown.
- **Materiality Band**: Variances within `±0.5%` may be styled Neutral Slate (`#475569`) to focus executive attention on material shifts.

## 4. Three-Way Financial Reconciliation Policy

No financial dashboard or report is released until **three-way control-total reconciliation** passes with **0.00% unexplained variance**:
1. **PostgreSQL Warehouse (`dw` / `mart`)** control totals (`SUM(net_revenue)`, `SUM(cogs_amount)`, `SUM(expense_amount)`, `SUM(budget_amount)`).
2. **Microsoft Excel** independent audit & reconciliation schedule.
3. **Microsoft Power BI** DAX measures across Grand Total, Year, Region, Business Unit, and Department slices.
