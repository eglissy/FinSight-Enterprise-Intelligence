-- ============================================================================
-- FinSight Enterprise Intelligence — NEXORA GLOBAL Data Warehouse
-- Script 03: Dimensional Tables DDL & Load (dw.dim_*)
-- ============================================================================
-- DATA CLASSIFICATION: SIMULATED / SYNTHETIC PORTFOLIO DATA (seed=42)
-- Conformed Kimball Dimensions supporting pure 1:* Star Schema relationships.
-- ============================================================================

DROP TABLE IF EXISTS dw.fact_forecast CASCADE;
DROP TABLE IF EXISTS dw.fact_budget CASCADE;
DROP TABLE IF EXISTS dw.fact_expenses CASCADE;
DROP TABLE IF EXISTS dw.fact_sales CASCADE;
DROP TABLE IF EXISTS dw.dim_customer CASCADE;
DROP TABLE IF EXISTS dw.dim_product CASCADE;
DROP TABLE IF EXISTS dw.dim_supplier CASCADE;
DROP TABLE IF EXISTS dw.dim_scenario CASCADE;
DROP TABLE IF EXISTS dw.dim_account CASCADE;
DROP TABLE IF EXISTS dw.dim_department CASCADE;
DROP TABLE IF EXISTS dw.dim_business_unit CASCADE;
DROP TABLE IF EXISTS dw.dim_geography CASCADE;
DROP TABLE IF EXISTS dw.dim_date CASCADE;

-- 1. DimDate (Contiguous 5-Year Calendar: FY2022–FY2026)
CREATE TABLE dw.dim_date (
    date_key        INTEGER      PRIMARY KEY,
    full_date       DATE         NOT NULL UNIQUE,
    fiscal_year     INTEGER      NOT NULL,
    fiscal_quarter  INTEGER      NOT NULL CHECK (fiscal_quarter BETWEEN 1 AND 4),
    quarter_label   VARCHAR(15)  NOT NULL,
    month_num       INTEGER      NOT NULL CHECK (month_num BETWEEN 1 AND 12),
    month_name      VARCHAR(15)  NOT NULL,
    month_short     VARCHAR(5)   NOT NULL,
    year_month      VARCHAR(7)   NOT NULL,
    is_month_start  BOOLEAN      NOT NULL,
    is_quarter_end  BOOLEAN      NOT NULL,
    is_weekend      BOOLEAN      NOT NULL
);

-- 2. DimGeography (8 Countries across 3 Regions)
CREATE TABLE dw.dim_geography (
    geography_key      INTEGER     PRIMARY KEY,
    country_code       CHAR(2)     NOT NULL UNIQUE,
    country_name       VARCHAR(50) NOT NULL UNIQUE,
    region_name        VARCHAR(30) NOT NULL,
    market_tier        VARCHAR(20) NOT NULL,
    reporting_currency CHAR(3)     NOT NULL DEFAULT 'USD'
);

-- 3. DimBusinessUnit (3 Enterprise Business Units)
CREATE TABLE dw.dim_business_unit (
    business_unit_key       INTEGER      PRIMARY KEY,
    bu_code                 VARCHAR(10)  NOT NULL UNIQUE,
    bu_name                 VARCHAR(80)  NOT NULL UNIQUE,
    target_gross_margin_pct NUMERIC(5,2) NOT NULL CHECK (target_gross_margin_pct BETWEEN 0 AND 100)
);

-- 4. DimDepartment (6 Functional Corporate Departments)
CREATE TABLE dw.dim_department (
    department_key   INTEGER     PRIMARY KEY,
    dept_code        VARCHAR(10) NOT NULL UNIQUE,
    dept_name        VARCHAR(60) NOT NULL UNIQUE,
    cost_center_type VARCHAR(30) NOT NULL
);

-- 5. DimAccount (18 Management P&L Accounts sorted by display_order)
CREATE TABLE dw.dim_account (
    account_key            INTEGER     PRIMARY KEY,
    account_code           VARCHAR(15) NOT NULL UNIQUE,
    account_name           VARCHAR(80) NOT NULL,
    statement_section      VARCHAR(30) NOT NULL CHECK (statement_section IN ('Revenue', 'COGS', 'Operating Expenses', 'Non-Operating & Tax')),
    expense_category       VARCHAR(40) NOT NULL,
    cost_behavior          VARCHAR(20) NOT NULL CHECK (cost_behavior IN ('Variable', 'Semi-Variable', 'Fixed')),
    default_department_key INTEGER     NULL REFERENCES dw.dim_department(department_key),
    display_order          INTEGER     NOT NULL UNIQUE
);

-- 6. DimScenario (Actual, Base, Best, Worst Case — used in Phase 8)
CREATE TABLE dw.dim_scenario (
    scenario_key   INTEGER     PRIMARY KEY,
    scenario_name  VARCHAR(30) NOT NULL UNIQUE,
    model_version  VARCHAR(80) NOT NULL
);

