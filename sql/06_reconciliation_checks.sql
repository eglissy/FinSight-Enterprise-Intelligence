-- ============================================================================
-- FinSight Enterprise Intelligence — NEXORA GLOBAL Data Warehouse
-- Script 06: Automated 8-Gate SQL Reconciliation & Integrity Audit Suite
-- ============================================================================
-- Compares staging vs. dw vs. mart views vs. Phase 3 Audited Control Totals.
-- Expected result: EVERY check_status = 'PASS' and variance_amount = 0.00.
-- ============================================================================

WITH
chk_1_row_counts AS (
    SELECT
        '01_staging_to_dw_row_counts' AS check_name,
        CASE
            WHEN (SELECT COUNT(*) FROM staging.fact_sales)    = (SELECT COUNT(*) FROM dw.fact_sales)
             AND (SELECT COUNT(*) FROM staging.fact_expenses) = (SELECT COUNT(*) FROM dw.fact_expenses)
             AND (SELECT COUNT(*) FROM staging.fact_budget)   = (SELECT COUNT(*) FROM dw.fact_budget)
             AND (SELECT COUNT(*) FROM dw.fact_sales)         = 149880
             AND (SELECT COUNT(*) FROM dw.fact_expenses)      = 4600
             AND (SELECT COUNT(*) FROM dw.fact_budget)        = 6912
            THEN 'PASS' ELSE 'FAIL'
        END AS check_status,
        ((SELECT COUNT(*) FROM dw.fact_sales) - 149880
         + (SELECT COUNT(*) FROM dw.fact_expenses) - 4600
         + (SELECT COUNT(*) FROM dw.fact_budget) - 6912)::NUMERIC(18,2) AS variance_amount,
        'Sales=149,880 | Expenses=4,600 | Budget=6,912' AS notes
),
chk_2_uniqueness AS (
    SELECT
        '02_fact_pk_uniqueness' AS check_name,
        CASE
            WHEN (SELECT COUNT(*) - COUNT(DISTINCT sales_key)   FROM dw.fact_sales)    = 0
             AND (SELECT COUNT(*) - COUNT(DISTINCT expense_key) FROM dw.fact_expenses) = 0
             AND (SELECT COUNT(*) - COUNT(DISTINCT budget_key)  FROM dw.fact_budget)   = 0
            THEN 'PASS' ELSE 'FAIL'
        END AS check_status,
        0.00::NUMERIC(18,2) AS variance_amount,
        'Zero duplicate PKs across all 3 fact tables' AS notes
),
chk_3_seven_way_fanout AS (
    -- Prove joining dw.fact_sales across ALL 7 dimensions produces ZERO fan-out / double counting
    SELECT
        '03_seven_way_star_join_no_fanout' AS check_name,
        CASE
            WHEN ABS(
                (SELECT SUM(net_revenue) FROM dw.fact_sales)
                - (
                    SELECT SUM(s.net_revenue)
                    FROM dw.fact_sales s
                    INNER JOIN dw.dim_date d           ON s.date_key = d.date_key
                    INNER JOIN dw.dim_customer c       ON s.customer_key = c.customer_key
                    INNER JOIN dw.dim_product p        ON s.product_key = p.product_key
                    INNER JOIN dw.dim_business_unit bu ON s.business_unit_key = bu.business_unit_key
                    INNER JOIN dw.dim_supplier sup     ON s.supplier_key = sup.supplier_key
                    INNER JOIN dw.dim_geography g      ON s.geography_key = g.geography_key
                    INNER JOIN dw.dim_account a        ON s.account_key = a.account_key
                )
            ) < 0.01
            THEN 'PASS' ELSE 'FAIL'
        END AS check_status,
        ROUND(
            (SELECT SUM(net_revenue) FROM dw.fact_sales)
            - (
                SELECT SUM(s.net_revenue)
                FROM dw.fact_sales s
                INNER JOIN dw.dim_date d           ON s.date_key = d.date_key
                INNER JOIN dw.dim_customer c       ON s.customer_key = c.customer_key
                INNER JOIN dw.dim_product p        ON s.product_key = p.product_key
                INNER JOIN dw.dim_business_unit bu ON s.business_unit_key = bu.business_unit_key
                INNER JOIN dw.dim_supplier sup     ON s.supplier_key = sup.supplier_key
                INNER JOIN dw.dim_geography g      ON s.geography_key = g.geography_key
                INNER JOIN dw.dim_account a        ON s.account_key = a.account_key
            ), 2
        ) AS variance_amount,
        '7-way Star Schema join preserves exact Net Revenue total' AS notes
),
chk_4_phase3_revenue_tieout AS (
    SELECT
        '04_phase3_excel_revenue_tieout' AS check_name,
        CASE WHEN ABS((SELECT SUM(net_revenue) FROM dw.fact_sales) - 847945543.61) < 0.01 THEN 'PASS' ELSE 'FAIL' END AS check_status,
        ROUND((SELECT SUM(net_revenue) FROM dw.fact_sales) - 847945543.61, 2) AS variance_amount,
        'Matches Phase 3 Excel Control Total ($847,945,543.61)' AS notes
),
chk_5_phase3_cogs_tieout AS (
    SELECT
        '05_phase3_excel_cogs_tieout' AS check_name,
        CASE WHEN ABS((SELECT SUM(cogs_amount) FROM dw.fact_sales) - 438886914.07) < 0.01 THEN 'PASS' ELSE 'FAIL' END AS check_status,
        ROUND((SELECT SUM(cogs_amount) FROM dw.fact_sales) - 438886914.07, 2) AS variance_amount,
        'Matches Phase 3 Excel Control Total ($438,886,914.07)' AS notes
),
chk_6_phase3_expense_budget_tieout AS (
    SELECT
        '06_phase3_excel_expense_and_budget_tieout' AS check_name,
        CASE
            WHEN ABS((SELECT SUM(expense_amount) FROM dw.fact_expenses) - 275292551.76) < 0.01
             AND ABS((SELECT SUM(budget_amount)  FROM dw.fact_budget)   - 1552846288.99) < 0.01
            THEN 'PASS' ELSE 'FAIL'
        END AS check_status,
        ROUND(
            ABS((SELECT SUM(expense_amount) FROM dw.fact_expenses) - 275292551.76)
            + ABS((SELECT SUM(budget_amount) FROM dw.fact_budget) - 1552846288.99),
            2
        ) AS variance_amount,
        'Expenses=$275,292,551.76 | Budget=$1,552,846,288.99' AS notes
),
chk_7_mart_pnl_tieout AS (
    SELECT
        '07_mart_executive_pnl_net_profit_tieout' AS check_name,
        CASE WHEN ABS((SELECT SUM(net_profit) FROM mart.vw_executive_pnl_monthly) - 133766077.78) < 0.01 THEN 'PASS' ELSE 'FAIL' END AS check_status,
        ROUND((SELECT SUM(net_profit) FROM mart.vw_executive_pnl_monthly) - 133766077.78, 2) AS variance_amount,
        '4-Yr Net Profit matches Phase 3 Excel Baseline ($133,766,077.78)' AS notes
),
chk_8_mart_bva_and_pareto_tieout AS (
    SELECT
        '08_mart_bva_budget_and_pareto_tieout' AS check_name,
        CASE
            WHEN ABS((SELECT SUM(budget_amount) FROM mart.vw_budget_vs_actual_pnl) - 1552846288.99) < 0.01
             AND ABS((SELECT SUM(total_revenue) FROM mart.vw_customer_pareto_concentration) - 847945543.61) < 0.01
            THEN 'PASS' ELSE 'FAIL'
        END AS check_status,
        ROUND(
            ABS((SELECT SUM(budget_amount) FROM mart.vw_budget_vs_actual_pnl) - 1552846288.99)
            + ABS((SELECT SUM(total_revenue) FROM mart.vw_customer_pareto_concentration) - 847945543.61),
            2
        ) AS variance_amount,
        'BvA Mart Budget & Customer Pareto Mart Revenue reconcile to $0.00' AS notes
)
SELECT * FROM chk_1_row_counts
UNION ALL SELECT * FROM chk_2_uniqueness
UNION ALL SELECT * FROM chk_3_seven_way_fanout
UNION ALL SELECT * FROM chk_4_phase3_revenue_tieout
UNION ALL SELECT * FROM chk_5_phase3_cogs_tieout
UNION ALL SELECT * FROM chk_6_phase3_expense_budget_tieout
UNION ALL SELECT * FROM chk_7_mart_pnl_tieout
UNION ALL SELECT * FROM chk_8_mart_bva_and_pareto_tieout
ORDER BY check_name;
