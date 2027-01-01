-- ============================================================================
-- FinSight Enterprise Intelligence — NEXORA GLOBAL Data Warehouse
-- Script 04: Fact Tables DDL, Constraints, Indexes & Load (dw.fact_*)
-- ============================================================================
-- DATA CLASSIFICATION: SIMULATED / SYNTHETIC PORTFOLIO DATA (seed=42)
-- Strict grain declarations, FK enforcement, CHECK constraints, exact NUMERIC(18,2).
-- ============================================================================

-- 1. FactSales — Grain: 1 row per completed sales order line item per transaction date
CREATE TABLE dw.fact_sales (
    sales_key         BIGINT        PRIMARY KEY,
    order_id          VARCHAR(25)   NOT NULL,
    order_line_num    INTEGER       NOT NULL CHECK (order_line_num > 0),
    date_key          INTEGER       NOT NULL REFERENCES dw.dim_date(date_key),
    customer_key      INTEGER       NOT NULL REFERENCES dw.dim_customer(customer_key),
    product_key       INTEGER       NOT NULL REFERENCES dw.dim_product(product_key),
    business_unit_key INTEGER       NOT NULL REFERENCES dw.dim_business_unit(business_unit_key),
    supplier_key      INTEGER       NOT NULL REFERENCES dw.dim_supplier(supplier_key),
    geography_key     INTEGER       NOT NULL REFERENCES dw.dim_geography(geography_key),
    account_key       INTEGER       NOT NULL REFERENCES dw.dim_account(account_key),
    order_channel     VARCHAR(40)   NOT NULL,
    quantity          INTEGER       NOT NULL CHECK (quantity > 0),
    unit_price        NUMERIC(18,2) NOT NULL CHECK (unit_price >= 0),
    gross_sales       NUMERIC(18,2) NOT NULL CHECK (gross_sales >= 0),
    discount_rate     NUMERIC(6,4)  NOT NULL CHECK (discount_rate BETWEEN 0 AND 1),
    discount_amount   NUMERIC(18,2) NOT NULL CHECK (discount_amount >= 0),
    net_revenue       NUMERIC(18,2) NOT NULL CHECK (net_revenue = gross_sales - discount_amount),
    unit_cost         NUMERIC(18,2) NOT NULL CHECK (unit_cost >= 0),
    cogs_amount       NUMERIC(18,2) NOT NULL CHECK (cogs_amount >= 0),
    CONSTRAINT uq_fact_sales_order_line UNIQUE (order_id, order_line_num)
);

COMMENT ON TABLE dw.fact_sales IS
    'Grain: 1 row per completed sales order line item per date. Positive-magnitude USD storage. SIMULATED PORTFOLIO DATA.';

-- 2. FactExpenses — Grain: 1 row per month x country x department x P&L expense account
CREATE TABLE dw.fact_expenses (
    expense_key    BIGINT        PRIMARY KEY,
    date_key       INTEGER       NOT NULL REFERENCES dw.dim_date(date_key),
    geography_key  INTEGER       NOT NULL REFERENCES dw.dim_geography(geography_key),
    department_key INTEGER       NOT NULL REFERENCES dw.dim_department(department_key),
    account_key    INTEGER       NOT NULL REFERENCES dw.dim_account(account_key),
    expense_amount NUMERIC(18,2) NOT NULL CHECK (expense_amount >= 0),
    CONSTRAINT uq_fact_expenses_grain UNIQUE (date_key, geography_key, department_key, account_key)
);

COMMENT ON TABLE dw.fact_expenses IS
    'Grain: 1 row per Month-Start date x Country x Department x Expense/Tax Account. Positive-magnitude USD storage. SIMULATED PORTFOLIO DATA.';

-- 3. FactBudget — Grain: 1 row per month x country x BU/department x P&L account
CREATE TABLE dw.fact_budget (
    budget_key        BIGINT        PRIMARY KEY,
    date_key          INTEGER       NOT NULL REFERENCES dw.dim_date(date_key),
    geography_key     INTEGER       NOT NULL REFERENCES dw.dim_geography(geography_key),
    business_unit_key INTEGER       NULL REFERENCES dw.dim_business_unit(business_unit_key),
    department_key    INTEGER       NULL REFERENCES dw.dim_department(department_key),
    account_key       INTEGER       NOT NULL REFERENCES dw.dim_account(account_key),
    budget_version    VARCHAR(40)   NOT NULL,
    budget_amount     NUMERIC(18,2) NOT NULL CHECK (budget_amount >= 0),
    CONSTRAINT chk_fact_budget_owner CHECK (business_unit_key IS NOT NULL OR department_key IS NOT NULL)
);

