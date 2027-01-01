-- ============================================================================
-- FinSight Enterprise Intelligence — NEXORA GLOBAL Data Warehouse
-- Script 02: Staging Table DDL (Loaded via \copy from data/02_staging/)
-- ============================================================================
-- DATA CLASSIFICATION: SIMULATED / SYNTHETIC PORTFOLIO DATA (seed=42)
-- ============================================================================

DROP TABLE IF EXISTS staging.fact_budget CASCADE;
DROP TABLE IF EXISTS staging.fact_expenses CASCADE;
DROP TABLE IF EXISTS staging.fact_sales CASCADE;
DROP TABLE IF EXISTS staging.dim_customer CASCADE;
DROP TABLE IF EXISTS staging.dim_product CASCADE;
DROP TABLE IF EXISTS staging.dim_supplier CASCADE;
DROP TABLE IF EXISTS staging.dim_scenario CASCADE;
DROP TABLE IF EXISTS staging.dim_account CASCADE;
DROP TABLE IF EXISTS staging.dim_department CASCADE;
DROP TABLE IF EXISTS staging.dim_business_unit CASCADE;
DROP TABLE IF EXISTS staging.dim_geography CASCADE;
DROP TABLE IF EXISTS staging.dim_date CASCADE;

CREATE TABLE staging.dim_date (
    date_key        INTEGER      NOT NULL,
    full_date       DATE         NOT NULL,
    fiscal_year     INTEGER      NOT NULL,
    fiscal_quarter  INTEGER      NOT NULL,
    quarter_label   VARCHAR(15)  NOT NULL,
    month_num       INTEGER      NOT NULL,
    month_name      VARCHAR(15)  NOT NULL,
    month_short     VARCHAR(5)   NOT NULL,
    year_month      VARCHAR(7)   NOT NULL,
    is_month_start  BOOLEAN      NOT NULL,
    is_quarter_end  BOOLEAN      NOT NULL,
    is_weekend      BOOLEAN      NOT NULL
);

CREATE TABLE staging.dim_geography (
    geography_key      INTEGER     NOT NULL,
    country_code       CHAR(2)     NOT NULL,
    country_name       VARCHAR(50) NOT NULL,
    region_name        VARCHAR(30) NOT NULL,
    market_tier        VARCHAR(20) NOT NULL,
    reporting_currency CHAR(3)     NOT NULL
);

CREATE TABLE staging.dim_business_unit (
    business_unit_key       INTEGER       NOT NULL,
    bu_code                 VARCHAR(10)   NOT NULL,
    bu_name                 VARCHAR(80)   NOT NULL,
    target_gross_margin_pct NUMERIC(5,2)  NOT NULL
);

CREATE TABLE staging.dim_department (
    department_key   INTEGER     NOT NULL,
    dept_code        VARCHAR(10) NOT NULL,
    dept_name        VARCHAR(60) NOT NULL,
    cost_center_type VARCHAR(30) NOT NULL
);

CREATE TABLE staging.dim_account (
    account_key            INTEGER     NOT NULL,
    account_code           VARCHAR(15) NOT NULL,
    account_name           VARCHAR(80) NOT NULL,
    statement_section      VARCHAR(30) NOT NULL,
    expense_category       VARCHAR(40) NOT NULL,
    cost_behavior          VARCHAR(20) NOT NULL,
    default_department_key NUMERIC(10,1) NULL,
    display_order          INTEGER     NOT NULL
);

CREATE TABLE staging.dim_scenario (
    scenario_key   INTEGER      NOT NULL,
    scenario_name  VARCHAR(30)  NOT NULL,
    model_version  VARCHAR(80)  NOT NULL
);

CREATE TABLE staging.dim_supplier (
    supplier_key    INTEGER     NOT NULL,
    supplier_id     VARCHAR(15) NOT NULL,
    supplier_name   VARCHAR(80) NOT NULL,
    supplier_region VARCHAR(30) NOT NULL,
    supplier_tier   VARCHAR(20) NOT NULL,
    lead_time_days  INTEGER     NOT NULL
);

CREATE TABLE staging.dim_product (
    product_key        INTEGER        NOT NULL,
    sku_code           VARCHAR(20)    NOT NULL,
    product_name       VARCHAR(100)   NOT NULL,
    category           VARCHAR(50)    NOT NULL,
    business_unit_key  INTEGER        NOT NULL,
    supplier_key       INTEGER        NOT NULL,
    list_price         NUMERIC(18,2)  NOT NULL,
    standard_unit_cost NUMERIC(18,2)  NOT NULL
);

CREATE TABLE staging.dim_customer (
    customer_key          INTEGER      NOT NULL,
    customer_id           VARCHAR(20)  NOT NULL,
    customer_name         VARCHAR(100) NOT NULL,
    segment               VARCHAR(30)  NOT NULL,
    industry              VARCHAR(60)  NOT NULL,
    primary_geography_key INTEGER      NOT NULL,
    acquisition_date      DATE         NOT NULL
);

CREATE TABLE staging.fact_sales (
    sales_key         BIGINT        NOT NULL,
    order_id          VARCHAR(25)   NOT NULL,
    order_line_num    INTEGER       NOT NULL,
    date_key          INTEGER       NOT NULL,
    order_date        DATE          NOT NULL,
    customer_key      INTEGER       NOT NULL,
    product_key       INTEGER       NOT NULL,
    business_unit_key INTEGER       NOT NULL,
    supplier_key      INTEGER       NOT NULL,
    geography_key     INTEGER       NOT NULL,
    country_name      VARCHAR(50)   NOT NULL,
    account_key       INTEGER       NOT NULL,
    order_channel     VARCHAR(40)   NOT NULL,
    order_status      VARCHAR(20)   NOT NULL,
    quantity          INTEGER       NOT NULL,
    unit_price        NUMERIC(18,2) NOT NULL,
    gross_sales       NUMERIC(18,2) NOT NULL,
    discount_rate     NUMERIC(6,4)  NOT NULL,
    discount_amount   NUMERIC(18,2) NOT NULL,
    net_revenue       NUMERIC(18,2) NOT NULL,
    unit_cost         NUMERIC(18,2) NOT NULL,
    cogs_amount       NUMERIC(18,2) NOT NULL
);

CREATE TABLE staging.fact_expenses (
    expense_key    BIGINT        NOT NULL,
    date_key       INTEGER       NOT NULL,
    expense_date   DATE          NOT NULL,
    geography_key  INTEGER       NOT NULL,
    country_name   VARCHAR(50)   NOT NULL,
    department_key INTEGER       NOT NULL,
    account_key    INTEGER       NOT NULL,
    expense_amount NUMERIC(18,2) NOT NULL
);

CREATE TABLE staging.fact_budget (
    budget_key        BIGINT        NOT NULL,
    date_key          INTEGER       NOT NULL,
    budget_date       DATE          NOT NULL,
    geography_key     INTEGER       NOT NULL,
    country_name      VARCHAR(50)   NOT NULL,
    business_unit_key INTEGER       NULL,
    department_key    INTEGER       NULL,
    account_key       INTEGER       NOT NULL,
    budget_version    VARCHAR(40)   NOT NULL,
    budget_amount     NUMERIC(18,2) NOT NULL
);
