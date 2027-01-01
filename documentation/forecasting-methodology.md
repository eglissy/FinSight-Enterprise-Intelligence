# Financial Forecasting & Strategic Scenario Methodology — FinSight Enterprise Intelligence

**Status**: Phase 8 Validated & Reproducible (`seed=42`, `6,912` rows in `fact_forecast_clean.csv`, `$0.00` penny reconciliation)  
**Last Updated**: 2027-01-01  
**Executable Pipeline**: [scripts/run_phase8_forecasting.py](../scripts/run_phase8_forecasting.py) · [sql/07_load_fact_forecast.sql](../sql/07_load_fact_forecast.sql) · [sql/07b_promote_forecast.sql](../sql/07b_promote_forecast.sql)  
**Backtest & Scenario Evidence**: [phase8_backtest_summary.json](./phase-8-forecasting-scenarios/phase8_backtest_summary.json) · [phase8_seasonal_indices.csv](./phase-8-forecasting-scenarios/phase8_seasonal_indices.csv) · [phase8_fy2026_scenarios.csv](./phase-8-forecasting-scenarios/phase8_fy2026_scenarios.csv)

> **Data & Methodological Disclosure**: All historical actuals (`FY2022–FY2025`) and forward projections (`FY2026`) pertain to **NEXORA GLOBAL** (*Simulated / Synthetic Portfolio Data, Benchmark-Calibrated, `seed=42`*). Forward forecasts and simulated strategic scenarios are visually separated from historical actuals throughout FinSight and are never presented as guaranteed future results.

---

## 1. Forecasting Horizon & Explicit 48-Month Data Limitations

- **Historical Window**: 48 consecutive monthly periods (`Jan 2022 – Dec 2025`, 4 full fiscal cycles).
- **Forward Horizon**: 12 monthly periods (`Jan 2026 – Dec 2026`, `FY2026`).
- **Documented Limitations of 48 Monthly Observations**:
  1. **Limited Cycle Coverage**: Four annual cycles provide reliable estimation of strong calendar seasonality (e.g., December Q4 procurement surges) but cannot capture multi-year macroeconomic recessions or industrial capex super-cycles.
  2. **Structural Break Sensitivity**: The Post-Jul 2024 supplier COGS shock (`INS-02`: `SUP-001` `-698 bps`, `SUP-004` `-696 bps`) occurred only 18 months before the forecast origin; purely smooth statistical models adapt gradually rather than anticipating future discrete shocks.
  3. **Model Parsimony Required**: Complex deep-learning or high-order SARIMA models overfit 36-month training splits. Therefore, FinSight strictly evaluates parsimonious classical exponential smoothing models against a transparent **Seasonal Naive (Drift)** benchmark.

---

## 2. Strict Out-of-Sample Holdout Backtesting (`FY2022–FY2024` → `FY2025`)

To prevent data leakage, all model parameters (`alpha`, `beta`, `gamma`, `phi`) were optimized **exclusively on the 36-month training window (`FY2022–FY2024`)** via `scipy.optimize.minimize` (L-BFGS-B minimizing post-warmup SSE) and evaluated strictly on **12 unseen holdout months (`FY2025`)** across all 18 P&L accounts.

### Consolidated FY2025 Unseen Holdout Accuracy Comparison (`BQ-16`)

| Candidate Model | Revenue WAPE | Revenue Bias % | OpEx WAPE | Net Profit WAPE | Assessment |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Seasonal Naive (Drift)** *(Mandatory Benchmark)* | `2.76%` | `-1.17%` | `1.85%` | `8.29%` | Strong top-line benchmark; weaker bottom-line profit accuracy. |
| **Holt-Winters Multiplicative ETS** | `3.05%` | `-2.57%` | `1.82%` | `7.18%` | Beats benchmark on OpEx & Net Profit (`-111 bps` error reduction). |
| **Damped-Trend Multiplicative ETS (`φ ∈ [0.85, 0.995]`)** | `3.71%` | `-3.50%` | `2.49%` | `8.08%` | Over-damps sustained `+10%` organic growth (pessimistic bias). |
| **Champion Blended ETS (Per-Account Holdout Winner)** ★ | **`2.53%`** | **`-1.68%`** | **`1.59%`** | **`6.81%`** | **Selected**: Lowest WAPE across Revenue, OpEx, and Net Profit (`-148 bps` Net Profit WAPE improvement vs. benchmark). |

- **Primary Metric (`WAPE`)**: $\text{WAPE} = \frac{\sum |F_t - A_t|}{\sum A_t}$. Chosen over unweighted MAPE because enterprise revenue varies `+56%` between January (`0.841×`) and December (`1.313×`); WAPE weights high-volume peak months proportionally to their financial materiality.
- **Forecast Bias**: $\text{Bias \%} = \frac{\sum (F_t - A_t)}{\sum A_t}$. The Champion model shows a mild **`-1.68%` conservative (under-forecast)** bias on FY2025 Revenue, primarily because `4100 Enterprise Software & Cloud` accelerated faster in FY2025 (`+6.8%` vs. budget) than linear trend extrapolation predicted.
- **Prediction Intervals (`80%` Bounds)**: Computed from honest out-of-sample FY2025 holdout relative RMSE (`floor = 1.5%`) scaled by horizon $\sqrt{h/6}$ for $h = 1..12$ months ahead ($z_{0.90} = 1.2816$).

