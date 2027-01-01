-- ============================================================================
-- FinSight Enterprise Intelligence — NEXORA GLOBAL Data Warehouse
-- Script 05: Analytical Mart Views (mart.vw_*)
-- ============================================================================
-- DATA CLASSIFICATION: SIMULATED / SYNTHETIC PORTFOLIO DATA (seed=42)
-- Standards: Modular CTEs, Ratio-of-Sums math, NULLIF zero-safe division,
--            Window functions (SUM OVER, LAG, RANK), grain-safe aggregation.
-- ============================================================================

-- ----------------------------------------------------------------------------
-- 1. Executive Monthly P&L with YoY Growth & YTD Running Totals
--    Grain: 1 row per fiscal_year x month_num (48 rows)
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW mart.vw_executive_pnl_monthly AS
WITH monthly_sales AS (
    SELECT
        d.fiscal_year,
        d.fiscal_quarter,
        d.month_num,
        d.year_month,
        SUM(s.gross_sales)     AS gross_sales,
        SUM(s.discount_amount) AS discount_amount,
        SUM(s.net_revenue)     AS net_revenue,
        SUM(s.cogs_amount)     AS cogs_amount
    FROM dw.fact_sales s
    INNER JOIN dw.dim_date d ON s.date_key = d.date_key
    GROUP BY d.fiscal_year, d.fiscal_quarter, d.month_num, d.year_month
),
monthly_expenses AS (
    SELECT
        d.fiscal_year,
        d.month_num,
        SUM(CASE WHEN a.statement_section = 'Operating Expenses'  THEN e.expense_amount ELSE 0 END) AS opex_amount,
        SUM(CASE WHEN a.statement_section = 'Non-Operating & Tax' THEN e.expense_amount ELSE 0 END) AS nonop_tax_amount
    FROM dw.fact_expenses e
    INNER JOIN dw.dim_date d    ON e.date_key = d.date_key
    INNER JOIN dw.dim_account a ON e.account_key = a.account_key
    GROUP BY d.fiscal_year, d.month_num
),
combined AS (
    SELECT
        ms.fiscal_year,
        ms.fiscal_quarter,
        ms.month_num,
        ms.year_month,
        ms.gross_sales,
        ms.discount_amount,
        ms.net_revenue,
        ms.cogs_amount,
        (ms.net_revenue - ms.cogs_amount)                                              AS gross_profit,
        COALESCE(me.opex_amount, 0)                                                    AS opex_amount,
        (ms.net_revenue - ms.cogs_amount - COALESCE(me.opex_amount, 0))                AS ebit_amount,
        COALESCE(me.nonop_tax_amount, 0)                                               AS nonop_tax_amount,
        (ms.net_revenue - ms.cogs_amount - COALESCE(me.opex_amount, 0)
            - COALESCE(me.nonop_tax_amount, 0))                                        AS net_profit
    FROM monthly_sales ms
    LEFT JOIN monthly_expenses me
        ON ms.fiscal_year = me.fiscal_year AND ms.month_num = me.month_num
)
SELECT
    fiscal_year,
    fiscal_quarter,
    month_num,
    year_month,
    gross_sales,
    discount_amount,
    net_revenue,
    cogs_amount,
    gross_profit,
    ROUND(gross_profit / NULLIF(net_revenue, 0) * 100.0, 2)                            AS gross_margin_pct,
    opex_amount,
    ROUND(opex_amount / NULLIF(net_revenue, 0) * 100.0, 2)                             AS opex_ratio_pct,
    ebit_amount,
    ROUND(ebit_amount / NULLIF(net_revenue, 0) * 100.0, 2)                             AS ebit_margin_pct,
    nonop_tax_amount,
    net_profit,
    ROUND(net_profit / NULLIF(net_revenue, 0) * 100.0, 2)                              AS net_margin_pct,
    SUM(net_revenue) OVER (PARTITION BY fiscal_year ORDER BY month_num)                AS ytd_net_revenue,
    SUM(net_profit)  OVER (PARTITION BY fiscal_year ORDER BY month_num)                AS ytd_net_profit,
    LAG(net_revenue, 12) OVER (ORDER BY fiscal_year, month_num)                        AS prior_year_revenue,
    ROUND(
        (net_revenue - LAG(net_revenue, 12) OVER (ORDER BY fiscal_year, month_num))
        / NULLIF(ABS(LAG(net_revenue, 12) OVER (ORDER BY fiscal_year, month_num)), 0)
        * 100.0,
        2
    )                                                                                  AS revenue_yoy_growth_pct
FROM combined
ORDER BY fiscal_year, month_num;

