"""
FinSight Enterprise Intelligence — Phase 3 Reproducible Cleaning & Staging Pipeline
===================================================================================
DATA CLASSIFICATION: SIMULATED / SYNTHETIC PORTFOLIO DATA (BENCHMARK-CALIBRATED)

Reads IMMUTABLE raw CSVs from data/01_raw/ and writes:
  - Cleaned, standardized, typed staging tables to data/02_staging/
  - Quarantined duplicates & invalid business records to data/02_staging/quarantine/
  - Row-level remediation audit log to data/02_staging/cleaning_remediation_log.csv
  - Exact raw-to-staging reconciliation totals to data/02_staging/reconciliation_summary.json

NEVER modifies data/01_raw/ and NEVER silently drops rows.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import pandas as pd


ROOT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT_DIR / "data" / "01_raw"
STAGING_DIR = ROOT_DIR / "data" / "02_staging"
QUARANTINE_DIR = STAGING_DIR / "quarantine"

ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

CANONICAL_COUNTRY_MAP = {
    "united states": "United States",
    "usa": "United States",
    "u.s.a.": "United States",
    "us": "United States",
    "canada": "Canada",
    "can": "Canada",
    "ca": "Canada",
    "germany": "Germany",
    "de": "Germany",
    "united kingdom": "United Kingdom",
    "uk": "United Kingdom",
    "gb": "United Kingdom",
    "france": "France",
    "fr": "France",
    "netherlands": "Netherlands",
    "nl": "Netherlands",
    "japan": "Japan",
    "jp": "Japan",
    "australia": "Australia",
    "aus": "Australia",
    "au": "Australia",
}


def normalize_country(val: str) -> str:
    cleaned = str(val).strip().lower()
    if cleaned not in CANONICAL_COUNTRY_MAP:
        raise ValueError(f"Unmapped country value encountered: {val!r}")
    return CANONICAL_COUNTRY_MAP[cleaned]


def normalize_date_str(val: str) -> str:
    s = str(val).strip()
    if ISO_DATE_RE.match(s):
        return s
    # Handle MM/DD/YYYY raw ERP export format explicitly
    parts = s.split("/")
    if len(parts) == 3:
        mm, dd, yyyy = parts
        return f"{int(yyyy):04d}-{int(mm):02d}-{int(dd):02d}"
    raise ValueError(f"Unsupported date format: {val!r}")


def run_cleaning_pipeline() -> dict[str, Any]:
    STAGING_DIR.mkdir(parents=True, exist_ok=True)
    QUARANTINE_DIR.mkdir(parents=True, exist_ok=True)

    remediation_rows: list[dict[str, Any]] = []
    rem_id = 1

    def log_action(table: str, category: str, rec_id: str, col: str, raw_val: Any, clean_val: Any, action: str) -> None:
        nonlocal rem_id
        remediation_rows.append(
            {
                "remediation_id": f"REM-{rem_id:05d}",
                "table_name": table,
                "detected_category": category,
                "record_identifier": rec_id,
                "column_name": col,
                "raw_value": "" if pd.isna(raw_val) else str(raw_val),
                "remediated_value": "" if pd.isna(clean_val) else str(clean_val),
                "action_taken": action,
            }
        )
        rem_id += 1

    # 1. Copy clean static dimensions unchanged into staging
    static_dims = [
        "dim_date.csv",
        "dim_geography.csv",
        "dim_business_unit.csv",
        "dim_department.csv",
        "dim_account.csv",
        "dim_scenario.csv",
        "dim_supplier.csv",
        "dim_product.csv",
    ]
    dims: dict[str, pd.DataFrame] = {}
    for fname in static_dims:
        df = pd.read_csv(RAW_DIR / fname, keep_default_na=False)
        dims[fname] = df
        df.to_csv(STAGING_DIR / fname, index=False, lineterminator="\n")

    valid_cust_keys: set[int] = set()
    valid_prod_keys = set(dims["dim_product.csv"]["product_key"].astype(int))
    valid_dept_keys = set(dims["dim_department.csv"]["department_key"].astype(int))
    valid_geo_keys = set(dims["dim_geography.csv"]["geography_key"].astype(int))
    valid_acct_keys = set(dims["dim_account.csv"]["account_key"].astype(int))
    valid_date_keys = set(dims["dim_date.csv"]["date_key"].astype(int))
    canonical_countries = set(dims["dim_geography.csv"]["country_name"].astype(str))

    # 2. Clean dim_customer.csv (impute missing industry -> "Unspecified")
    dc = pd.read_csv(RAW_DIR / "dim_customer.csv", keep_default_na=False)
    miss_ind_mask = dc["industry"].astype(str).str.strip() == ""
    for idx in dc.index[miss_ind_mask]:
        log_action(
            "dim_customer.csv",
            "Missing Value",
            f"customer_key={dc.at[idx, 'customer_key']}",
            "industry",
            dc.at[idx, "industry"],
            "Unspecified",
            "Imputed missing non-critical CRM industry attribute with 'Unspecified'",
        )
        dc.at[idx, "industry"] = "Unspecified"
    dc.to_csv(STAGING_DIR / "dim_customer.csv", index=False, lineterminator="\n")
    valid_cust_keys = set(dc["customer_key"].astype(int))

    # 3. Clean fact_sales_raw.csv -> fact_sales_clean.csv + quarantine files
    fs_raw = pd.read_csv(RAW_DIR / "fact_sales_raw.csv", keep_default_na=False)
    fs_raw_count = len(fs_raw)
    fs_raw_rev = round(float(fs_raw["net_revenue"].astype(float).sum()), 2)
    fs_raw_cogs = round(float(fs_raw["cogs_amount"].astype(float).sum()), 2)
    fs_raw_gross = round(float(fs_raw["gross_sales"].astype(float).sum()), 2)
    fs_raw_disc = round(float(fs_raw["discount_amount"].astype(float).sum()), 2)

    # 3a. Exact Duplicates
    dup_mask = fs_raw.duplicated(subset=["sales_key"], keep="first")
    fs_dups = fs_raw.loc[dup_mask].copy()
    fs_dups["quarantine_reason"] = "Exact Duplicate sales_key"
    for row in fs_dups.itertuples(index=False):
        log_action(
            "fact_sales_raw.csv",
            "Duplicate Record",
            f"sales_key={row.sales_key}|order={row.order_id}-{row.order_line_num}",
            "FULL_ROW",
            "2 occurrences",
            "Quarantined duplicate (1 retained)",
            "Removed exact duplicate batch row to quarantine_fact_sales_duplicates.csv",
        )
    fs_dups.to_csv(QUARANTINE_DIR / "quarantine_fact_sales_duplicates.csv", index=False, lineterminator="\n")

    fs_dedup = fs_raw.loc[~dup_mask].copy()

    # 3b. Invalid Business Relationships (Quarantine — never silently drop)
    reasons = pd.Series("", index=fs_dedup.index, dtype=object)
    orp_cust = ~fs_dedup["customer_key"].astype(int).isin(valid_cust_keys)
    orp_prod = ~fs_dedup["product_key"].astype(int).isin(valid_prod_keys)
    orp_geo = ~fs_dedup["geography_key"].astype(int).isin(valid_geo_keys)
    orp_date = ~fs_dedup["date_key"].astype(int).isin(valid_date_keys)
    canc_qty = (fs_dedup["order_status"] != "Completed") | (fs_dedup["quantity"].astype(int) <= 0)

    for idx in fs_dedup.index[orp_cust]:
        reasons.at[idx] = "Orphan customer_key"
        log_action(
            "fact_sales_raw.csv",
            "Invalid Business Relationship",
            f"sales_key={fs_dedup.at[idx, 'sales_key']}",
            "customer_key",
            fs_dedup.at[idx, "customer_key"],
            "QUARANTINED",
            "Quarantined orphan customer_key missing from dim_customer",
        )
    for idx in fs_dedup.index[orp_prod]:
        reasons.at[idx] = "Orphan product_key"
        log_action(
            "fact_sales_raw.csv",
            "Invalid Business Relationship",
            f"sales_key={fs_dedup.at[idx, 'sales_key']}",
            "product_key",
            fs_dedup.at[idx, "product_key"],
            "QUARANTINED",
            "Quarantined orphan product_key missing from dim_product",
        )
    for idx in fs_dedup.index[canc_qty]:
        reasons.at[idx] = "Cancelled or invalid quantity <= 0"
        log_action(
            "fact_sales_raw.csv",
            "Invalid Business Relationship",
            f"sales_key={fs_dedup.at[idx, 'sales_key']}",
            "order_status|quantity",
            f"{fs_dedup.at[idx, 'order_status']}|{fs_dedup.at[idx, 'quantity']}",
            "QUARANTINED",
            "Quarantined cancelled/non-positive-quantity order line",
        )
    for idx in fs_dedup.index[orp_geo | orp_date]:
        reasons.at[idx] = "Orphan geography_key or date_key"

    inv_mask = reasons != ""
    fs_invalid = fs_dedup.loc[inv_mask].copy()
    fs_invalid["quarantine_reason"] = reasons.loc[inv_mask]
    fs_invalid.to_csv(QUARANTINE_DIR / "quarantine_fact_sales_invalid.csv", index=False, lineterminator="\n")

    fs_clean = fs_dedup.loc[~inv_mask].copy()

    # 3c. Non-destructive Standardization & Imputation on clean sales
    # Missing order_channel
    miss_ch = fs_clean["order_channel"].astype(str).str.strip() == ""
    for idx in fs_clean.index[miss_ch]:
        log_action(
            "fact_sales_raw.csv",
            "Missing Value",
            f"sales_key={fs_clean.at[idx, 'sales_key']}",
            "order_channel",
            fs_clean.at[idx, "order_channel"],
            "Unspecified",
            "Imputed missing order_channel with 'Unspecified'",
        )
        fs_clean.at[idx, "order_channel"] = "Unspecified"

    # Inconsistent country_raw
    bad_cty = ~fs_clean["country_raw"].astype(str).isin(canonical_countries)
    for idx in fs_clean.index[bad_cty]:
        raw_v = fs_clean.at[idx, "country_raw"]
        std_v = normalize_country(raw_v)
        log_action(
            "fact_sales_raw.csv",
            "Inconsistent Format",
            f"sales_key={fs_clean.at[idx, 'sales_key']}",
            "country_raw",
            raw_v,
            std_v,
            "Standardized country casing/whitespace/alias to canonical dim_geography name",
        )
        fs_clean.at[idx, "country_raw"] = std_v

    # Inconsistent order_date_raw
    bad_dt = ~fs_clean["order_date_raw"].astype(str).str.match(ISO_DATE_RE)
    for idx in fs_clean.index[bad_dt]:
        raw_v = fs_clean.at[idx, "order_date_raw"]
        iso_v = normalize_date_str(raw_v)
        log_action(
            "fact_sales_raw.csv",
            "Inconsistent Format",
            f"sales_key={fs_clean.at[idx, 'sales_key']}",
            "order_date_raw",
            raw_v,
            iso_v,
            "Parsed non-ISO MM/DD/YYYY raw date string into ISO YYYY-MM-DD",
        )
        fs_clean.at[idx, "order_date_raw"] = iso_v

    fs_clean = fs_clean.rename(columns={"order_date_raw": "order_date", "country_raw": "country_name"})
    fs_clean.to_csv(STAGING_DIR / "fact_sales_clean.csv", index=False, lineterminator="\n")

    # 4. Clean fact_expenses_raw.csv -> fact_expenses_clean.csv + quarantine
    fe_raw = pd.read_csv(RAW_DIR / "fact_expenses_raw.csv", keep_default_na=False)
    fe_raw_count = len(fe_raw)
    fe_raw_amt = round(float(fe_raw["expense_amount"].astype(float).sum()), 2)

    fe_dup_mask = fe_raw.duplicated(subset=["expense_key"], keep="first")
    fe_dups = fe_raw.loc[fe_dup_mask].copy()
    fe_dups["quarantine_reason"] = "Exact Duplicate expense_key"
    for row in fe_dups.itertuples(index=False):
        log_action(
            "fact_expenses_raw.csv",
            "Duplicate Record",
            f"expense_key={row.expense_key}",
            "FULL_ROW",
            "2 occurrences",
            "Quarantined duplicate (1 retained)",
            "Removed exact duplicate GL journal row to quarantine_fact_expenses_duplicates.csv",
        )
    fe_dups.to_csv(QUARANTINE_DIR / "quarantine_fact_expenses_duplicates.csv", index=False, lineterminator="\n")

    fe_dedup = fe_raw.loc[~fe_dup_mask].copy()
    fe_orp_dept = ~fe_dedup["department_key"].astype(int).isin(valid_dept_keys)
    fe_orp_other = (
        ~fe_dedup["geography_key"].astype(int).isin(valid_geo_keys)
        | ~fe_dedup["account_key"].astype(int).isin(valid_acct_keys)
        | ~fe_dedup["date_key"].astype(int).isin(valid_date_keys)
    )
    for idx in fe_dedup.index[fe_orp_dept]:
        log_action(
            "fact_expenses_raw.csv",
            "Invalid Business Relationship",
            f"expense_key={fe_dedup.at[idx, 'expense_key']}",
            "department_key",
            fe_dedup.at[idx, "department_key"],
            "QUARANTINED",
            "Quarantined orphan department_key missing from dim_department",
        )

    fe_inv_mask = fe_orp_dept | fe_orp_other
    fe_invalid = fe_dedup.loc[fe_inv_mask].copy()
    fe_invalid["quarantine_reason"] = "Orphan department_key"
    fe_invalid.to_csv(QUARANTINE_DIR / "quarantine_fact_expenses_invalid.csv", index=False, lineterminator="\n")

    fe_clean = fe_dedup.loc[~fe_inv_mask].copy()
    fe_bad_cty = ~fe_clean["country_raw"].astype(str).isin(canonical_countries)
    for idx in fe_clean.index[fe_bad_cty]:
        raw_v = fe_clean.at[idx, "country_raw"]
        std_v = normalize_country(raw_v)
        log_action(
            "fact_expenses_raw.csv",
            "Inconsistent Format",
            f"expense_key={fe_clean.at[idx, 'expense_key']}",
            "country_raw",
            raw_v,
            std_v,
            "Standardized GL country string to canonical dim_geography name",
        )
        fe_clean.at[idx, "country_raw"] = std_v

    fe_clean = fe_clean.rename(columns={"expense_date_raw": "expense_date", "country_raw": "country_name"})
    fe_clean.to_csv(STAGING_DIR / "fact_expenses_clean.csv", index=False, lineterminator="\n")

    # 5. Clean fact_budget_raw.csv -> fact_budget_clean.csv
    fb_raw = pd.read_csv(RAW_DIR / "fact_budget_raw.csv", keep_default_na=False)
    fb_raw_count = len(fb_raw)
    fb_raw_amt = round(float(fb_raw["budget_amount"].astype(float).sum()), 2)
    fb_clean = fb_raw.copy()

    fb_bad_cty = ~fb_clean["country_raw"].astype(str).isin(canonical_countries)
    for idx in fb_clean.index[fb_bad_cty]:
        raw_v = fb_clean.at[idx, "country_raw"]
        std_v = normalize_country(raw_v)
        log_action(
            "fact_budget_raw.csv",
            "Inconsistent Format",
            f"budget_key={fb_clean.at[idx, 'budget_key']}",
            "country_raw",
            raw_v,
            std_v,
            "Standardized FP&A budget country string to canonical dim_geography name",
        )
        fb_clean.at[idx, "country_raw"] = std_v

    fb_miss_ver = fb_clean["budget_version"].astype(str).str.strip() == ""
    for idx in fb_clean.index[fb_miss_ver]:
        log_action(
            "fact_budget_raw.csv",
            "Missing Value",
            f"budget_key={fb_clean.at[idx, 'budget_key']}",
            "budget_version",
            fb_clean.at[idx, "budget_version"],
            "Unspecified",
            "Imputed missing budget_version attribute with 'Unspecified' (no fabricated label)",
        )
        fb_clean.at[idx, "budget_version"] = "Unspecified"

    fb_clean = fb_clean.rename(columns={"budget_date_raw": "budget_date", "country_raw": "country_name"})
    fb_clean.to_csv(STAGING_DIR / "fact_budget_clean.csv", index=False, lineterminator="\n")

    # Write remediation audit log
    rem_df = pd.DataFrame(remediation_rows)
    rem_df.to_csv(STAGING_DIR / "cleaning_remediation_log.csv", index=False, lineterminator="\n")

    # Exact raw-to-staging reconciliation summary
    recon = {
        "data_classification": "SIMULATED_SYNTHETIC_PORTFOLIO_DATA_BENCHMARK_CALIBRATED",
        "total_remediation_actions_logged": len(rem_df),
        "remediation_by_category": {k: int(v) for k, v in rem_df["detected_category"].value_counts().sort_index().items()},
        "fact_sales": {
            "raw_rows": fs_raw_count,
            "duplicate_rows_quarantined": len(fs_dups),
            "invalid_rows_quarantined": len(fs_invalid),
            "clean_staging_rows": len(fs_clean),
            "row_reconciliation_diff": fs_raw_count - len(fs_dups) - len(fs_invalid) - len(fs_clean),
            "raw_net_revenue_usd": fs_raw_rev,
            "duplicate_net_revenue_usd": round(float(fs_dups["net_revenue"].astype(float).sum()), 2),
            "invalid_net_revenue_usd": round(float(fs_invalid["net_revenue"].astype(float).sum()), 2),
            "clean_net_revenue_usd": round(float(fs_clean["net_revenue"].astype(float).sum()), 2),
            "raw_cogs_usd": fs_raw_cogs,
            "duplicate_cogs_usd": round(float(fs_dups["cogs_amount"].astype(float).sum()), 2),
            "invalid_cogs_usd": round(float(fs_invalid["cogs_amount"].astype(float).sum()), 2),
            "clean_cogs_usd": round(float(fs_clean["cogs_amount"].astype(float).sum()), 2),
            "raw_gross_sales_usd": fs_raw_gross,
            "clean_gross_sales_usd": round(float(fs_clean["gross_sales"].astype(float).sum()), 2),
            "raw_discount_usd": fs_raw_disc,
            "clean_discount_usd": round(float(fs_clean["discount_amount"].astype(float).sum()), 2),
        },
        "fact_expenses": {
            "raw_rows": fe_raw_count,
            "duplicate_rows_quarantined": len(fe_dups),
            "invalid_rows_quarantined": len(fe_invalid),
            "clean_staging_rows": len(fe_clean),
            "row_reconciliation_diff": fe_raw_count - len(fe_dups) - len(fe_invalid) - len(fe_clean),
            "raw_expense_usd": fe_raw_amt,
            "duplicate_expense_usd": round(float(fe_dups["expense_amount"].astype(float).sum()), 2),
            "invalid_expense_usd": round(float(fe_invalid["expense_amount"].astype(float).sum()), 2),
            "clean_expense_usd": round(float(fe_clean["expense_amount"].astype(float).sum()), 2),
        },
        "fact_budget": {
            "raw_rows": fb_raw_count,
            "duplicate_rows_quarantined": 0,
            "invalid_rows_quarantined": 0,
            "clean_staging_rows": len(fb_clean),
            "row_reconciliation_diff": fb_raw_count - len(fb_clean),
            "raw_budget_usd": fb_raw_amt,
            "duplicate_budget_usd": 0.0,
            "invalid_budget_usd": 0.0,
            "clean_budget_usd": round(float(fb_clean["budget_amount"].astype(float).sum()), 2),
        },
    }
    with (STAGING_DIR / "reconciliation_summary.json").open("w", encoding="utf-8", newline="\n") as fh:
        json.dump(recon, fh, indent=2)
    return recon


if __name__ == "__main__":
    summary = run_cleaning_pipeline()
    print(json.dumps(summary, indent=2))