---

## 3. Seasonality Decomposition (`BQ-15`)

4-year detrended multiplicative seasonal indices (`1.000 = annual monthly average`):

| Month | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Revenue Index** | `0.841` | `0.863` | `0.966` | `0.944` | `0.982` | **`1.060`** | `0.918` | `0.921` | `1.029` | `1.048` | `1.115` | **`1.313`** |
| **OpEx Index** | `0.927` | `0.942` | `0.983` | `0.973` | `0.988` | `1.021` | `0.969` | `0.959` | `1.015` | `1.035` | `1.062` | **`1.125`** |

- **Commercial Implication**: December revenue peaks **`+31.3%`** above average while OpEx rises only **`+12.5%`**, making Q4 (`Oct–Dec`) NEXORA GLOBAL's highest-margin quarter and Q1 (`Jan–Feb`, `0.841×–0.863×`) the working-capital trough.

---

## 4. Middle-Out Disaggregation & Warehouse Persistence (`dw.fact_forecast`)

- Each of the 18 account-level Champion forecasts is disaggregated middle-out across all 8 countries using trailing FY2025 country shares with largest-remainder penny reconciliation (`$0.00` discrepancy between country-grain rows and consolidated model totals).
- **Row Count**: `6,912` rows (`1,728` FY2025 holdout backtest rows with `is_holdout_test = TRUE` + `5,184` FY2026 forward rows across `Base Case`, `Best Case`, and `Worst Case`).

---

## 5. Strategic Scenario Framework & What-If Sensitivity (`BQ-17` to `BQ-19`)

### 5.1 FY2026 Best / Base / Worst P&L Comparison (Tied to Phase 7 Findings `INS-01`–`INS-04`)

| Scenario | FY2026 Revenue | Gross Profit (GM %) | OpEx (% Rev) | EBIT (Margin %) | Net Profit (Margin %) | Key Business Assumptions |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| *FY2025 Actual (Ref)* | *`$243.84M`* | *`$118.03M` (`48.40%`)* | *`$66.11M` (`27.11%`)* | *`$51.91M` (`21.29%`)* | *`$39.49M` (`16.20%`)* | *Audited FY2025 baseline (`20.76%` eff. tax rate)* |
| **FY2026 Worst Case** | `$248.50M` (`+1.9%`) | `$119.61M` (`48.13%`) | `$72.48M` (`29.17%`) | `$47.13M` (`18.97%`) | **`$35.44M` (`14.26%`)** | Macro contraction (`-5.5%` vol, `-1%` price), `+4%` HW COGS inflation (`SUP-001/004`), `+2%` sticky OpEx inflation |
| **FY2026 Base Case** | `$265.78M` (`+9.0%`) | `$131.91M` (`49.63%`) | `$71.05M` (`26.73%`) | `$60.86M` (`22.90%`) | **`$47.24M` (`17.77%`)** | Champion ETS trajectory: continued Software mix expansion & `-38 bps` OpEx leverage |
| **FY2026 Best Case** | `$280.90M` (`+15.2%`) | `$144.49M` (`51.44%`) | `$69.63M` (`24.79%`) | `$74.86M` (`26.65%`) | **`$57.54M` (`20.48%`)** | `+6.5%` SW accel, `+1.5%` FR/UK discount recovery (`INS-03`), `-2.5%` HW COGS dual-sourcing (`INS-02`), `-2%` OpEx discipline |

### 5.2 Executive Lever Sensitivity — Tornado Ranking (`BQ-19`, FY2026 Base Case, `20.76%` Effective Tax Rate)

| Rank | Strategic Financial Lever (`1%` Improvement) | Pre-Tax EBIT Impact | After-Tax Net Profit Impact | Relative Power vs. OpEx |
| :---: | :--- | :---: | :---: | :---: |
| **#1** | **`+1%` Realized Pricing / Discount Recovery** | `+$2.66M` | **`+$2.11M`** | **`3.77×`** |
| **#2** | **`-1%` COGS / Supplier Unit Cost Reduction** | `+$1.34M` | **`+$1.06M`** | **`1.89×`** |
| **#3** | **`+1%` Sales Volume Growth (at Base GM%)** | `+$1.32M` | **`+$1.05M`** | **`1.88×`** |
| **#4** | **`-1%` Operating Expense Optimization** | `+$0.71M` | **`+$0.56M`** | **`1.00×`** |

- **Strategic Takeaway**: Fixing France (`10.5%`) & UK (`9.3%`) discounting (`+1%` realized price → `+$2.11M` Net Profit) generates **2× the bottom-line profit of `+1%` unit volume** and **nearly 4× the profit of `-1%` OpEx cuts**. Power BI Module 5 exposes all four levers interactively via DAX `GENERATESERIES` What-If Parameter sliders!
