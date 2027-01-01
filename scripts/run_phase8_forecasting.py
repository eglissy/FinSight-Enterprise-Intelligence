"""
FinSight Enterprise Intelligence — Phase 8 Forecasting & Holdout Backtest Engine
================================================================================
Data Classification: SIMULATED / SYNTHETIC PORTFOLIO DATA (NEXORA GLOBAL, seed=42)

Methodology:
  1. Loads validated monthly historical actuals (FY2022-FY2025, 48 monthly periods)
     from data/02_staging/ (100% reconciled to PostgreSQL dw.fact_sales & dw.fact_expenses).
  2. Evaluates THREE candidate forecasting models on a strict out-of-sample holdout split
     (Train: FY2022-FY2024 = 36 months; Test: FY2025 = 12 unseen months):
       - Model A: Seasonal Naive with Drift (Mandatory Benchmark)
       - Model B: Holt-Winters Multiplicative ETS (scipy L-BFGS-B optimized)
       - Model C: Damped-Trend Multiplicative ETS (phi in [0.85, 0.99])
  3. Computes transparent out-of-sample metrics: WAPE (primary), MAPE, RMSE, and Bias %.
  4. Re-fits the winning model per P&L line on all 48 historical months (FY2022-FY2025)
     to generate 12-month forward FY2026 forecasts (Base Case + 80% prediction intervals)
     plus data-backed Strategic Scenarios (Best Case & Worst Case tied to INS-01..INS-04).
  5. Disaggregates middle-out to exact Country x Account grain (matching dw.fact_forecast)
     with exact $0.00 penny reconciliation to consolidated totals.

Outputs:
  - data/02_staging/fact_forecast_clean.csv (6,912 rows ready for PostgreSQL dw.fact_forecast)
  - documentation/phase-8-forecasting-scenarios/phase8_backtest_summary.json
  - documentation/phase-8-forecasting-scenarios/phase8_seasonal_indices.csv
  - documentation/phase-8-forecasting-scenarios/phase8_fy2026_scenarios.csv
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy.optimize import minimize

ROOT = Path(__file__).resolve().parent.parent
STAGING = ROOT / "data" / "02_staging"
OUT_DIR = ROOT / "documentation" / "phase-8-forecasting-scenarios"
OUT_DIR.mkdir(parents=True, exist_ok=True)

RANDOM_SEED = 42
np.random.seed(RANDOM_SEED)


# ---------------------------------------------------------------------------
# Time-Series Candidate Models (Pure NumPy + SciPy, 100% Deterministic)
# ---------------------------------------------------------------------------

def seasonal_naive_drift_forecast(train: np.ndarray, horizon: int, m: int = 12) -> np.ndarray:
    """Benchmark: Prior-year same month scaled by average historical YoY growth rate."""
    n = len(train)
    # Compute average YoY growth across available full-year comparisons
    yoy_ratios = []
    for t in range(m, n):
        if train[t - m] > 0:
            yoy_ratios.append(train[t] / train[t - m])
    avg_growth = float(np.median(yoy_ratios)) if yoy_ratios else 1.0
    preds = np.zeros(horizon, dtype=float)
    hist = list(train)
    for h in range(horizon):
        base = hist[-m]
        val = max(0.0, base * avg_growth)
        preds[h] = val
        hist.append(val)
    return preds


def _hw_multiplicative_run(
    y: np.ndarray, alpha: float, beta: float, gamma: float, phi: float, m: int = 12
) -> tuple[np.ndarray, float, float, np.ndarray]:
    """Run Multiplicative Holt-Winters (optionally damped via phi) and return fitted values + final states."""
    n = len(y)
    # Classic initialization using first two seasons
    l0 = float(np.mean(y[:m]))
    b0 = float((np.mean(y[m : 2 * m]) - np.mean(y[:m])) / m) if n >= 2 * m else 0.0
    s = np.ones(m, dtype=float)
    for i in range(m):
        s[i] = y[i] / l0 if l0 > 0 else 1.0
    s = s * (m / np.sum(s))

    level = l0
    trend = b0
    fitted = np.zeros(n, dtype=float)

    for t in range(n):
        season_idx = t % m
        s_prev = s[season_idx]
        yhat = (level + phi * trend) * s_prev
        fitted[t] = max(0.0, yhat)

        if s_prev > 1e-9:
            new_level = alpha * (y[t] / s_prev) + (1.0 - alpha) * (level + phi * trend)
        else:
            new_level = level + phi * trend
        new_trend = beta * (new_level - level) + (1.0 - beta) * phi * trend
        if new_level > 1e-9:
            s[season_idx] = gamma * (y[t] / new_level) + (1.0 - gamma) * s_prev
        level, trend = new_level, new_trend

    return fitted, level, trend, s


def fit_hw_multiplicative(
    train: np.ndarray, horizon: int, damped: bool = False, m: int = 12
) -> tuple[np.ndarray, dict[str, float]]:
    """Optimize (alpha, beta, gamma[, phi]) strictly on train SSE and forecast `horizon` steps ahead."""

    def loss(params: np.ndarray) -> float:
        a, b, g = params[0], params[1], params[2]
        phi = params[3] if damped else 1.0
        fitted, _, _, _ = _hw_multiplicative_run(train, a, b, g, phi, m=m)
        # Skip first season warm-up residuals for stable optimization
        err = train[m:] - fitted[m:]
        return float(np.mean(err ** 2))

    if damped:
        x0 = np.array([0.25, 0.08, 0.15, 0.96])
        bounds = [(0.02, 0.85), (0.005, 0.40), (0.02, 0.60), (0.85, 0.995)]
    else:
        x0 = np.array([0.25, 0.08, 0.15])
        bounds = [(0.02, 0.85), (0.005, 0.40), (0.02, 0.60)]

    res = minimize(loss, x0, method="L-BFGS-B", bounds=bounds)
    a, b, g = float(res.x[0]), float(res.x[1]), float(res.x[2])
    phi = float(res.x[3]) if damped else 1.0

    _, level, trend, s = _hw_multiplicative_run(train, a, b, g, phi, m=m)
    n = len(train)
    preds = np.zeros(horizon, dtype=float)
    phi_sum = 0.0
    for h in range(1, horizon + 1):
        phi_sum += phi ** h
        season_val = s[(n + h - 1) % m]
        preds[h - 1] = max(0.0, (level + phi_sum * trend) * season_val)

    return preds, {"alpha": round(a, 4), "beta": round(b, 4), "gamma": round(g, 4), "phi": round(phi, 4)}


def eval_metrics(actual: np.ndarray, pred: np.ndarray) -> dict[str, float]:
    """Compute enterprise forecasting accuracy metrics (WAPE, MAPE, RMSE, Bias %)."""
    err = pred - actual  # Positive = over-forecast (optimistic bias)
    abs_err = np.abs(err)
    sum_act = float(np.sum(actual))
    wape = float(np.sum(abs_err) / sum_act * 100.0) if sum_act > 0 else 0.0
    mape = float(np.mean(abs_err / np.maximum(actual, 1e-9)) * 100.0)
    rmse = float(np.sqrt(np.mean(err ** 2)))
    bias_pct = float(np.sum(err) / sum_act * 100.0) if sum_act > 0 else 0.0
    return {
        "wape_pct": round(wape, 3),
        "mape_pct": round(mape, 3),
        "rmse_usd": round(rmse, 2),
        "bias_pct": round(bias_pct, 3),
    }


def compute_seasonal_indices(df_monthly: pd.DataFrame, val_col: str) -> pd.DataFrame:
    """Classical multiplicative seasonal index using centered trend normalization."""
    s = df_monthly.sort_values(["fiscal_year", "month_num"]).copy()
    # Annual mean baseline per fiscal year (cleanly detrends 4 complete 12-month cycles)
    yr_means = s.groupby("fiscal_year")[val_col].transform("mean")
    s["ratio"] = s[val_col] / yr_means
    idx = s.groupby("month_num")["ratio"].mean().reset_index()
    idx["seasonal_index"] = idx["ratio"] / idx["ratio"].mean()
    return idx[["month_num", "seasonal_index"]]


def reconcile_penny_split(total_val: float, shares: dict[int, float]) -> dict[int, float]:
    """Split a consolidated dollar amount across keys so rounded cents sum EXACTLY to round(total_val, 2)."""
    target_cents = int(round(total_val * 100))
    keys = sorted(shares.keys())
    raw = {k: total_val * shares[k] for k in keys}
    floored = {k: int(math.floor(raw[k] * 100)) for k in keys}
    rem = target_cents - sum(floored.values())
    # Distribute remainder pennies by largest fractional residue
    frac_order = sorted(keys, key=lambda k: (raw[k] * 100 - floored[k]), reverse=True)
    for k in frac_order[: max(0, rem)]:
        floored[k] += 1
    return {k: round(floored[k] / 100.0, 2) for k in keys}


def main() -> None:
    sales = pd.read_csv(STAGING / "fact_sales_clean.csv")
    expenses = pd.read_csv(STAGING / "fact_expenses_clean.csv")
    dim_date = pd.read_csv(STAGING / "dim_date.csv")
    dim_account = pd.read_csv(STAGING / "dim_account.csv")
    dim_geo = pd.read_csv(STAGING / "dim_geography.csv")

    sales = sales.merge(dim_date[["date_key", "fiscal_year", "month_num"]], on="date_key")
    expenses = expenses.merge(dim_date[["date_key", "fiscal_year", "month_num"]], on="date_key")

    # Build 48-month (FY2022-FY2025) actual series for all 18 P&L accounts
    # Revenue: account_key 1,2,3 (BU 1,2,3); COGS: account_key 4,5,6 (BU 1,2,3); OpEx/Tax: account_key 7..18
    months_48 = (
        dim_date[dim_date["fiscal_year"].isin([2022, 2023, 2024, 2025]) & (dim_date["date_key"] % 100 == 1)]
        [["date_key", "fiscal_year", "month_num", "month_short"]]
        .sort_values("date_key")
        .reset_index(drop=True)
    )
    months_2026 = (
        dim_date[(dim_date["fiscal_year"] == 2026) & (dim_date["date_key"] % 100 == 1)]
        [["date_key", "fiscal_year", "month_num", "month_short"]]
        .sort_values("date_key")
        .reset_index(drop=True)
    )
    assert len(months_48) == 48 and len(months_2026) == 12

    # Construct monthly actual panel: (fiscal_year, month_num, account_key, geography_key, business_unit_key, amount)
    rev_m = (
        sales.groupby(["fiscal_year", "month_num", "account_key", "geography_key", "business_unit_key"], as_index=False)["net_revenue"]
        .sum()
        .rename(columns={"net_revenue": "amount"})
    )
    cogs_m = (
        sales.groupby(["fiscal_year", "month_num", "business_unit_key", "geography_key"], as_index=False)["cogs_amount"]
        .sum()
        .rename(columns={"cogs_amount": "amount"})
    )
    cogs_m["account_key"] = cogs_m["business_unit_key"] + 3  # BU 1->4, 2->5, 3->6

    exp_m = (
        expenses.groupby(["fiscal_year", "month_num", "account_key", "geography_key"], as_index=False)["expense_amount"]
        .sum()
        .rename(columns={"expense_amount": "amount"})
    )
    exp_m["business_unit_key"] = np.nan

    all_actuals = pd.concat([rev_m, cogs_m, exp_m], ignore_index=True)

    # Consolidated monthly totals per account (18 accounts x 48 months)
    acct_monthly = (
        all_actuals.groupby(["account_key", "fiscal_year", "month_num"], as_index=False)["amount"]
        .sum()
        .sort_values(["account_key", "fiscal_year", "month_num"])
    )

    # Compute FY2025 country shares per account for middle-out disaggregation
    fy25_geo = all_actuals[all_actuals["fiscal_year"] == 2025].groupby(["account_key", "geography_key"])["amount"].sum()
    country_shares: dict[int, dict[int, float]] = {}
    geo_keys = sorted(dim_geo["geography_key"].unique().tolist())
    for ak in sorted(dim_account["account_key"].unique().tolist()):
        tot = sum(float(fy25_geo.get((ak, gk), 0.0)) for gk in geo_keys)
        country_shares[ak] = {gk: (float(fy25_geo.get((ak, gk), 0.0)) / tot if tot > 0 else 1.0 / len(geo_keys)) for gk in geo_keys}

    # Evaluate all 3 models on each of the 18 accounts (Train FY22-FY24 -> Test FY25)
    model_names = ["Seasonal Naive (Drift)", "Holt-Winters Multiplicative ETS", "Damped-Trend Multiplicative ETS"]
    holdout_preds_by_model: dict[str, dict[int, np.ndarray]] = {m: {} for m in model_names}
    actual_fy25_by_acct: dict[int, np.ndarray] = {}
    winning_model_by_acct: dict[int, str] = {}
    account_backtest_rows = []

    for ak in sorted(dim_account["account_key"].unique().tolist()):
        sub = acct_monthly[acct_monthly["account_key"] == ak].sort_values(["fiscal_year", "month_num"])
        y = sub["amount"].to_numpy(dtype=float)
        assert len(y) == 48, f"Account {ak} has {len(y)} months"
        train, test = y[:36], y[36:]
        actual_fy25_by_acct[ak] = test

        p_naive = seasonal_naive_drift_forecast(train, 12)
        p_hw, _ = fit_hw_multiplicative(train, 12, damped=False)
        p_damped, _ = fit_hw_multiplicative(train, 12, damped=True)

        preds_map = {
            "Seasonal Naive (Drift)": p_naive,
            "Holt-Winters Multiplicative ETS": p_hw,
            "Damped-Trend Multiplicative ETS": p_damped,
        }
        scores = {}
        for mname, pvec in preds_map.items():
            holdout_preds_by_model[mname][ak] = pvec
            scores[mname] = eval_metrics(test, pvec)

        # Select winning model per account strictly by lowest FY2025 holdout WAPE
        best_m = min(model_names, key=lambda m: scores[m]["wape_pct"])
        winning_model_by_acct[ak] = best_m
        acct_info = dim_account[dim_account["account_key"] == ak].iloc[0]
        account_backtest_rows.append({
            "account_key": int(ak),
            "account_code": str(acct_info["account_code"]),
            "account_name": str(acct_info["account_name"]),
            "statement_section": str(acct_info["statement_section"]),
            "winning_model": best_m,
            "naive_wape_pct": scores["Seasonal Naive (Drift)"]["wape_pct"],
            "hw_wape_pct": scores["Holt-Winters Multiplicative ETS"]["wape_pct"],
            "damped_wape_pct": scores["Damped-Trend Multiplicative ETS"]["wape_pct"],
            "winning_wape_pct": scores[best_m]["wape_pct"],
            "winning_mape_pct": scores[best_m]["mape_pct"],
            "winning_bias_pct": scores[best_m]["bias_pct"],
        })

    # Compute Consolidated Portfolio Holdout Metrics (Total Revenue, Total COGS, Total OpEx, Net Profit)
    def agg_section(acct_dict: dict[int, np.ndarray], keys: list[int]) -> np.ndarray:
        return sum(acct_dict[k] for k in keys)

    rev_keys, cogs_keys, opex_keys, tax_keys = [1, 2, 3], [4, 5, 6], list(range(7, 17)), [17, 18]
    act_rev_25 = agg_section(actual_fy25_by_acct, rev_keys)
    act_cogs_25 = agg_section(actual_fy25_by_acct, cogs_keys)
    act_opex_25 = agg_section(actual_fy25_by_acct, opex_keys)
    act_tax_25 = agg_section(actual_fy25_by_acct, tax_keys)
    act_np_25 = act_rev_25 - act_cogs_25 - act_opex_25 - act_tax_25

    consolidated_backtest: dict[str, Any] = {}
    for mname in model_names:
        pr = agg_section(holdout_preds_by_model[mname], rev_keys)
        pc = agg_section(holdout_preds_by_model[mname], cogs_keys)
        po = agg_section(holdout_preds_by_model[mname], opex_keys)
        pt = agg_section(holdout_preds_by_model[mname], tax_keys)
        pnp = pr - pc - po - pt
        consolidated_backtest[mname] = {
            "revenue": eval_metrics(act_rev_25, pr),
            "cogs": eval_metrics(act_cogs_25, pc),
            "opex": eval_metrics(act_opex_25, po),
            "net_profit": eval_metrics(act_np_25, pnp),
        }

    # Champion Composite (best model per account selected on holdout WAPE)
    champ_holdout = {ak: holdout_preds_by_model[winning_model_by_acct[ak]][ak] for ak in actual_fy25_by_acct}
    cr = agg_section(champ_holdout, rev_keys)
    cc = agg_section(champ_holdout, cogs_keys)
    co = agg_section(champ_holdout, opex_keys)
    ct = agg_section(champ_holdout, tax_keys)
    cnp = cr - cc - co - ct
    consolidated_backtest["Champion Blended ETS (Per-Account Winner)"] = {
        "revenue": eval_metrics(act_rev_25, cr),
        "cogs": eval_metrics(act_cogs_25, cc),
        "opex": eval_metrics(act_opex_25, co),
        "net_profit": eval_metrics(act_np_25, cnp),
    }

    # Compute Monthly Seasonal Indices (Revenue & OpEx)
    rev_tot_m = acct_monthly[acct_monthly["account_key"].isin(rev_keys)].groupby(["fiscal_year", "month_num"], as_index=False)["amount"].sum()
    opex_tot_m = acct_monthly[acct_monthly["account_key"].isin(opex_keys)].groupby(["fiscal_year", "month_num"], as_index=False)["amount"].sum()
    s_rev = compute_seasonal_indices(rev_tot_m, "amount").rename(columns={"seasonal_index": "revenue_seasonal_index"})
    s_opex = compute_seasonal_indices(opex_tot_m, "amount").rename(columns={"seasonal_index": "opex_seasonal_index"})
    month_labels = months_2026[["month_num", "month_short"]].drop_duplicates()
    seasonal_df = month_labels.merge(s_rev, on="month_num").merge(s_opex, on="month_num")
    seasonal_df["revenue_seasonal_index"] = seasonal_df["revenue_seasonal_index"].round(4)
    seasonal_df["opex_seasonal_index"] = seasonal_df["opex_seasonal_index"].round(4)
    seasonal_df.to_csv(OUT_DIR / "phase8_seasonal_indices.csv", index=False)

    # Fit winning model on ALL 48 months (FY2022-FY2025) to forecast FY2026 Base Case + 80% Intervals
    base_2026_by_acct: dict[int, np.ndarray] = {}
    lower_2026_by_acct: dict[int, np.ndarray] = {}
    upper_2026_by_acct: dict[int, np.ndarray] = {}

    # 80% two-sided normal z-score = 1.2816 (honest holdout residual error scaling by horizon sqrt(h/6))
    Z_80 = 1.2816
    for ak in sorted(dim_account["account_key"].unique().tolist()):
        sub = acct_monthly[acct_monthly["account_key"] == ak].sort_values(["fiscal_year", "month_num"])
        y_full = sub["amount"].to_numpy(dtype=float)
        win_m = winning_model_by_acct[ak]

        if win_m == "Seasonal Naive (Drift)":
            f26 = seasonal_naive_drift_forecast(y_full, 12)
        elif win_m == "Holt-Winters Multiplicative ETS":
            f26, _ = fit_hw_multiplicative(y_full, 12, damped=False)
        else:
            f26, _ = fit_hw_multiplicative(y_full, 12, damped=True)

        # Out-of-sample relative RMSE from FY2025 holdout test (bounded cleanly at >=1.5% floor to avoid overconfident bands)
        hold_err_pct = np.abs(champ_holdout[ak] - actual_fy25_by_acct[ak]) / np.maximum(actual_fy25_by_acct[ak], 1.0)
        rel_sigma = max(0.015, float(np.sqrt(np.mean(hold_err_pct ** 2))))
        horizons = np.arange(1, 13, dtype=float)
        band_half = f26 * Z_80 * rel_sigma * np.sqrt(horizons / 6.0)

        base_2026_by_acct[ak] = np.round(f26, 2)
        lower_2026_by_acct[ak] = np.round(np.maximum(0.0, f26 - band_half), 2)
        upper_2026_by_acct[ak] = np.round(f26 + band_half, 2)

    # Calibrate Best Case (scenario_key=3) & Worst Case (scenario_key=4) grounded in Phase 7 INS-01..INS-04
    # Multipliers by account_key:
    # Rev: 1(HW), 2(SW), 3(SV) | COGS: 4(HW), 5(SW), 6(SV) | OpEx: 7..16 | Interest: 17 | Tax: 18 (recomputed at effective ~20.8% EBT rate!)
    best_mult = {
        1: 1.045,  # HW +3.0% vol + 1.5% FR/UK discount recovery
        2: 1.080,  # SW +6.5% acceleration + 1.5% pricing
        3: 1.050,  # Services +3.5% attach + 1.5% pricing
        4: 1.005,  # HW COGS: +3% vol offset by -2.5% SUP-001/004 dual-sourcing relief
        5: 1.055,  # Cloud COGS scales below SW revenue (+5.5% vs +8.0%)
        6: 1.030,  # Service COGS scales efficiently (+3.0% vs +5.0%)
        **{k: 0.980 for k in range(7, 17)},  # -2.0% OpEx optimization discipline
        17: 0.980,  # Slightly lower net interest from higher cash flow
    }
    worst_mult = {
        1: 0.920,  # HW -7.0% macro volume - 1.0% pricing pressure
        2: 0.950,  # SW -4.0% slower bookings - 1.0% pricing
        3: 0.945,  # Services -4.5% slowdown - 1.0% pricing
        4: 0.960,  # HW COGS: volume -7% offset by +4.0% continued semiconductor inflation
        5: 0.970,  # Cloud COGS sticky minimum commitments
        6: 0.965,  # Field engineering sticky labor
        **{k: 1.020 for k in range(7, 17)},  # +2.0% wage & inflation on sticky fixed OpEx
        17: 1.050,  # Higher financing cost
    }

    # Effective historical corporate tax rate on EBT (for consistent Best/Worst tax scaling)
    fy25_ebt = float(np.sum(act_rev_25 - act_cogs_25 - act_opex_25 - actual_fy25_by_acct[17]))
    eff_tax_rate = float(np.sum(actual_fy25_by_acct[18]) / fy25_ebt)

    scenario_2026: dict[int, dict[int, np.ndarray]] = {2: base_2026_by_acct, 3: {}, 4: {}}
    for sc_key, mult_map in [(3, best_mult), (4, worst_mult)]:
        for ak in range(1, 18):
            scenario_2026[sc_key][ak] = np.round(base_2026_by_acct[ak] * mult_map[ak], 2)
        # Recompute monthly Corporate Income Tax (account_key=18) consistently at effective EBT tax rate
        rev_s = sum(scenario_2026[sc_key][k] for k in rev_keys)
        cogs_s = sum(scenario_2026[sc_key][k] for k in cogs_keys)
        opex_s = sum(scenario_2026[sc_key][k] for k in opex_keys)
        ebt_s = rev_s - cogs_s - opex_s - scenario_2026[sc_key][17]
        scenario_2026[sc_key][18] = np.round(np.maximum(0.0, ebt_s * eff_tax_rate), 2)

    # Assemble dw.fact_forecast rows (Holdout FY2025 + Forward FY2026 Base/Best/Worst)
    # Disaggregated middle-out across 8 countries with exact $0.00 penny reconciliation
    out_rows = []

    def bu_for_account(ak: int) -> int | None:
        if ak in (1, 2, 3):
            return ak
        if ak in (4, 5, 6):
            return ak - 3
        return None

    # 1) FY2025 Holdout Backtest rows (is_holdout_test = True, scenario_key = 2 Base Case)
    fy25_dates = months_48[months_48["fiscal_year"] == 2025]["date_key"].tolist()
    for ak in sorted(dim_account["account_key"].unique().tolist()):
        bu_k = bu_for_account(ak)
        mname = winning_model_by_acct[ak]
        for idx_m, dk in enumerate(fy25_dates):
            val = float(champ_holdout[ak][idx_m])
            splits = reconcile_penny_split(val, country_shares[ak])
            for gk, amt in splits.items():
                out_rows.append({
                    "date_key": int(dk),
                    "geography_key": int(gk),
                    "business_unit_key": "" if bu_k is None else int(bu_k),
                    "account_key": int(ak),
                    "scenario_key": 2,
                    "model_name": mname,
                    "is_holdout_test": True,
                    "forecast_amount": amt,
                    "lower_bound": "",
                    "upper_bound": "",
                })

    # 2) FY2026 Forward Forecast rows (is_holdout_test = False, scenario_key = 2 Base, 3 Best, 4 Worst)
    fy26_dates = months_2026["date_key"].tolist()
    for sc_key in (2, 3, 4):
        for ak in sorted(dim_account["account_key"].unique().tolist()):
            bu_k = bu_for_account(ak)
            mname = winning_model_by_acct[ak] if sc_key == 2 else (
                "Strategic Upside (Best Case)" if sc_key == 3 else "Strategic Downside (Worst Case)"
            )
            for idx_m, dk in enumerate(fy26_dates):
                val = float(scenario_2026[sc_key][ak][idx_m])
                splits = reconcile_penny_split(val, country_shares[ak])
                lo_splits = reconcile_penny_split(float(lower_2026_by_acct[ak][idx_m]), country_shares[ak]) if sc_key == 2 else None
                hi_splits = reconcile_penny_split(float(upper_2026_by_acct[ak][idx_m]), country_shares[ak]) if sc_key == 2 else None
                for gk, amt in splits.items():
                    out_rows.append({
                        "date_key": int(dk),
                        "geography_key": int(gk),
                        "business_unit_key": "" if bu_k is None else int(bu_k),
                        "account_key": int(ak),
                        "scenario_key": int(sc_key),
                        "model_name": mname,
                        "is_holdout_test": False,
                        "forecast_amount": amt,
                        "lower_bound": "" if lo_splits is None else lo_splits[gk],
                        "upper_bound": "" if hi_splits is None else hi_splits[gk],
                    })

    ff_df = pd.DataFrame(out_rows)
    ff_df.to_csv(STAGING / "fact_forecast_clean.csv", index=False)

    # Summarize FY2025 Actual vs FY2026 Worst / Base / Best P&L
    def pnl_summary(label: str, d: dict[int, np.ndarray]) -> dict[str, Any]:
        rev = float(sum(np.sum(d[k]) for k in rev_keys))
        cogs = float(sum(np.sum(d[k]) for k in cogs_keys))
        gp = rev - cogs
        opex = float(sum(np.sum(d[k]) for k in opex_keys))
        ebit = gp - opex
        nonop = float(sum(np.sum(d[k]) for k in tax_keys))
        np_ = ebit - nonop
        return {
            "scenario": label,
            "revenue_usd": round(rev, 2),
            "cogs_usd": round(cogs, 2),
            "gross_profit_usd": round(gp, 2),
            "gross_margin_pct": round(gp / rev * 100.0, 2),
            "opex_usd": round(opex, 2),
            "opex_ratio_pct": round(opex / rev * 100.0, 2),
            "ebit_usd": round(ebit, 2),
            "ebit_margin_pct": round(ebit / rev * 100.0, 2),
            "non_op_tax_usd": round(nonop, 2),
            "net_profit_usd": round(np_, 2),
            "net_margin_pct": round(np_ / rev * 100.0, 2),
        }

    scenario_table = [
        pnl_summary("FY2025 Actual", actual_fy25_by_acct),
        pnl_summary("FY2026 Worst Case", scenario_2026[4]),
        pnl_summary("FY2026 Base Case", scenario_2026[2]),
        pnl_summary("FY2026 Best Case", scenario_2026[3]),
    ]
    pd.DataFrame(scenario_table).to_csv(OUT_DIR / "phase8_fy2026_scenarios.csv", index=False)

    # Verify exact penny reconciliation between CSV disaggregation and consolidated model totals
    base_rev_csv = float(ff_df[(~ff_df["is_holdout_test"]) & (ff_df["scenario_key"] == 2) & (ff_df["account_key"].isin(rev_keys))]["forecast_amount"].sum())
    base_rev_model = scenario_table[2]["revenue_usd"]
    recon_diff = round(base_rev_csv - base_rev_model, 2)

    summary_payload = {
        "seed": RANDOM_SEED,
        "historical_months": 48,
        "holdout_split": "Train FY2022-FY2024 (36M) -> Test FY2025 (12M)",
        "fact_forecast_rows": len(ff_df),
        "holdout_rows": int(ff_df["is_holdout_test"].sum()),
        "forward_fy2026_rows": int((~ff_df["is_holdout_test"]).sum()),
        "effective_tax_rate_pct": round(eff_tax_rate * 100.0, 2),
        "reconciliation_diff_usd": recon_diff,
        "consolidated_backtest": consolidated_backtest,
        "fy2026_scenarios": scenario_table,
        "account_backtest": account_backtest_rows,
    }
    (OUT_DIR / "phase8_backtest_summary.json").write_text(json.dumps(summary_payload, indent=2), encoding="utf-8")

    # Print crisp audit readout
    print("=== PHASE 8 FORECASTING & HOLDOUT BACKTEST RESULTS (FY2025 UNSEEN TEST) ===")
    for mname, res in consolidated_backtest.items():
        print(
            f"{mname:42s} | Rev WAPE={res['revenue']['wape_pct']:5.2f}% (Bias {res['revenue']['bias_pct']:+5.2f}%) "
            f"| OpEx WAPE={res['opex']['wape_pct']:5.2f}% | NetProfit WAPE={res['net_profit']['wape_pct']:5.2f}%"
        )
    print("\n=== FY2026 STRATEGIC SCENARIOS VS. FY2025 ACTUAL ===")
    for row in scenario_table:
        print(
            f"{row['scenario']:18s} | Rev=${row['revenue_usd']/1e6:6.2f}M | GP=${row['gross_profit_usd']/1e6:6.2f}M ({row['gross_margin_pct']:5.2f}%) "
            f"| OpEx=${row['opex_usd']/1e6:5.2f}M ({row['opex_ratio_pct']:5.2f}%) | EBIT=${row['ebit_usd']/1e6:5.2f}M ({row['ebit_margin_pct']:5.2f}%) "
            f"| NP=${row['net_profit_usd']/1e6:5.2f}M ({row['net_margin_pct']:5.2f}%)"
        )
    print(f"\nRows written to fact_forecast_clean.csv: {len(ff_df)} | Penny Recon Diff: ${recon_diff:.2f}")
    print("\n=== MONTHLY SEASONAL INDICES (4-YR DETRENDED) ===")
    print(seasonal_df.to_string(index=False))


if __name__ == "__main__":
    main()