-- 7. DimSupplier (24 Strategic, Preferred & Regional Suppliers)
CREATE TABLE dw.dim_supplier (
    supplier_key    INTEGER     PRIMARY KEY,
    supplier_id     VARCHAR(15) NOT NULL UNIQUE,
    supplier_name   VARCHAR(80) NOT NULL,
    supplier_region VARCHAR(30) NOT NULL,
    supplier_tier   VARCHAR(20) NOT NULL,
    lead_time_days  INTEGER     NOT NULL CHECK (lead_time_days > 0)
);

-- 8. DimProduct (48 B2B SKUs across 3 BUs & 9 Categories)
CREATE TABLE dw.dim_product (
    product_key        INTEGER       PRIMARY KEY,
    sku_code           VARCHAR(20)   NOT NULL UNIQUE,
    product_name       VARCHAR(100)  NOT NULL,
    category           VARCHAR(50)   NOT NULL,
    business_unit_key  INTEGER       NOT NULL REFERENCES dw.dim_business_unit(business_unit_key),
    supplier_key       INTEGER       NOT NULL REFERENCES dw.dim_supplier(supplier_key),
    list_price         NUMERIC(18,2) NOT NULL CHECK (list_price > 0),
    standard_unit_cost NUMERIC(18,2) NOT NULL CHECK (standard_unit_cost >= 0)
);

-- 9. DimCustomer (2,400 B2B Accounts across Enterprise, Mid-Market, SMB)
CREATE TABLE dw.dim_customer (
    customer_key          INTEGER      PRIMARY KEY,
    customer_id           VARCHAR(20)  NOT NULL UNIQUE,
    customer_name         VARCHAR(100) NOT NULL,
    segment               VARCHAR(30)  NOT NULL,
    industry              VARCHAR(60)  NOT NULL,
    primary_geography_key INTEGER      NOT NULL REFERENCES dw.dim_geography(geography_key),
    acquisition_date      DATE         NOT NULL
);

-- ============================================================================
-- Load Dimensions from staging (Explicit Column Lists — Zero SELECT *)
-- ============================================================================

INSERT INTO dw.dim_date (
    date_key, full_date, fiscal_year, fiscal_quarter, quarter_label,
    month_num, month_name, month_short, year_month,
    is_month_start, is_quarter_end, is_weekend
)
SELECT
    date_key, full_date, fiscal_year, fiscal_quarter, quarter_label,
    month_num, month_name, month_short, year_month,
    is_month_start, is_quarter_end, is_weekend
FROM staging.dim_date
ORDER BY date_key;

INSERT INTO dw.dim_geography (
    geography_key, country_code, country_name, region_name, market_tier, reporting_currency
)
SELECT
    geography_key, country_code, country_name, region_name, market_tier, reporting_currency
FROM staging.dim_geography
ORDER BY geography_key;

INSERT INTO dw.dim_business_unit (
    business_unit_key, bu_code, bu_name, target_gross_margin_pct
)
SELECT
    business_unit_key, bu_code, bu_name, target_gross_margin_pct
FROM staging.dim_business_unit
ORDER BY business_unit_key;

INSERT INTO dw.dim_department (
    department_key, dept_code, dept_name, cost_center_type
)
SELECT
    department_key, dept_code, dept_name, cost_center_type
FROM staging.dim_department
ORDER BY department_key;

INSERT INTO dw.dim_account (
    account_key, account_code, account_name, statement_section,
    expense_category, cost_behavior, default_department_key, display_order
)
SELECT
    account_key, account_code, account_name, statement_section,
    expense_category, cost_behavior, default_department_key::INTEGER, display_order
FROM staging.dim_account
ORDER BY display_order;

INSERT INTO dw.dim_scenario (scenario_key, scenario_name, model_version)
SELECT scenario_key, scenario_name, model_version
FROM staging.dim_scenario
ORDER BY scenario_key;

INSERT INTO dw.dim_supplier (
    supplier_key, supplier_id, supplier_name, supplier_region, supplier_tier, lead_time_days
)
SELECT
    supplier_key, supplier_id, supplier_name, supplier_region, supplier_tier, lead_time_days
FROM staging.dim_supplier
ORDER BY supplier_key;

INSERT INTO dw.dim_product (
    product_key, sku_code, product_name, category,
    business_unit_key, supplier_key, list_price, standard_unit_cost
)
SELECT
    product_key, sku_code, product_name, category,
    business_unit_key, supplier_key, list_price, standard_unit_cost
FROM staging.dim_product
ORDER BY product_key;

INSERT INTO dw.dim_customer (
    customer_key, customer_id, customer_name, segment,
    industry, primary_geography_key, acquisition_date
)
SELECT
    customer_key, customer_id, customer_name, segment,
    industry, primary_geography_key, acquisition_date
FROM staging.dim_customer
ORDER BY customer_key;

ANALYZE dw.dim_date;
ANALYZE dw.dim_geography;
ANALYZE dw.dim_business_unit;
ANALYZE dw.dim_department;
ANALYZE dw.dim_account;
ANALYZE dw.dim_scenario;
ANALYZE dw.dim_supplier;
ANALYZE dw.dim_product;
ANALYZE dw.dim_customer;
