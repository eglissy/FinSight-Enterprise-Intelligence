-- ============================================================================
-- FinSight Enterprise Intelligence — Phase 8 Forecast Promotion, Marts & QA
-- ============================================================================

TRUNCATE TABLE dw.fact_forecast RESTART IDENTITY;

INSERT INTO dw.fact_forecast (
    date_key, geography_key, business_unit_key, account_key, scenario_key,
    model_name, is_holdout_test, forecast_amount, lower_bound, upper_bound
)
SELECT
    date_key, geography_key, business_unit_key, account_key, scenario_key,
    model_name, is_holdout_test, forecast_amount, lower_bound, upper_bound
FROM staging.fact_forecast
ORDER BY is_holdout_test DESC, scenario_key, date_key, account_key, geography_key;

CREATE INDEX IF NOT EXISTS idx_fact_forecast_date_key     ON dw.fact_forecast(date_key);
CREATE INDEX IF NOT EXISTS idx_fact_forecast_geo_key      ON dw.fact_forecast(geography_key);
CREATE INDEX IF NOT EXISTS idx_fact_forecast_bu_key       ON dw.fact_forecast(business_unit_key);
CREATE INDEX IF NOT EXISTS idx_fact_forecast_acct_key     ON dw.fact_forecast(account_key);
CREATE INDEX IF NOT EXISTS idx_fact_forecast_scenario_key ON dw.fact_forecast(scenario_key);

ANALYZE dw.fact_forecast;

-- Analytical Mart View 1: FY2025 Holdout Backtest vs. Actuals (Monthly P&L)
CREATE OR REPLACE VIEW mart.vw_forecast_holdout_backtest AS
WITH act_rev AS (
    SELECT d.fiscal_year, d.month_num, d.month_short,
           SUM(fs.net_revenue) AS actual_revenue,
           SUM(fs.cogs_amount) AS actual_cogs
    FROM dw.fact_sales fs
    JOIN dw.dim_date d ON d.date_key = fs.date_key
    WHERE d.fiscal_year = 2025
    GROUP BY d.fiscal_year, d.month_num, d.month_short
),
act_exp AS (
    SELECT d.fiscal_year, d.month_num,
           SUM(CASE WHEN a.statement_section = 'Operating Expenses' THEN fe.expense_amount ELSE 0 END) AS actual_opex,
           SUM(CASE WHEN a.statement_section = 'Non-Operating & Tax' THEN fe.expense_amount ELSE 0 END) AS actual_nonop_tax
    FROM dw.fact_expenses fe
    JOIN dw.dim_date d ON d.date_key = fe.date_key
    JOIN dw.dim_account a ON a.account_key = fe.account_key
    WHERE d.fiscal_year = 2025
    GROUP BY d.fiscal_year, d.month_num
),
fc_hold AS (
    SELECT d.fiscal_year, d.month_num,
           SUM(CASE WHEN a.statement_section = 'Revenue' THEN ff.forecast_amount ELSE 0 END) AS forecast_revenue,
           SUM(CASE WHEN a.statement_section = 'COGS' THEN ff.forecast_amount ELSE 0 END) AS forecast_cogs,
           SUM(CASE WHEN a.statement_section = 'Operating Expenses' THEN ff.forecast_amount ELSE 0 END) AS forecast_opex,
           SUM(CASE WHEN a.statement_section = 'Non-Operating & Tax' THEN ff.forecast_amount ELSE 0 END) AS forecast_nonop_tax
    FROM dw.fact_forecast ff
    JOIN dw.dim_date d ON d.date_key = ff.date_key
    JOIN dw.dim_account a ON a.account_key = ff.account_key
    WHERE ff.is_holdout_test = TRUE
    GROUP BY d.fiscal_year, d.month_num
)
SELECT
    r.fiscal_year,
    r.month_num,
    r.month_short,
    r.actual_revenue,
    f.forecast_revenue,
    ROUND(f.forecast_revenue - r.actual_revenue, 2) AS rev_error_usd,
    ROUND(ABS(f.forecast_revenue - r.actual_revenue) / NULLIF(r.actual_revenue, 0) * 100.0, 2) AS rev_ape_pct,
    e.actual_opex,
    f.forecast_opex,
    ROUND((r.actual_revenue - r.actual_cogs - e.actual_opex - e.actual_nonop_tax), 2) AS actual_net_profit,
    ROUND((f.forecast_revenue - f.forecast_cogs - f.forecast_opex - f.forecast_nonop_tax), 2) AS forecast_net_profit
