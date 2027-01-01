-- ============================================================================
-- FinSight Enterprise Intelligence — NEXORA GLOBAL Data Warehouse
-- Script 01: Create Layered Schemas (staging, dw, mart)
-- ============================================================================
-- DATA CLASSIFICATION: SIMULATED / SYNTHETIC PORTFOLIO DATA (BENCHMARK-CALIBRATED)
-- Target Engine: PostgreSQL 15+ (Verified on PostgreSQL 19.0)
-- ============================================================================

CREATE SCHEMA IF NOT EXISTS staging;
CREATE SCHEMA IF NOT EXISTS dw;
CREATE SCHEMA IF NOT EXISTS mart;

COMMENT ON SCHEMA staging IS
    'FinSight Phase 3/4 Staging Layer: Typed, cleaned CSV extracts loaded from data/02_staging/ prior to dimensional constraints. SIMULATED PORTFOLIO DATA.';

COMMENT ON SCHEMA dw IS
    'FinSight Enterprise Data Warehouse (Kimball Multi-Fact Star Schema): Conformed dimensions and grain-safe fact tables for NEXORA GLOBAL. SIMULATED PORTFOLIO DATA.';

COMMENT ON SCHEMA mart IS
    'FinSight Analytical Mart Layer: Reconciled SQL views (P&L, Budget vs Actual, Departmental OpEx, Customer Pareto, Product/Supplier Margin, Regional Summary) for Power BI & Excel validation. SIMULATED PORTFOLIO DATA.';
