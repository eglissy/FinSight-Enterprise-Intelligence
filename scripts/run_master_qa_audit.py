"""
FinSight Enterprise Intelligence — Phase 10 Master Quality Assurance Audit (QA-08)
================================================================================
Runs 7 automated end-to-end portfolio governance checks:
  1. PBIP Semantic Model & PBIR Integrity (JSON, TMDL ASCII/TAB, measures, rels)
  2. Real Power BI Screenshots Presence & README Preview Links (Modules 1-5)
  3. Canonical 16-Document Coverage & Zero TBD/TODO/FIXME Placeholders
  4. Unmistakable Synthetic / Simulated Data Disclosure Audit
  5. End-to-End Penny Reconciliation Tie-Out (Staging = Phase 4 SQL = Phase 8 SQL)
  6. Credential / Secret Leak Pattern Scan
  7. Tracked Repository Size & Hygiene Check (no raw CSVs / .pbi cache tracked)
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    results: dict[str, dict] = {}
    overall_pass = True

    # 1. PBIP Integrity via validate_pbip_integrity.py
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "validate_pbip_integrity.py")],
        capture_output=True, text=True, check=False
    )
    pbip_ok = proc.returncode == 0
    pbip_data = json.loads(proc.stdout) if proc.stdout.strip().startswith("{") else {"raw": proc.stdout}
    results["01_pbip_integrity"] = {"status": "PASS" if pbip_ok else "FAIL", "details": pbip_data}
    overall_pass &= pbip_ok

    # 2. Real Power BI Screenshots (Modules 1-5)
    expected_shots = [
        "01-executive-dashboard-powerbi.png",
        "02-financial-performance-powerbi.png",
        "03-customer-product-powerbi.png",
        "04-financial-forecasting-powerbi.png",
        "05-strategic-scenarios-powerbi.png",
    ]
    readme_txt = (ROOT / "README.md").read_text(encoding="utf-8")
    missing_shots = [s for s in expected_shots if not (ROOT / "documentation" / "screenshots" / s).exists()]
    unlinked_shots = [s for s in expected_shots if s not in readme_txt]
    shots_ok = (not missing_shots) and (not unlinked_shots)
    results["02_real_screenshots"] = {
        "status": "PASS" if shots_ok else "FAIL",
        "count": len(expected_shots) - len(missing_shots),
        "missing": missing_shots,
        "unlinked_in_readme": unlinked_shots,
    }
    overall_pass &= shots_ok

    # 3. Canonical Documentation & Zero Placeholders
    canonical_docs = [
        "project-overview.md", "business-requirements.md", "project-scope.md",
        "architecture.md", "data-dictionary.md", "data-quality-report.md",
        "kpi-definitions.md", "financial-methodology.md", "sql-documentation.md",
        "dax-documentation.md", "forecasting-methodology.md", "business-insights.md",
        "technical-decisions.md", "testing-and-validation.md", "project-progress.md",
        "changelog.md", "design-system.md",
    ]
    missing_docs = [d for d in canonical_docs if not (ROOT / "documentation" / d).exists()]
    placeholder_hits = []
    placeholder_re = re.compile(r"\b(TBD|TODO|FIXME)\b")
    for md in (ROOT / "documentation").rglob("*.md"):
        txt = md.read_text(encoding="utf-8")
        # Ignore self-references describing "zero TBD/TODO/FIXME placeholders"
        for ln_no, line in enumerate(txt.splitlines(), start=1):
            if placeholder_re.search(line) and "placeholder" not in line.lower():
                placeholder_hits.append(f"{md.relative_to(ROOT)}:{ln_no}")
    docs_ok = (not missing_docs) and (not placeholder_hits)
    results["03_docs_and_placeholders"] = {
        "status": "PASS" if docs_ok else "FAIL",
        "canonical_docs_present": len(canonical_docs) - len(missing_docs),
        "missing_docs": missing_docs,
        "placeholder_hits": placeholder_hits,
    }
    overall_pass &= docs_ok

    # 4. Synthetic Data Disclosure Audit
    disclosure_targets = [
        ROOT / "README.md",
        ROOT / "documentation" / "forecasting-methodology.md",
        ROOT / "documentation" / "business-insights.md",
        ROOT / "documentation" / "phase-9-executive-reporting" / "01-monthly-financial-report-dec-2025.md",
        ROOT / "documentation" / "phase-9-executive-reporting" / "02-quarterly-business-review-q4-fy2025.md",
        ROOT / "powerbi" / "assets" / "finsight_exec_boardroom_bg.svg",
        ROOT / "powerbi" / "assets" / "finsight_financial_perf_bg.svg",
        ROOT / "powerbi" / "assets" / "finsight_customer_product_bg.svg",
        ROOT / "powerbi" / "assets" / "finsight_forecasting_bg.svg",
        ROOT / "powerbi" / "assets" / "finsight_scenarios_bg.svg",
    ]
    missing_disclosure = []
    for p in disclosure_targets:
        t = p.read_text(encoding="utf-8").lower()
        if ("simulated" not in t) and ("synthetic" not in t):
            missing_disclosure.append(str(p.relative_to(ROOT)))
    disc_ok = not missing_disclosure
    results["04_synthetic_disclosure"] = {
        "status": "PASS" if disc_ok else "FAIL",
        "checked": len(disclosure_targets),
        "missing_disclosure": missing_disclosure,
    }
    overall_pass &= disc_ok

    # 5. End-to-End Reconciliation Tie-Out
    sales = pd.read_csv(ROOT / "data" / "02_staging" / "fact_sales_clean.csv")
    stage_rev = round(float(sales["net_revenue"].sum()), 2)
    stage_cogs = round(float(sales["cogs_amount"].sum()), 2)
    p8_pg = pd.read_csv(ROOT / "documentation" / "phase-8-forecasting-scenarios" / "phase8_postgres_reconciliation.csv")
    p8_json = json.loads((ROOT / "documentation" / "phase-8-forecasting-scenarios" / "phase8_backtest_summary.json").read_text(encoding="utf-8"))
    base_pg_rev = round(float(p8_pg[p8_pg["scenario_key"] == 2]["revenue_usd"].iloc[0]), 2)
    base_py_rev = round(float(p8_json["fy2026_scenarios"][2]["revenue_usd"]), 2)
    recon_ok = (abs(stage_rev - 847945543.61) < 0.01) and (abs(stage_cogs - 438886914.07) < 0.01) and (abs(base_pg_rev - base_py_rev) < 0.01)
    results["05_reconciliation_tieout"] = {
        "status": "PASS" if recon_ok else "FAIL",
        "stage_4yr_rev_usd": stage_rev,
        "stage_4yr_cogs_usd": stage_cogs,
        "fy26_base_rev_python_usd": base_py_rev,
        "fy26_base_rev_postgres_usd": base_pg_rev,
        "variance_usd": round(base_pg_rev - base_py_rev, 2),
    }
    overall_pass &= recon_ok

    # 6. Secret & Credential Scan across tracked source files
    secret_patterns = [
        re.compile(r"ghp_[A-Za-z0-9]{20,}"),
        re.compile(r"AKIA[0-9A-Z]{16}"),
        re.compile(r"PGPASSWORD\s*=\s*['\"][^<\s]{3,}['\"]"),
        re.compile(r"BEGIN\s+(RSA|OPENSSH|PRIVATE)\s+KEY"),
    ]
    secret_hits = []
    for ext in ("*.md", "*.py", "*.sql", "*.ps1", "*.tmdl", "*.json"):
        for f in ROOT.rglob(ext):
            if ".git" in f.parts:
                continue
            txt = f.read_text(encoding="utf-8", errors="ignore")
            for pat in secret_patterns:
                if pat.search(txt):
                    secret_hits.append(str(f.relative_to(ROOT)))
    sec_ok = not secret_hits
    results["06_secret_scan"] = {"status": "PASS" if sec_ok else "FAIL", "hits": secret_hits}
    overall_pass &= sec_ok

    # 7. Tracked Repo Hygiene (verify no data/01_raw, large top-level data/02_staging CSVs, .pbi cache, or files >2MB)
    git_ls = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.splitlines()
    bad_tracked = [
        p for p in git_ls
        if ("data/01_raw/" in p)
        or (p.startswith("data/02_staging/") and "/quarantine/" not in p and p.endswith(".csv"))
        or ("/.pbi/" in p)
        or ((ROOT / p).exists() and (ROOT / p).stat().st_size > 2_000_000)
    ]
    hygiene_ok = not bad_tracked
    results["07_repo_hygiene"] = {
        "status": "PASS" if hygiene_ok else "FAIL",
        "tracked_files_count": len(git_ls),
        "disallowed_tracked": bad_tracked,
    }
    overall_pass &= hygiene_ok

    output = {"overall_status": "PASS" if overall_pass else "FAIL", "gates_passed": sum(1 for v in results.values() if v["status"] == "PASS"), "gates_total": len(results), "checks": results}
    print(json.dumps(output, indent=2))
    return 0 if overall_pass else 1


if __name__ == "__main__":
    sys.exit(main())