FROM act_rev r
JOIN act_exp e ON e.fiscal_year = r.fiscal_year AND e.month_num = r.month_num
JOIN fc_hold f ON f.fiscal_year = r.fiscal_year AND f.month_num = r.month_num
ORDER BY r.month_num;

-- Analytical Mart View 2: FY2026 Strategic Scenarios P&L Summary (Best / Base / Worst)
CREATE OR REPLACE VIEW mart.vw_strategic_scenarios_fy2026 AS
SELECT
    s.scenario_key,
    s.scenario_name,
    SUM(CASE WHEN a.statement_section = 'Revenue' THEN ff.forecast_amount ELSE 0 END) AS revenue_usd,
    SUM(CASE WHEN a.statement_section = 'COGS' THEN ff.forecast_amount ELSE 0 END) AS cogs_usd,
    SUM(CASE WHEN a.statement_section = 'Revenue' THEN ff.forecast_amount ELSE 0 END)
      - SUM(CASE WHEN a.statement_section = 'COGS' THEN ff.forecast_amount ELSE 0 END) AS gross_profit_usd,
    SUM(CASE WHEN a.statement_section = 'Operating Expenses' THEN ff.forecast_amount ELSE 0 END) AS opex_usd,
    SUM(CASE WHEN a.statement_section = 'Revenue' THEN ff.forecast_amount ELSE 0 END)
      - SUM(CASE WHEN a.statement_section = 'COGS' THEN ff.forecast_amount ELSE 0 END)
      - SUM(CASE WHEN a.statement_section = 'Operating Expenses' THEN ff.forecast_amount ELSE 0 END) AS ebit_usd,
    SUM(CASE WHEN a.statement_section = 'Non-Operating & Tax' THEN ff.forecast_amount ELSE 0 END) AS nonop_tax_usd,
    SUM(CASE WHEN a.statement_section = 'Revenue' THEN ff.forecast_amount ELSE 0 END)
      - SUM(CASE WHEN a.statement_section = 'COGS' THEN ff.forecast_amount ELSE 0 END)
      - SUM(CASE WHEN a.statement_section = 'Operating Expenses' THEN ff.forecast_amount ELSE 0 END)
      - SUM(CASE WHEN a.statement_section = 'Non-Operating & Tax' THEN ff.forecast_amount ELSE 0 END) AS net_profit_usd
FROM dw.fact_forecast ff
JOIN dw.dim_scenario s ON s.scenario_key = ff.scenario_key
JOIN dw.dim_account a ON a.account_key = ff.account_key
WHERE ff.is_holdout_test = FALSE
GROUP BY s.scenario_key, s.scenario_name
ORDER BY s.scenario_key;

-- Phase 8 SQL Reconciliation Verification (4 Gates)
SELECT
    'P8-01 Row Count (Expected 6,912)' AS check_name,
    COUNT(*)::NUMERIC AS actual_value,
    6912::NUMERIC AS expected_value,
    CASE WHEN COUNT(*) = 6912 THEN 'PASS' ELSE 'FAIL' END AS status
FROM dw.fact_forecast
UNION ALL
SELECT
    'P8-02 Base Case FY2026 Revenue Tie-Out',
    ROUND(revenue_usd, 2),
    265783073.50,
    CASE WHEN ABS(revenue_usd - 265783073.50) < 0.01 THEN 'PASS' ELSE 'FAIL' END
FROM mart.vw_strategic_scenarios_fy2026 WHERE scenario_key = 2
UNION ALL
SELECT
    'P8-03 Best Case FY2026 Net Profit Tie-Out',
    ROUND(net_profit_usd, 2),
    57535214.79,
    CASE WHEN ABS(net_profit_usd - 57535214.79) < 0.01 THEN 'PASS' ELSE 'FAIL' END
FROM mart.vw_strategic_scenarios_fy2026 WHERE scenario_key = 3
UNION ALL
SELECT
    'P8-04 Holdout Backtest Months Covered (Expected 12)',
    COUNT(*)::NUMERIC,
    12::NUMERIC,
    CASE WHEN COUNT(*) = 12 THEN 'PASS' ELSE 'FAIL' END
FROM mart.vw_forecast_holdout_backtest;