-- ----------------------------------------------------------------------------
-- 2. Grain-Safe Budget vs. Actual P&L Variance View (Polarity-Aware)
--    Grain: 1 row per fiscal_year x month_num x geography x P&L account
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW mart.vw_budget_vs_actual_pnl AS
WITH actual_sales_lines AS (
    -- Map Revenue (accounts 1-3) and COGS (accounts 4-6) cleanly at monthly x country grain
    SELECT
        d.fiscal_year,
        d.month_num,
        d.year_month,
        s.geography_key,
        s.account_key,
        SUM(s.net_revenue) AS actual_amount
    FROM dw.fact_sales s
    INNER JOIN dw.dim_date d ON s.date_key = d.date_key
    GROUP BY d.fiscal_year, d.month_num, d.year_month, s.geography_key, s.account_key
    UNION ALL
    SELECT
        d.fiscal_year,
        d.month_num,
        d.year_month,
        s.geography_key,
        (s.account_key + 3) AS account_key,  -- Revenue acct 1,2,3 -> COGS acct 4,5,6
        SUM(s.cogs_amount)  AS actual_amount
    FROM dw.fact_sales s
    INNER JOIN dw.dim_date d ON s.date_key = d.date_key
    GROUP BY d.fiscal_year, d.month_num, d.year_month, s.geography_key, (s.account_key + 3)
),
actual_expense_lines AS (
    SELECT
        d.fiscal_year,
        d.month_num,
        d.year_month,
        e.geography_key,
        e.account_key,
        SUM(e.expense_amount) AS actual_amount
    FROM dw.fact_expenses e
    INNER JOIN dw.dim_date d ON e.date_key = d.date_key
    GROUP BY d.fiscal_year, d.month_num, d.year_month, e.geography_key, e.account_key
),
all_actuals AS (
    SELECT fiscal_year, month_num, year_month, geography_key, account_key, actual_amount FROM actual_sales_lines
    UNION ALL
    SELECT fiscal_year, month_num, year_month, geography_key, account_key, actual_amount FROM actual_expense_lines
),
budget_lines AS (
    SELECT
        d.fiscal_year,
        d.month_num,
        d.year_month,
        b.geography_key,
        b.account_key,
        SUM(b.budget_amount) AS budget_amount
    FROM dw.fact_budget b
    INNER JOIN dw.dim_date d ON b.date_key = d.date_key
    GROUP BY d.fiscal_year, d.month_num, d.year_month, b.geography_key, b.account_key
)
SELECT
    COALESCE(b.fiscal_year, act.fiscal_year)     AS fiscal_year,
    COALESCE(b.month_num, act.month_num)         AS month_num,
    COALESCE(b.year_month, act.year_month)       AS year_month,
    g.region_name,
    g.country_name,
    a.display_order,
    a.statement_section,
    a.account_code,
    a.account_name,
    COALESCE(act.actual_amount, 0.00)            AS actual_amount,
    COALESCE(b.budget_amount, 0.00)              AS budget_amount,
    (COALESCE(act.actual_amount, 0.00) - COALESCE(b.budget_amount, 0.00))              AS variance_usd,
    ROUND(
        (COALESCE(act.actual_amount, 0.00) - COALESCE(b.budget_amount, 0.00))
        / NULLIF(ABS(COALESCE(b.budget_amount, 0.00)), 0) * 100.0,
        2
    )                                                                                  AS variance_pct,
    CASE
        WHEN a.statement_section = 'Revenue' THEN
            CASE WHEN COALESCE(act.actual_amount, 0) >= COALESCE(b.budget_amount, 0) THEN 'Favorable' ELSE 'Unfavorable' END
        ELSE
            CASE WHEN COALESCE(act.actual_amount, 0) <= COALESCE(b.budget_amount, 0) THEN 'Favorable' ELSE 'Unfavorable' END
    END                                                                                AS variance_polarity
FROM budget_lines b
FULL OUTER JOIN all_actuals act
    ON  b.fiscal_year   = act.fiscal_year
    AND b.month_num     = act.month_num
    AND b.geography_key = act.geography_key
    AND b.account_key   = act.account_key
INNER JOIN dw.dim_geography g ON COALESCE(b.geography_key, act.geography_key) = g.geography_key
INNER JOIN dw.dim_account a   ON COALESCE(b.account_key, act.account_key)     = a.account_key;

