-- ============================================================================
-- FinSight Enterprise Intelligence — Phase 8 Forecast & Scenario SQL Layer
-- ============================================================================
-- Data Classification: SIMULATED / SYNTHETIC PORTFOLIO DATA (NEXORA GLOBAL, seed=42)
-- Loads 6,912 validated rows (FY2025 Holdout Backtest + FY2026 Best/Base/Worst)
-- into dw.fact_forecast and exposes analytical mart views for Power BI & SQL QA.
-- ============================================================================

DROP TABLE IF EXISTS staging.fact_forecast CASCADE;

CREATE TABLE staging.fact_forecast (
    date_key          INTEGER,
    geography_key     INTEGER,
    business_unit_key INTEGER,
    account_key       INTEGER,
    scenario_key      INTEGER,
    model_name        VARCHAR(60),
    is_holdout_test   BOOLEAN,
    forecast_amount   NUMERIC(18,2),
    lower_bound       NUMERIC(18,2),
    upper_bound       NUMERIC(18,2)
);

-- NOTE: Bulk-load staging.fact_forecast via \copy in load_phase8_forecast_postgres.ps1
-- before running the promotion block below (or run via sql/07b_promote_forecast.sql).
