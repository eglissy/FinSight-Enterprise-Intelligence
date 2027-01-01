"""
FinSight Enterprise Intelligence — Phase 3 Independent Six-Dimension Raw Data Auditor
=====================================================================================
DATA CLASSIFICATION: SIMULATED / SYNTHETIC PORTFOLIO DATA (BENCHMARK-CALIBRATED)

Reads ONLY immutable raw files from data/01_raw/ (never peeks at ground truth) and
profiles all 12 tables across the mandatory six enterprise data quality dimensions:
  1. Completeness
  2. Uniqueness
  3. Validity
  4. Accuracy & Baseline Control Totals
  5. Consistency
  6. Referential & Temporal Integrity

Outputs structured audit evidence to data/02_staging/audit_raw_findings.json.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


ROOT_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT_DIR / "data" / "01_raw"
STAGING_DIR = ROOT_DIR / "data" / "02_staging"

ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def profile_completeness(tables: dict[str, pd.DataFrame]) -> dict[str, Any]:
    findings: dict[str, Any] = {}
    total_missing = 0
    for name, df in tables.items():
        col_missing = {}
        for col in df.columns:
            # Skip intentionally nullable dimensional FKs on fact_budget
            if name == "fact_budget_raw.csv" and col in ("business_unit_key", "department_key"):
                continue
            s = df[col]
            null_cnt = int(s.isna().sum() + (s.astype(str).str.strip() == "").sum())
            if null_cnt > 0:
                col_missing[col] = {
                    "missing_count": null_cnt,
                    "missing_pct": round(null_cnt / len(df) * 100, 4),
                    "severity": "Blocker" if col.endswith("_key") or col.endswith("_amount") or col in ("net_revenue", "cogs_amount") else "Warning",
                }
                total_missing += null_cnt
        if col_missing:
            findings[name] = col_missing
    return {"total_unexpected_missing_cells": total_missing, "by_table": findings}


def profile_uniqueness(tables: dict[str, pd.DataFrame]) -> dict[str, Any]:
    pk_map = {
        "dim_date.csv": ["date_key"],
        "dim_geography.csv": ["geography_key"],
        "dim_business_unit.csv": ["business_unit_key"],
        "dim_department.csv": ["department_key"],
        "dim_account.csv": ["account_key"],
        "dim_scenario.csv": ["scenario_key"],
        "dim_supplier.csv": ["supplier_key"],
        "dim_product.csv": ["product_key"],
        "dim_customer.csv": ["customer_key"],
        "fact_sales_raw.csv": ["sales_key"],
        "fact_expenses_raw.csv": ["expense_key"],
        "fact_budget_raw.csv": ["budget_key"],
    }
    findings: dict[str, Any] = {}
    total_dups = 0
    for name, pk_cols in pk_map.items():
        df = tables[name]
        dup_mask = df.duplicated(subset=pk_cols, keep="first")
        dup_cnt = int(dup_mask.sum())
        if dup_cnt > 0:
            entry: dict[str, Any] = {
                "pk_columns": pk_cols,
                "duplicate_row_count": dup_cnt,
                "duplicate_pct": round(dup_cnt / len(df) * 100, 4),
                "severity": "Blocker",
            }
            if name == "fact_sales_raw.csv":
                entry["duplicated_net_revenue_usd"] = round(float(df.loc[dup_mask, "net_revenue"].astype(float).sum()), 2)
                entry["duplicated_cogs_usd"] = round(float(df.loc[dup_mask, "cogs_amount"].astype(float).sum()), 2)
            elif name == "fact_expenses_raw.csv":
                entry["duplicated_expense_usd"] = round(float(df.loc[dup_mask, "expense_amount"].astype(float).sum()), 2)
            findings[name] = entry
            total_dups += dup_cnt
    return {"total_duplicate_rows": total_dups, "by_table": findings}


def profile_validity(tables: dict[str, pd.DataFrame]) -> dict[str, Any]:
    fs = tables["fact_sales_raw.csv"]
    fe = tables["fact_expenses_raw.csv"]
    fb = tables["fact_budget_raw.csv"]

    # Non-ISO dates
    sales_non_iso = int((~fs["order_date_raw"].astype(str).str.match(ISO_DATE_RE)).sum())
    exp_non_iso = int((~fe["expense_date_raw"].astype(str).str.match(ISO_DATE_RE)).sum())
    bud_non_iso = int((~fb["budget_date_raw"].astype(str).str.match(ISO_DATE_RE)).sum())

    # Invalid sales quantity / cancelled status
    qty_num = pd.to_numeric(fs["quantity"], errors="coerce")
    invalid_qty = int((qty_num <= 0).sum())
    cancelled_cnt = int((fs["order_status"] != "Completed").sum())
    cancelled_or_invalid_mask = (fs["order_status"] != "Completed") | (qty_num <= 0)
    cancelled_or_invalid_cnt = int(cancelled_or_invalid_mask.sum())
    cancelled_rev_usd = round(float(fs.loc[cancelled_or_invalid_mask, "net_revenue"].astype(float).sum()), 2)

    # Row-level math verification on Completed rows
    comp = fs[fs["order_status"] == "Completed"]
    gross_err = float(np.max(np.abs(comp["gross_sales"].astype(float) - np.round(comp["quantity"].astype(float) * comp["unit_price"].astype(float), 2))))
    disc_err = float(np.max(np.abs(comp["discount_amount"].astype(float) - np.round(comp["gross_sales"].astype(float) * comp["discount_rate"].astype(float), 2))))
    net_err = float(np.max(np.abs(comp["net_revenue"].astype(float) - np.round(comp["gross_sales"].astype(float) - comp["discount_amount"].astype(float), 2))))
    cogs_err = float(np.max(np.abs(comp["cogs_amount"].astype(float) - np.round(comp["quantity"].astype(float) * comp["unit_cost"].astype(float), 2))))

    # Negative expense/budget checks
    neg_exp = int((fe["expense_amount"].astype(float) < 0).sum())
    neg_bud = int((fb["budget_amount"].astype(float) < 0).sum())

    return {
        "non_iso_date_strings": {
            "fact_sales_raw.csv": sales_non_iso,
            "fact_expenses_raw.csv": exp_non_iso,
            "fact_budget_raw.csv": bud_non_iso,
            "severity": "Warning",
        },
        "invalid_sales_status_or_quantity": {
            "quantity_le_zero": invalid_qty,
            "non_completed_status": cancelled_cnt,
            "union_count": cancelled_or_invalid_cnt,
            "affected_net_revenue_usd": cancelled_rev_usd,
            "severity": "Blocker",
        },
        "completed_row_math_max_abs_error_usd": {
            "gross_sales": round(gross_err, 4),
            "discount_amount": round(disc_err, 4),
            "net_revenue": round(net_err, 4),
            "cogs_amount": round(cogs_err, 4),
        },
        "negative_expense_rows": neg_exp,
        "negative_budget_rows": neg_bud,
    }


def profile_consistency(tables: dict[str, pd.DataFrame]) -> dict[str, Any]:
    canonical_countries = set(tables["dim_geography.csv"]["country_name"].astype(str))
    out: dict[str, Any] = {}
    total_inconsistent = 0
    for fname in ("fact_sales_raw.csv", "fact_expenses_raw.csv", "fact_budget_raw.csv"):
        df = tables[fname]
        bad_mask = ~df["country_raw"].astype(str).isin(canonical_countries)
        bad_cnt = int(bad_mask.sum())
        sample_vals = sorted(df.loc[bad_mask, "country_raw"].astype(str).unique().tolist())[:12]
        out[fname] = {
            "non_canonical_country_rows": bad_cnt,
            "sample_non_canonical_values": sample_vals,
            "severity": "Warning",
        }
        total_inconsistent += bad_cnt
    return {"total_inconsistent_country_rows": total_inconsistent, "by_table": out}


def profile_integrity(tables: dict[str, pd.DataFrame]) -> dict[str, Any]:
    dd = tables["dim_date.csv"]
    dg = tables["dim_geography.csv"]
    dbu = tables["dim_business_unit.csv"]
    ddept = tables["dim_department.csv"]
    dacct = tables["dim_account.csv"]
    dsup = tables["dim_supplier.csv"]
    dprod = tables["dim_product.csv"]
    dcust = tables["dim_customer.csv"]
    fs = tables["fact_sales_raw.csv"]
    fe = tables["fact_expenses_raw.csv"]
    fb = tables["fact_budget_raw.csv"]

    fk_checks = {
        "fact_sales_raw.customer_key": int((~fs["customer_key"].isin(dcust["customer_key"])).sum()),
        "fact_sales_raw.product_key": int((~fs["product_key"].isin(dprod["product_key"])).sum()),
        "fact_sales_raw.business_unit_key": int((~fs["business_unit_key"].isin(dbu["business_unit_key"])).sum()),
        "fact_sales_raw.supplier_key": int((~fs["supplier_key"].isin(dsup["supplier_key"])).sum()),
        "fact_sales_raw.geography_key": int((~fs["geography_key"].isin(dg["geography_key"])).sum()),
        "fact_sales_raw.account_key": int((~fs["account_key"].isin(dacct["account_key"])).sum()),
        "fact_sales_raw.date_key": int((~fs["date_key"].isin(dd["date_key"])).sum()),
        "fact_expenses_raw.department_key": int((~fe["department_key"].isin(ddept["department_key"])).sum()),
        "fact_expenses_raw.geography_key": int((~fe["geography_key"].isin(dg["geography_key"])).sum()),
        "fact_expenses_raw.account_key": int((~fe["account_key"].isin(dacct["account_key"])).sum()),
        "fact_expenses_raw.date_key": int((~fe["date_key"].isin(dd["date_key"])).sum()),
        "fact_budget_raw.geography_key": int((~fb["geography_key"].isin(dg["geography_key"])).sum()),
        "fact_budget_raw.account_key": int((~fb["account_key"].isin(dacct["account_key"])).sum()),
        "fact_budget_raw.date_key": int((~fb["date_key"].isin(dd["date_key"])).sum()),
    }

    # Calendar continuity check
    dates_dt = pd.to_datetime(dd["full_date"])
    expected_days = int((dates_dt.max() - dates_dt.min()).days) + 1
    date_gaps = expected_days - len(dd)

    return {
        "orphan_foreign_keys": {k: v for k, v in fk_checks.items() if v > 0},
        "total_orphan_fk_rows": sum(fk_checks.values()),
        "zero_orphan_fk_checks_passed": sum(1 for v in fk_checks.values() if v == 0),
        "dim_date_continuity": {
            "min_date": str(dd["full_date"].min()),
            "max_date": str(dd["full_date"].max()),
            "actual_days": len(dd),
            "expected_days": expected_days,
            "missing_days": date_gaps,
        },
        "fact_month_coverage": {
            "fact_sales_months": int((fs["date_key"] // 100).nunique()),
            "fact_expenses_months": int((fe["date_key"] // 100).nunique()),
            "fact_budget_months": int((fb["date_key"] // 100).nunique()),
        },
    }


def profile_raw_control_totals(tables: dict[str, pd.DataFrame]) -> dict[str, Any]:
    fs = tables["fact_sales_raw.csv"]
    fe = tables["fact_expenses_raw.csv"]
    fb = tables["fact_budget_raw.csv"]
    return {
        "fact_sales_raw": {
            "row_count": len(fs),
            "gross_sales_usd": round(float(fs["gross_sales"].astype(float).sum()), 2),
            "discount_amount_usd": round(float(fs["discount_amount"].astype(float).sum()), 2),
            "net_revenue_usd": round(float(fs["net_revenue"].astype(float).sum()), 2),
            "cogs_amount_usd": round(float(fs["cogs_amount"].astype(float).sum()), 2),
        },
        "fact_expenses_raw": {
            "row_count": len(fe),
            "expense_amount_usd": round(float(fe["expense_amount"].astype(float).sum()), 2),
        },
        "fact_budget_raw": {
            "row_count": len(fb),
            "budget_amount_usd": round(float(fb["budget_amount"].astype(float).sum()), 2),
        },
    }


def run_raw_audit() -> dict[str, Any]:
    STAGING_DIR.mkdir(parents=True, exist_ok=True)
    tables: dict[str, pd.DataFrame] = {}
    for csv_file in sorted(RAW_DIR.glob("*.csv")):
        tables[csv_file.name] = pd.read_csv(csv_file, keep_default_na=False)

    report = {
        "audit_scope": "Independent Six-Dimension Raw Data Audit (data/01_raw/)",
        "data_classification": "SIMULATED_SYNTHETIC_PORTFOLIO_DATA_BENCHMARK_CALIBRATED",
        "tables_audited": {name: {"rows": len(df), "columns": len(df.columns)} for name, df in tables.items()},
        "dimension_1_completeness": profile_completeness(tables),
        "dimension_2_uniqueness": profile_uniqueness(tables),
        "dimension_3_validity": profile_validity(tables),
        "dimension_4_accuracy_raw_control_totals": profile_raw_control_totals(tables),
        "dimension_5_consistency": profile_consistency(tables),
        "dimension_6_integrity": profile_integrity(tables),
    }

    out_path = STAGING_DIR / "audit_raw_findings.json"
    with out_path.open("w", encoding="utf-8", newline="\n") as fh:
        json.dump(report, fh, indent=2)
    return report


if __name__ == "__main__":
    res = run_raw_audit()
    print(json.dumps(res, indent=2))
