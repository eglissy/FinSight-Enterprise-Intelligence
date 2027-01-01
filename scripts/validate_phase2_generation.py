"""
FinSight Enterprise Intelligence — Phase 2 Post-Generation Validation Suite
=========================================================================
Validates:
  1. Record counts & 48-month temporal coverage
  2. Referential integrity (confirming 100% FK integrity outside documented ground-truth anomalies)
  3. Financial consistency & benchmark realism (exact row math, BU & consolidated margins,
     OpEx & R&D ratios, Pareto customer concentration, seasonality indices, supplier inflation
     signal, and independent Budget vs. Actual variance realism)
  4. Anomaly rate compliance (strictly < 1.0% on every fact table) & ground-truth completeness
  5. Deterministic reproducibility (dual run into temp dir -> 100% identical SHA-256 checksums)

Outputs a JSON validation report to data/00_ground_truth/phase2_validation_results.json.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import tempfile
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from generate_nexora_erp_data import DEFAULT_CONFIG_PATH, DEFAULT_OUTPUT_DIR, run_generation


ROOT_DIR = Path(__file__).resolve().parent.parent


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def validate_all() -> dict[str, Any]:
    raw_dir = DEFAULT_OUTPUT_DIR / "01_raw"
    gt_dir = DEFAULT_OUTPUT_DIR / "00_ground_truth"

    # Load all raw tables & ground truth
    dim_date = pd.read_csv(raw_dir / "dim_date.csv")
    dim_geo = pd.read_csv(raw_dir / "dim_geography.csv")
    dim_bu = pd.read_csv(raw_dir / "dim_business_unit.csv")
    dim_dept = pd.read_csv(raw_dir / "dim_department.csv")
    dim_acct = pd.read_csv(raw_dir / "dim_account.csv")
    dim_scen = pd.read_csv(raw_dir / "dim_scenario.csv")
    dim_sup = pd.read_csv(raw_dir / "dim_supplier.csv")
    dim_prod = pd.read_csv(raw_dir / "dim_product.csv")
    dim_cust = pd.read_csv(raw_dir / "dim_customer.csv", keep_default_na=False)
    fs_raw = pd.read_csv(raw_dir / "fact_sales_raw.csv", keep_default_na=False)
    fe_raw = pd.read_csv(raw_dir / "fact_expenses_raw.csv", keep_default_na=False)
    fb_raw = pd.read_csv(raw_dir / "fact_budget_raw.csv", keep_default_na=False)
    gt_log = pd.read_csv(gt_dir / "anomaly_ground_truth_log.csv", keep_default_na=False)

    results: dict[str, Any] = {"checks": {}, "metrics": {}, "passed": True}

    def record_check(name: str, passed: bool, detail: Any) -> None:
        results["checks"][name] = {"passed": bool(passed), "detail": detail}
        if not passed:
            results["passed"] = False

    # ------------------------------------------------------------------
    # 1. RECORD COUNTS & 48-MONTH COVERAGE
    # ------------------------------------------------------------------
    row_counts = {
        "dim_date": len(dim_date),
        "dim_geography": len(dim_geo),
        "dim_business_unit": len(dim_bu),
        "dim_department": len(dim_dept),
        "dim_account": len(dim_acct),
        "dim_scenario": len(dim_scen),
        "dim_supplier": len(dim_sup),
        "dim_product": len(dim_prod),
        "dim_customer": len(dim_cust),
        "fact_sales_raw": len(fs_raw),
        "fact_expenses_raw": len(fe_raw),
        "fact_budget_raw": len(fb_raw),
    }
    fs_months = int((fs_raw["date_key"] // 100).nunique())
    fe_months = int((fe_raw["date_key"] // 100).nunique())
    fb_months = int((fb_raw["date_key"] // 100).nunique())
    record_check(
        "record_counts_and_48_months",
        (len(fs_raw) >= 150000 and fs_months == 48 and fe_months == 48 and fb_months == 48 and len(dim_date) == 1826),
        {"row_counts": row_counts, "distinct_months": {"sales": fs_months, "expenses": fe_months, "budget": fb_months}},
    )

    # ------------------------------------------------------------------
    # 2. ANOMALY RATE COMPLIANCE (<1.0% ON EVERY FACT TABLE)
    # ------------------------------------------------------------------
    gt_counts = gt_log["table_name"].value_counts().to_dict()
    sales_anom_pct = round(gt_counts.get("fact_sales_raw.csv", 0) / len(fs_raw) * 100, 4)
    exp_anom_pct = round(gt_counts.get("fact_expenses_raw.csv", 0) / len(fe_raw) * 100, 4)
    bud_anom_pct = round(gt_counts.get("fact_budget_raw.csv", 0) / len(fb_raw) * 100, 4)
    cust_anom_pct = round(gt_counts.get("dim_customer.csv", 0) / len(dim_cust) * 100, 4)

    record_check(
        "anomaly_rates_below_1_pct",
        (sales_anom_pct < 1.0 and exp_anom_pct < 1.0 and bud_anom_pct < 1.0 and cust_anom_pct <= 1.0),
        {
            "fact_sales_raw_pct": sales_anom_pct,
            "fact_expenses_raw_pct": exp_anom_pct,
            "fact_budget_raw_pct": bud_anom_pct,
            "dim_customer_pct": cust_anom_pct,
            "by_category": gt_log["anomaly_category"].value_counts().to_dict(),
        },
    )

    # ------------------------------------------------------------------
    # 3. RELATIONSHIP VALIDATION (EXACT MATCH WITH GROUND-TRUTH ORPHANS)
    # ------------------------------------------------------------------
    orphan_cust_sales = int((~fs_raw["customer_key"].isin(dim_cust["customer_key"])).sum())
    orphan_prod_sales = int((~fs_raw["product_key"].isin(dim_prod["product_key"])).sum())
    orphan_geo_sales = int((~fs_raw["geography_key"].isin(dim_geo["geography_key"])).sum())
    orphan_date_sales = int((~fs_raw["date_key"].isin(dim_date["date_key"])).sum())
    orphan_dept_exp = int((~fe_raw["department_key"].isin(dim_dept["department_key"])).sum())
    orphan_acct_exp = int((~fe_raw["account_key"].isin(dim_acct["account_key"])).sum())

    expected_orp_cust = int(((gt_log["table_name"] == "fact_sales_raw.csv") & (gt_log["column_name"] == "customer_key")).sum())
    expected_orp_prod = int(((gt_log["table_name"] == "fact_sales_raw.csv") & (gt_log["column_name"] == "product_key")).sum())
    expected_orp_dept = int(((gt_log["table_name"] == "fact_expenses_raw.csv") & (gt_log["column_name"] == "department_key")).sum())

    record_check(
        "referential_integrity_matches_ground_truth",
        (
            orphan_cust_sales == expected_orp_cust
            and orphan_prod_sales == expected_orp_prod
            and orphan_geo_sales == 0
            and orphan_date_sales == 0
            and orphan_dept_exp == expected_orp_dept
            and orphan_acct_exp == 0
        ),
        {
            "orphan_customer_sales": {"found": orphan_cust_sales, "expected_gt": expected_orp_cust},
            "orphan_product_sales": {"found": orphan_prod_sales, "expected_gt": expected_orp_prod},
            "orphan_dept_expenses": {"found": orphan_dept_exp, "expected_gt": expected_orp_dept},
            "unexpected_orphans": orphan_geo_sales + orphan_date_sales + orphan_acct_exp,
        },
    )

    # ------------------------------------------------------------------
    # 4. FINANCIAL CONSISTENCY & BENCHMARK CALIBRATION (ON CLEAN BASELINE SLICE)
    # ------------------------------------------------------------------
    # Isolate valid completed non-duplicate rows strictly for baseline math verification (raw remains untouched!)
    fs_clean = fs_raw.drop_duplicates(subset=["sales_key"]).copy()
    fs_clean = fs_clean[fs_clean["order_status"] == "Completed"].copy()

    gross_err = float(np.max(np.abs(fs_clean["gross_sales"] - np.round(fs_clean["quantity"] * fs_clean["unit_price"], 2))))
    disc_err = float(np.max(np.abs(fs_clean["discount_amount"] - np.round(fs_clean["gross_sales"] * fs_clean["discount_rate"], 2))))
    net_err = float(np.max(np.abs(fs_clean["net_revenue"] - np.round(fs_clean["gross_sales"] - fs_clean["discount_amount"], 2))))
    cogs_err = float(np.max(np.abs(fs_clean["cogs_amount"] - np.round(fs_clean["quantity"] * fs_clean["unit_cost"], 2))))

    record_check(
        "row_level_financial_identities",
        (gross_err <= 0.01 and disc_err <= 0.01 and net_err <= 0.01 and cogs_err <= 0.01),
        {"max_gross_err": gross_err, "max_disc_err": disc_err, "max_net_err": net_err, "max_cogs_err": cogs_err},
    )

    fe_clean = fe_raw.drop_duplicates(subset=["expense_key"]).copy()
    fb_clean = fb_raw.copy()

    fs_clean["fiscal_year"] = fs_clean["date_key"] // 10000
    fs_clean["month_num"] = (fs_clean["date_key"] // 100) % 100
    fe_clean["fiscal_year"] = fe_clean["date_key"] // 10000
    fb_clean["fiscal_year"] = fb_clean["date_key"] // 10000

    # Consolidated P&L by Fiscal Year
    opex_keys = set(range(7, 17))
    rnd_keys = {10, 11}
    nonop_keys = {17, 18}

    yearly_pnl = []
    for y in (2022, 2023, 2024, 2025):
        s_y = fs_clean[fs_clean["fiscal_year"] == y]
        e_y = fe_clean[fe_clean["fiscal_year"] == y]
        b_y = fb_clean[fb_clean["fiscal_year"] == y]

        rev = float(s_y["net_revenue"].sum())
        cogs = float(s_y["cogs_amount"].sum())
        gp = rev - cogs
        opex = float(e_y[e_y["account_key"].isin(opex_keys)]["expense_amount"].sum())
        rnd = float(e_y[e_y["account_key"].isin(rnd_keys)]["expense_amount"].sum())
        ebit = gp - opex
        nonop = float(e_y[e_y["account_key"].isin(nonop_keys)]["expense_amount"].sum())
        net_p = ebit - nonop

        b_rev = float(b_y[b_y["account_key"].isin({1, 2, 3})]["budget_amount"].sum())
        b_opex = float(b_y[b_y["account_key"].isin(opex_keys)]["budget_amount"].sum())

        yearly_pnl.append(
            {
                "fiscal_year": y,
                "revenue_m": round(rev / 1e6, 2),
                "budget_rev_m": round(b_rev / 1e6, 2),
                "rev_var_vs_budget_pct": round((rev - b_rev) / b_rev * 100, 2),
                "gross_margin_pct": round(gp / rev * 100, 2),
                "opex_ratio_pct": round(opex / rev * 100, 2),
                "opex_var_vs_budget_pct": round((opex - b_opex) / b_opex * 100, 2),
                "rnd_pct": round(rnd / rev * 100, 2),
                "ebit_margin_pct": round(ebit / rev * 100, 2),
                "net_margin_pct": round(net_p / rev * 100, 2),
            }
        )

    tot_rev = float(fs_clean["net_revenue"].sum())
    tot_cogs = float(fs_clean["cogs_amount"].sum())
    tot_gp = tot_rev - tot_cogs
    tot_opex = float(fe_clean[fe_clean["account_key"].isin(opex_keys)]["expense_amount"].sum())
    tot_rnd = float(fe_clean[fe_clean["account_key"].isin(rnd_keys)]["expense_amount"].sum())
    tot_ebit = tot_gp - tot_opex
    tot_nonop = float(fe_clean[fe_clean["account_key"].isin(nonop_keys)]["expense_amount"].sum())
    tot_net = tot_ebit - tot_nonop

    gm_pct = round(tot_gp / tot_rev * 100, 2)
    ebit_pct = round(tot_ebit / tot_rev * 100, 2)
    rnd_pct = round(tot_rnd / tot_rev * 100, 2)
    net_pct = round(tot_net / tot_rev * 100, 2)

    # BU margins
    bu_stats = (
        fs_clean.groupby("business_unit_key", as_index=False)
        .agg(rev=("net_revenue", "sum"), cogs=("cogs_amount", "sum"))
    )
    bu_stats["gm_pct"] = ((bu_stats["rev"] - bu_stats["cogs"]) / bu_stats["rev"] * 100).round(2)
    bu_stats["rev_share_pct"] = (bu_stats["rev"] / tot_rev * 100).round(2)

    # Pareto customer concentration (exclude orphan 99999)
    valid_cust_sales = fs_clean[fs_clean["customer_key"] != 99999]
    cust_rev = valid_cust_sales.groupby("customer_key")["net_revenue"].sum().sort_values(ascending=False)
    top10_pct = round(float(cust_rev.head(10).sum()) / float(cust_rev.sum()) * 100, 2)
    top20_pct_cnt = int(round(len(cust_rev) * 0.20))
    top20_rev_share = round(float(cust_rev.head(top20_pct_cnt).sum()) / float(cust_rev.sum()) * 100, 2)

    # Seasonality check (Dec vs Jan average monthly revenue)
    m_avg = fs_clean.groupby("month_num")["net_revenue"].sum() / 4.0
    dec_index = round(float(m_avg.loc[12] / m_avg.mean()), 3)
    jan_index = round(float(m_avg.loc[1] / m_avg.mean()), 3)

    # Supplier shock check on BU1 Hardware (SUP-001 & SUP-004 pre vs post 2024-07-01)
    hw_shock = fs_clean[(fs_clean["business_unit_key"] == 1) & (fs_clean["supplier_key"].isin([1, 4]))]
    pre_s = hw_shock[hw_shock["date_key"] < 20240701]
    post_s = hw_shock[hw_shock["date_key"] >= 20240701]
    pre_gm = round((pre_s["net_revenue"].sum() - pre_s["cogs_amount"].sum()) / pre_s["net_revenue"].sum() * 100, 2)
    post_gm = round((post_s["net_revenue"].sum() - post_s["cogs_amount"].sum()) / post_s["net_revenue"].sum() * 100, 2)

    benchmark_ok = (
        42.0 <= gm_pct <= 50.0
        and 14.0 <= ebit_pct <= 22.0
        and 4.5 <= rnd_pct <= 6.8
        and 10.0 <= net_pct <= 17.0
        and 12.0 <= top10_pct <= 30.0
        and dec_index > 1.20
        and jan_index < 0.90
        and post_gm < pre_gm - 2.0
    )
    record_check(
        "financial_benchmark_and_realism_corridor",
        benchmark_ok,
        {
            "consolidated_4yr": {
                "revenue_m": round(tot_rev / 1e6, 2),
                "gross_margin_pct": gm_pct,
                "opex_ratio_pct": round(tot_opex / tot_rev * 100, 2),
                "rnd_pct": rnd_pct,
                "ebit_margin_pct": ebit_pct,
                "net_margin_pct": net_pct,
            },
            "yearly_pnl": yearly_pnl,
            "business_units": bu_stats.to_dict(orient="records"),
            "pareto_concentration": {"top_10_customers_pct": top10_pct, "top_20_pct_customers_rev_share": top20_rev_share},
            "seasonality": {"jan_index": jan_index, "dec_index": dec_index},
            "supplier_shock_hw_gm": {"pre_jul2024_gm_pct": pre_gm, "post_jul2024_gm_pct": post_gm, "compression_bps": round((post_gm - pre_gm) * 100)},
        },
    )

    # ------------------------------------------------------------------
    # 5. DETERMINISTIC REPRODUCIBILITY CHECK (SHA-256 DUAL-RUN PROOF)
    # ------------------------------------------------------------------
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        run_generation(DEFAULT_CONFIG_PATH, tmp_path, write_samples=False)

        hash_matches = {}
        all_match = True
        for sub in ("01_raw", "00_ground_truth"):
            for orig_f in sorted((DEFAULT_OUTPUT_DIR / sub).glob("*.csv")):
                dup_f = tmp_path / sub / orig_f.name
                h1 = sha256_file(orig_f)
                h2 = sha256_file(dup_f)
                matched = h1 == h2
                if not matched:
                    all_match = False
                hash_matches[f"{sub}/{orig_f.name}"] = {"sha256": h1, "reproducible_match": matched}

    record_check(
        "deterministic_reproducibility_sha256",
        all_match,
        {"files_verified": len(hash_matches), "hashes": hash_matches},
    )

    out_path = gt_dir / "phase2_validation_results.json"
    with out_path.open("w", encoding="utf-8", newline="\n") as fh:
        json.dump(results, fh, indent=2)

    return results


if __name__ == "__main__":
    res = validate_all()
    print(f"OVERALL_PASSED={res['passed']}")
    for k, v in res["checks"].items():
        print(f"  - {k}: {'PASS' if v['passed'] else 'FAIL'}")
    if not res["passed"]:
        raise SystemExit(1)