COMMENT ON TABLE dw.fact_budget IS
    'Grain: 1 row per Month-Start date x Country x BU (Rev/COGS) or Department (OpEx/Tax) x Account. Independent Annual Plan. SIMULATED PORTFOLIO DATA.';

-- 4. FactForecast (Schema-Ready Shell — Populated in Phase 8 Forecasting & Scenarios)
CREATE TABLE dw.fact_forecast (
    forecast_key      BIGINT        GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    date_key          INTEGER       NOT NULL REFERENCES dw.dim_date(date_key),
    geography_key     INTEGER       NULL REFERENCES dw.dim_geography(geography_key),
    business_unit_key INTEGER       NULL REFERENCES dw.dim_business_unit(business_unit_key),
    account_key       INTEGER       NOT NULL REFERENCES dw.dim_account(account_key),
    scenario_key      INTEGER       NOT NULL REFERENCES dw.dim_scenario(scenario_key),
    model_name        VARCHAR(60)   NOT NULL,
    is_holdout_test   BOOLEAN       NOT NULL DEFAULT FALSE,
    forecast_amount   NUMERIC(18,2) NOT NULL,
    lower_bound       NUMERIC(18,2) NULL,
    upper_bound       NUMERIC(18,2) NULL
);

COMMENT ON TABLE dw.fact_forecast IS
    'Phase 8 Forecast & Scenario Table: Stores holdout backtest predictions and 12-month forward FY2026 forecasts. SIMULATED PORTFOLIO DATA.';

-- ============================================================================
-- Load Facts from Validated Staging Layer
-- ============================================================================

INSERT INTO dw.fact_sales (
    sales_key, order_id, order_line_num, date_key, customer_key, product_key,
    business_unit_key, supplier_key, geography_key, account_key, order_channel,
    quantity, unit_price, gross_sales, discount_rate, discount_amount,
    net_revenue, unit_cost, cogs_amount
)
SELECT
    sales_key, order_id, order_line_num, date_key, customer_key, product_key,
    business_unit_key, supplier_key, geography_key, account_key, order_channel,
    quantity, unit_price, gross_sales, discount_rate, discount_amount,
    net_revenue, unit_cost, cogs_amount
FROM staging.fact_sales
ORDER BY sales_key;

INSERT INTO dw.fact_expenses (
    expense_key, date_key, geography_key, department_key, account_key, expense_amount
)
SELECT
    expense_key, date_key, geography_key, department_key, account_key, expense_amount
FROM staging.fact_expenses
ORDER BY expense_key;

INSERT INTO dw.fact_budget (
    budget_key, date_key, geography_key, business_unit_key, department_key,
    account_key, budget_version, budget_amount
)
SELECT
    budget_key, date_key, geography_key, business_unit_key, department_key,
    account_key, budget_version, budget_amount
FROM staging.fact_budget
ORDER BY budget_key;

-- ============================================================================
-- Performance Indexes on Foreign Keys & Analytical Filter Columns
-- ============================================================================

CREATE INDEX idx_fact_sales_date_key     ON dw.fact_sales(date_key);
CREATE INDEX idx_fact_sales_customer_key ON dw.fact_sales(customer_key);
CREATE INDEX idx_fact_sales_product_key  ON dw.fact_sales(product_key);
CREATE INDEX idx_fact_sales_bu_key       ON dw.fact_sales(business_unit_key);
CREATE INDEX idx_fact_sales_supplier_key ON dw.fact_sales(supplier_key);
CREATE INDEX idx_fact_sales_geo_key      ON dw.fact_sales(geography_key);
CREATE INDEX idx_fact_sales_account_key  ON dw.fact_sales(account_key);

CREATE INDEX idx_fact_expenses_date_key  ON dw.fact_expenses(date_key);
CREATE INDEX idx_fact_expenses_dept_key  ON dw.fact_expenses(department_key);
CREATE INDEX idx_fact_expenses_geo_key   ON dw.fact_expenses(geography_key);
CREATE INDEX idx_fact_expenses_acct_key  ON dw.fact_expenses(account_key);

CREATE INDEX idx_fact_budget_date_key    ON dw.fact_budget(date_key);
CREATE INDEX idx_fact_budget_geo_key     ON dw.fact_budget(geography_key);
CREATE INDEX idx_fact_budget_bu_key      ON dw.fact_budget(business_unit_key);
CREATE INDEX idx_fact_budget_dept_key    ON dw.fact_budget(department_key);
CREATE INDEX idx_fact_budget_acct_key    ON dw.fact_budget(account_key);

ANALYZE dw.fact_sales;
ANALYZE dw.fact_expenses;
ANALYZE dw.fact_budget;