-- ----------------------------------------------------------------------------
-- 3. Departmental Operating Expense Performance (Actual vs. Budget)
--    Grain: 1 row per fiscal_year x department
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW mart.vw_departmental_opex_performance AS
WITH dept_actual AS (
    SELECT
        d.fiscal_year,
        e.department_key,
        SUM(e.expense_amount) AS actual_opex
    FROM dw.fact_expenses e
    INNER JOIN dw.dim_date d    ON e.date_key = d.date_key
    INNER JOIN dw.dim_account a ON e.account_key = a.account_key
    WHERE a.statement_section = 'Operating Expenses'
    GROUP BY d.fiscal_year, e.department_key
),
dept_budget AS (
    SELECT
        d.fiscal_year,
        b.department_key,
        SUM(b.budget_amount) AS budget_opex
    FROM dw.fact_budget b
    INNER JOIN dw.dim_date d    ON b.date_key = d.date_key
    INNER JOIN dw.dim_account a ON b.account_key = a.account_key
    WHERE a.statement_section = 'Operating Expenses'
    GROUP BY d.fiscal_year, b.department_key
)
SELECT
    da.fiscal_year,
    dept.dept_code,
    dept.dept_name,
    dept.cost_center_type,
    da.actual_opex,
    db.budget_opex,
    (da.actual_opex - db.budget_opex)                                                  AS variance_usd,
    ROUND((da.actual_opex - db.budget_opex) / NULLIF(db.budget_opex, 0) * 100.0, 2)    AS variance_pct,
    ROUND(da.actual_opex / NULLIF(db.budget_opex, 0) * 100.0, 2)                       AS budget_utilization_pct,
    ROUND(
        da.actual_opex / NULLIF(SUM(da.actual_opex) OVER (PARTITION BY da.fiscal_year), 0) * 100.0,
        2
    )                                                                                  AS share_of_total_opex_pct,
    CASE WHEN da.actual_opex <= db.budget_opex THEN 'Favorable' ELSE 'Unfavorable' END AS variance_polarity
FROM dept_actual da
INNER JOIN dept_budget db
    ON da.fiscal_year = db.fiscal_year AND da.department_key = db.department_key
INNER JOIN dw.dim_department dept ON da.department_key = dept.department_key
ORDER BY da.fiscal_year, da.actual_opex DESC;

-- ----------------------------------------------------------------------------
-- 4. Customer Pareto & Concentration Risk Analysis
--    Grain: 1 row per customer (4-year consolidated ranking)
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW mart.vw_customer_pareto_concentration AS
WITH cust_totals AS (
    SELECT
        c.customer_key,
        c.customer_id,
        c.customer_name,
        c.segment,
        c.industry,
        g.region_name,
        g.country_name,
        COUNT(DISTINCT s.order_id)               AS order_count,
        SUM(s.net_revenue)                       AS total_revenue,
        SUM(s.cogs_amount)                       AS total_cogs,
        SUM(s.net_revenue - s.cogs_amount)       AS total_gross_profit
    FROM dw.fact_sales s
    INNER JOIN dw.dim_customer c  ON s.customer_key = c.customer_key
    INNER JOIN dw.dim_geography g ON c.primary_geography_key = g.geography_key
    GROUP BY c.customer_key, c.customer_id, c.customer_name, c.segment, c.industry, g.region_name, g.country_name
),
ranked AS (
    SELECT
        ct.*,
        RANK() OVER (ORDER BY ct.total_revenue DESC)                                   AS revenue_rank,
        SUM(ct.total_revenue) OVER (ORDER BY ct.total_revenue DESC, ct.customer_key)   AS cumulative_revenue,
        SUM(ct.total_revenue) OVER ()                                                  AS grand_total_revenue
    FROM cust_totals ct
)
SELECT
    revenue_rank,
    customer_key,
    customer_id,
    customer_name,
    segment,
    industry,
    region_name,
    country_name,
    order_count,
    total_revenue,
    total_gross_profit,
    ROUND(total_gross_profit / NULLIF(total_revenue, 0) * 100.0, 2)                    AS gross_margin_pct,
    ROUND(total_revenue / NULLIF(grand_total_revenue, 0) * 100.0, 4)                   AS revenue_share_pct,
    ROUND(cumulative_revenue / NULLIF(grand_total_revenue, 0) * 100.0, 2)              AS cumulative_revenue_pct,
    CASE
        WHEN revenue_rank <= 10 THEN 'Top 10 Key Account'
        WHEN cumulative_revenue / NULLIF(grand_total_revenue, 0) <= 0.80 THEN 'Core Pareto 80%'
        ELSE 'Long Tail 20%'
    END                                                                                AS pareto_tier
FROM ranked
ORDER BY revenue_rank;

