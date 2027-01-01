# Financial Forecasting & Scenario Methodology — FinSight Enterprise Intelligence

**Status**: Pending Phase 8 (Forecasting & Scenario Analysis)  
**Last Updated**: 2027-01-01  
**Standards Reference**: [05-kpi-catalog.md](./phase-1-business-discovery/05-kpi-catalog.md) · [07-proposed-architecture.md](./phase-1-business-discovery/07-proposed-architecture.md)

> **Status Note**: No forecast models have been trained or evaluated yet. This document records the approved Phase 1 methodological blueprint; actual model selection, holdout accuracy scores (MAPE, WAPE, Bias), and scenario parameters will be populated in **Phase 8** after validated historical actuals exist.

---

## 1. Planned Forecasting Pipeline (Module 4)

1. **Input Data**: Validated monthly historical Actuals (`FactSales` Revenue/COGS and `FactExpenses` OpEx) from PostgreSQL (`FY2022–FY2025`).
2. **Seasonality Extraction**: De-trended monthly seasonal indices computed to quantify calendar peaks (e.g., Q4 enterprise procurement) and troughs cleanly.
3. **Candidate Models Evaluated in Python**:
   - **Baseline Benchmark**: Seasonal Naive (prior year same month × trend factor) — mandatory benchmark to prove statistical models add genuine value.
   - **Statistical Time-Series Models**: Holt-Winters Exponential Smoothing (ETS) and/or SARIMA / Prophet evaluated objectively on identical holdout splits.
4. **Strict Out-of-Sample Holdout Backtesting**:
   - Train on earlier years (e.g., FY2022–FY2024) and evaluate strictly on unseen holdout year (FY2025).
   - Required accuracy metrics: **WAPE** (primary enterprise weighted error), **MAPE**, and **Forecast Bias %**.
5. **Warehouse Persistence**: Winning model's backtest predictions and 12-month forward forecast (`FY2026`, with prediction bounds) written to `dw.fact_forecast`.

## 2. Planned Strategic Scenario Framework (Module 5)

- **Static Benchmark Scenarios (`DimScenario`)**: Pre-calibrated **Best Case**, **Base Case**, and **Worst Case** trajectories stored alongside forecasts.
- **Interactive Executive What-If Parameters (Power BI DAX)**:
  - Volume Growth Lever (`%`)
  - Pricing Lever (`%`)
  - Supplier / COGS Inflation Lever (`%`)
  - OpEx Optimization / Expansion Lever (`%`)
- **Governance Rule**: Simulated scenario outputs will always be visually separated and clearly labeled so they are never mistaken for historical Actuals.

*Actual Python backtest tables, accuracy metrics, and scenario sensitivity checks will be recorded here in Phase 8.*