-- ----------------------------------------------------------------------------
-- 5. Product & Supplier Profitability (Including Pre/Post Jul-2024 Shock Check)
--    Grain: 1 row per product SKU
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW mart.vw_product_supplier_profitability AS
SELECT
    p.product_key,
    p.sku_code,
    p.product_name,
    p.category,
    bu.bu_code,
    bu.bu_name,
    sup.supplier_id,
    sup.supplier_name,
    sup.supplier_tier,
    SUM(s.quantity)                                                                    AS total_units_sold,
    SUM(s.gross_sales)                                                                 AS total_gross_sales,
    SUM(s.discount_amount)                                                             AS total_discounts,
    ROUND(SUM(s.discount_amount) / NULLIF(SUM(s.gross_sales), 0) * 100.0, 2)           AS avg_discount_rate_pct,
    SUM(s.net_revenue)                                                                 AS total_net_revenue,
    SUM(s.cogs_amount)                                                                 AS total_cogs,
    SUM(s.net_revenue - s.cogs_amount)                                                 AS total_gross_profit,
    ROUND(SUM(s.net_revenue - s.cogs_amount) / NULLIF(SUM(s.net_revenue), 0) * 100.0, 2) AS gross_margin_pct,
    ROUND(
        SUM(CASE WHEN s.date_key < 20240701 THEN s.net_revenue - s.cogs_amount ELSE 0 END)
        / NULLIF(SUM(CASE WHEN s.date_key < 20240701 THEN s.net_revenue ELSE 0 END), 0) * 100.0,
        2
    )                                                                                  AS pre_jul2024_gm_pct,
    ROUND(
        SUM(CASE WHEN s.date_key >= 20240701 THEN s.net_revenue - s.cogs_amount ELSE 0 END)
        / NULLIF(SUM(CASE WHEN s.date_key >= 20240701 THEN s.net_revenue ELSE 0 END), 0) * 100.0,
        2
    )                                                                                  AS post_jul2024_gm_pct
FROM dw.fact_sales s
INNER JOIN dw.dim_product p        ON s.product_key = p.product_key
INNER JOIN dw.dim_business_unit bu ON s.business_unit_key = bu.business_unit_key
INNER JOIN dw.dim_supplier sup     ON s.supplier_key = sup.supplier_key
GROUP BY p.product_key, p.sku_code, p.product_name, p.category, bu.bu_code, bu.bu_name, sup.supplier_id, sup.supplier_name, sup.supplier_tier
ORDER BY total_net_revenue DESC;

-- ----------------------------------------------------------------------------
-- 6. Regional & Country Financial Summary (Annual)
--    Grain: 1 row per fiscal_year x country
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW mart.vw_regional_performance_summary AS
WITH reg_sales AS (
    SELECT
        d.fiscal_year,
        s.geography_key,
        COUNT(DISTINCT s.customer_key)     AS active_customers,
        SUM(s.gross_sales)                 AS gross_sales,
        SUM(s.discount_amount)             AS discount_amount,
        SUM(s.net_revenue)                 AS net_revenue,
        SUM(s.cogs_amount)                 AS cogs_amount
    FROM dw.fact_sales s
    INNER JOIN dw.dim_date d ON s.date_key = d.date_key
    GROUP BY d.fiscal_year, s.geography_key
),
reg_opex AS (
    SELECT
        d.fiscal_year,
        e.geography_key,
        SUM(CASE WHEN a.statement_section = 'Operating Expenses' THEN e.expense_amount ELSE 0 END) AS opex_amount
    FROM dw.fact_expenses e
    INNER JOIN dw.dim_date d    ON e.date_key = d.date_key
    INNER JOIN dw.dim_account a ON e.account_key = a.account_key
    GROUP BY d.fiscal_year, e.geography_key
)
SELECT
    rs.fiscal_year,
    g.region_name,
    g.country_code,
    g.country_name,
    rs.active_customers,
    rs.net_revenue,
    ROUND(rs.discount_amount / NULLIF(rs.gross_sales, 0) * 100.0, 2)                   AS avg_discount_rate_pct,
    (rs.net_revenue - rs.cogs_amount)                                                  AS gross_profit,
    ROUND((rs.net_revenue - rs.cogs_amount) / NULLIF(rs.net_revenue, 0) * 100.0, 2)    AS gross_margin_pct,
    COALESCE(ro.opex_amount, 0)                                                        AS opex_amount,
    (rs.net_revenue - rs.cogs_amount - COALESCE(ro.opex_amount, 0))                    AS operating_profit,
    ROUND(
        (rs.net_revenue - rs.cogs_amount - COALESCE(ro.opex_amount, 0))
        / NULLIF(rs.net_revenue, 0) * 100.0,
        2
    )                                                                                  AS operating_margin_pct
FROM reg_sales rs
LEFT JOIN reg_opex ro
    ON rs.fiscal_year = ro.fiscal_year AND rs.geography_key = ro.geography_key
INNER JOIN dw.dim_geography g ON rs.geography_key = g.geography_key
ORDER BY rs.fiscal_year, rs.net_revenue DESC;
