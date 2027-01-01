"""
FinSight Enterprise Intelligence — NEXORA GLOBAL Deterministic ERP Data Generator
=================================================================================
DATA CLASSIFICATION: SIMULATED / SYNTHETIC PORTFOLIO DATA (BENCHMARK-CALIBRATED)

Generates reproducible (seed=42), financially coherent multinational ERP datasets
calibrated to publicly filed industrial-technology industry benchmarks:
  - Schneider Electric SE (2024 URD, Mar 26, 2025)
  - Rockwell Automation, Inc. (FY2024 Form 10-K, Nov 12, 2024)
  - Honeywell International Inc. (2024 Form 10-K, Feb 2025)

Outputs:
  - Immutable raw CSV files in <out_dir>/01_raw/
  - Separate Anomaly Ground-Truth Log in <out_dir>/00_ground_truth/
  - Small 50-row sample CSV previews in <out_dir>/samples/ (for GitHub inspection)

Usage:
  python scripts/generate_nexora_erp_data.py
  python scripts/generate_nexora_erp_data.py --output-dir <custom_dir>
"""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG_PATH = ROOT_DIR / "scripts" / "generator_config.json"
DEFAULT_OUTPUT_DIR = ROOT_DIR / "data"


def load_config(config_path: Path) -> dict[str, Any]:
    with config_path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def build_dim_date(years: list[int]) -> pd.DataFrame:
    start = f"{min(years)}-01-01"
    end = f"{max(years)}-12-31"
    dates = pd.date_range(start=start, end=end, freq="D")
    df = pd.DataFrame({"full_date": dates})
    df["date_key"] = df["full_date"].dt.strftime("%Y%m%d").astype(int)
    df["fiscal_year"] = df["full_date"].dt.year
    df["fiscal_quarter"] = df["full_date"].dt.quarter
    df["quarter_label"] = "Q" + df["fiscal_quarter"].astype(str) + " FY" + df["fiscal_year"].astype(str)
    df["month_num"] = df["full_date"].dt.month
    df["month_name"] = df["full_date"].dt.strftime("%B")
    df["month_short"] = df["full_date"].dt.strftime("%b")
    df["year_month"] = df["full_date"].dt.strftime("%Y-%m")
    df["is_month_start"] = df["full_date"].dt.is_month_start
    df["is_quarter_end"] = df["full_date"].dt.is_quarter_end
    df["is_weekend"] = df["full_date"].dt.dayofweek >= 5
    df["full_date"] = df["full_date"].dt.strftime("%Y-%m-%d")
    cols = [
        "date_key",
        "full_date",
        "fiscal_year",
        "fiscal_quarter",
        "quarter_label",
        "month_num",
        "month_name",
        "month_short",
        "year_month",
        "is_month_start",
        "is_quarter_end",
        "is_weekend",
    ]
    return df[cols]


def build_dim_geography(cfg: dict[str, Any]) -> pd.DataFrame:
    rows = []
    for c in cfg["countries"]:
        rows.append(
            {
                "geography_key": c["key"],
                "country_code": c["code"],
                "country_name": c["name"],
                "region_name": c["region"],
                "market_tier": c["tier"],
                "reporting_currency": cfg["reporting_currency"],
            }
        )
    return pd.DataFrame(rows)


def build_dim_business_unit(cfg: dict[str, Any]) -> pd.DataFrame:
    rows = []
    for bu in cfg["business_units"]:
        rows.append(
            {
                "business_unit_key": bu["key"],
                "bu_code": bu["code"],
                "bu_name": bu["name"],
                "target_gross_margin_pct": bu["target_gm_pct"],
            }
        )
    return pd.DataFrame(rows)


def build_dim_department(cfg: dict[str, Any]) -> pd.DataFrame:
    rows = []
    for d in cfg["departments"]:
        rows.append(
            {
                "department_key": d["key"],
                "dept_code": d["code"],
                "dept_name": d["name"],
                "cost_center_type": d["type"],
            }
        )
    return pd.DataFrame(rows)


def build_dim_account() -> pd.DataFrame:
    accounts = [
        (1, "4000", "Hardware & Devices Revenue", "Revenue", "Product Revenue", "Variable", None, 10),
        (2, "4100", "Enterprise Software & Cloud Revenue", "Revenue", "Subscription & License", "Variable", None, 20),
        (3, "4200", "Aftermarket Parts & Services Revenue", "Revenue", "Service Revenue", "Variable", None, 30),
        (4, "5000", "Hardware Cost of Goods Sold", "COGS", "Direct Materials & Mfg", "Variable", None, 40),
        (5, "5100", "Cloud Hosting & Delivery COGS", "COGS", "Cloud & Delivery", "Variable", None, 50),
        (6, "5200", "Parts & Field Service COGS", "COGS", "Service Delivery", "Variable", None, 60),
        (7, "6100", "Sales & Commercial Payroll", "Operating Expenses", "Payroll & Benefits", "Semi-Variable", 1, 70),
        (8, "6150", "Sales Commissions & Travel", "Operating Expenses", "Commercial Variable", "Variable", 1, 80),
        (9, "6200", "Marketing Campaigns & Demand Gen", "Operating Expenses", "Marketing", "Variable", 2, 90),
        (10, "6300", "R&D Engineering & Product Dev", "Operating Expenses", "R&D Payroll", "Fixed", 3, 100),
        (11, "6350", "R&D Cloud & Testing Lab", "Operating Expenses", "R&D Infrastructure", "Semi-Variable", 3, 110),
        (12, "6400", "Supply Chain & Logistics Ops", "Operating Expenses", "Logistics & Ops", "Semi-Variable", 4, 120),
        (13, "6450", "Facilities & Plant Support", "Operating Expenses", "Facilities", "Fixed", 4, 130),
        (14, "6500", "Finance, Audit & Legal", "Operating Expenses", "Finance & Compliance", "Fixed", 5, 140),
        (15, "6600", "HR, Talent & Corporate G&A", "Operating Expenses", "General & Admin", "Fixed", 6, 150),
        (16, "6650", "Corporate IT & Enterprise Systems", "Operating Expenses", "Enterprise IT", "Fixed", 6, 160),
        (17, "7100", "Net Interest Expense", "Non-Operating & Tax", "Financing", "Fixed", 5, 170),
        (18, "7200", "Corporate Income Tax Expense", "Non-Operating & Tax", "Income Tax", "Variable", 5, 180),
    ]
    return pd.DataFrame(
        accounts,
        columns=[
            "account_key",
            "account_code",
            "account_name",
            "statement_section",
            "expense_category",
            "cost_behavior",
            "default_department_key",
            "display_order",
        ],
    )


def build_dim_scenario() -> pd.DataFrame:
    return pd.DataFrame(
        [
            (1, "Actual", "ERP Historical Actuals"),
            (2, "Base Case", "Statistical Forecast Baseline (Phase 8)"),
            (3, "Best Case", "Upside Strategic Scenario (Phase 8)"),
            (4, "Worst Case", "Downside Stress Scenario (Phase 8)"),
        ],
        columns=["scenario_key", "scenario_name", "model_version"],
    )


def build_dim_supplier(rng: np.random.Generator) -> pd.DataFrame:
    supplier_specs = [
        ("Apex Semiconductor Systems", "APAC", "Strategic", 28),
        ("RheinWerk Precision Controls", "EMEA", "Strategic", 21),
        ("Midwest Alloy & Enclosures", "North America", "Strategic", 18),
        ("Kuroda Micro-Actuators Corp", "APAC", "Strategic", 32),
        ("Nordic Power Modules AB", "EMEA", "Preferred", 24),
        ("Pacific Sensor Fabrication", "APAC", "Preferred", 26),
        ("Great Lakes Industrial Wiring", "North America", "Preferred", 14),
        ("Bavaria Optical Components", "EMEA", "Preferred", 19),
        ("Stratos Cloud Infrastructure", "North America", "Strategic", 2),
        ("EuroGrid Cloud Hosting GmbH", "EMEA", "Strategic", 2),
        ("Kansai Edge Compute Services", "APAC", "Preferred", 3),
        ("Vertex Security & Telemetry APIs", "North America", "Preferred", 1),
        ("Helvetia Calibration Labs", "EMEA", "Preferred", 12),
        ("Ontario Industrial Packaging", "North America", "Regional", 10),
        ("Thames Precision Bearings Ltd", "EMEA", "Regional", 16),
        ("Lyon Robotics Sub-Assemblies", "EMEA", "Preferred", 22),
        ("Sydney Field Spares Logistics", "APAC", "Regional", 11),
        ("Rotterdam Port Distribution", "EMEA", "Preferred", 9),
        ("Texas Thermal Management Co", "North America", "Regional", 15),
        ("Osaka Precision Fasteners", "APAC", "Regional", 17),
        ("Benelux Control Panels BV", "EMEA", "Regional", 14),
        ("Cascade Embedded Firmware", "North America", "Preferred", 5),
        ("Melbourne Industrial Seals", "APAC", "Regional", 13),
        ("Alpine Diagnostics Hardware", "EMEA", "Preferred", 20),
    ]
    rows = []
    for idx, (name, region, tier, lead) in enumerate(supplier_specs, start=1):
        rows.append(
            {
                "supplier_key": idx,
                "supplier_id": f"SUP-{idx:03d}",
                "supplier_name": name,
                "supplier_region": region,
                "supplier_tier": tier,
                "lead_time_days": int(lead),
            }
        )
    return pd.DataFrame(rows)


def build_dim_product(cfg: dict[str, Any], rng: np.random.Generator) -> pd.DataFrame:
    # 48 realistic B2B industrial-tech SKUs (16 per BU across 9 categories)
    catalog = [
        # BU 1: Industrial Hardware & Smart Devices (16 SKUs)
        (1, "Smart PLC Controllers", "NexCore PLC-400 Controller", 1, 2450.00),
        (1, "Smart PLC Controllers", "NexCore PLC-800 Pro Controller", 1, 4850.00),
        (1, "Smart PLC Controllers", "NexCore Compact Edge PLC", 2, 1420.00),
        (1, "Smart PLC Controllers", "NexCore Redundant Safety PLC", 2, 6200.00),
        (1, "Industrial IoT Sensors", "VibraSense Tri-Axis Sensor", 6, 480.00),
        (1, "Industrial IoT Sensors", "ThermoGrid IR Array Module", 8, 790.00),
        (1, "Industrial IoT Sensors", "FlowPulse Ultrasonic Meter", 2, 1180.00),
        (1, "Industrial IoT Sensors", "PressGuard Smart Transducer", 6, 620.00),
        (1, "Power & Drive Systems", "VoltDrive VFD-15kW Inverter", 5, 1950.00),
        (1, "Power & Drive Systems", "VoltDrive VFD-50kW Heavy Duty", 5, 4400.00),
        (1, "Power & Drive Systems", "GridShield Smart Breaker Panel", 3, 3150.00),
        (1, "Power & Drive Systems", "ServoAxis Precision Actuator", 4, 2680.00),
        (1, "Power & Drive Systems", "ServoAxis High-Torque Drive", 4, 3890.00),
        (1, "Industrial Gateways", "EdgeLink 5G IIoT Gateway", 1, 1340.00),
        (1, "Industrial Gateways", "EdgeLink Rugged Plant Switch", 7, 960.00),
        (1, "Industrial Gateways", "NexVision HMI 15-Inch Panel", 4, 2150.00),
        # BU 2: Enterprise Software & Cloud Solutions (16 SKUs)
        (2, "SCADA & Plant Control", "NexOS SCADA Enterprise Seat", 9, 4200.00),
        (2, "SCADA & Plant Control", "NexOS Multi-Site Command License", 9, 11800.00),
        (2, "SCADA & Plant Control", "NexOS Historian Data Engine", 10, 6500.00),
        (2, "SCADA & Plant Control", "NexOS Batch Automation Suite", 10, 8400.00),
        (2, "Predictive Analytics Cloud", "NexCloud Asset Health Annual", 9, 5400.00),
        (2, "Predictive Analytics Cloud", "NexCloud Energy Optimizer Pro", 10, 7200.00),
        (2, "Predictive Analytics Cloud", "NexCloud Digital Twin Module", 9, 14500.00),
        (2, "Predictive Analytics Cloud", "NexCloud Fleet Telemetry Pack", 11, 3600.00),
        (2, "OT Cybersecurity", "ShieldOT Network Monitor", 12, 4900.00),
        (2, "OT Cybersecurity", "ShieldOT Zero-Trust Gateway Lic", 12, 6800.00),
        (2, "OT Cybersecurity", "ShieldOT Compliance Audit Suite", 12, 3900.00),
        (2, "OT Cybersecurity", "ShieldOT Endpoint Defense 50-Node", 11, 5200.00),
        (2, "Developer & Edge APIs", "NexAPI Enterprise Connector", 22, 2200.00),
        (2, "Developer & Edge APIs", "NexAPI ERP Integration Bridge", 22, 4600.00),
        (2, "Developer & Edge APIs", "NexEdge Firmware OTA Manager", 11, 2950.00),
        (2, "Developer & Edge APIs", "NexCloud Sandbox Dev Tier", 9, 1450.00),
        # BU 3: Aftermarket Parts & Technical Services (16 SKUs)
        (3, "Replacement Components", "Spare Power Supply Module 24V", 19, 310.00),
        (3, "Replacement Components", "Precision Bearing Rebuild Kit", 15, 440.00),
        (3, "Replacement Components", "Industrial Seal & Gasket Pack", 23, 210.00),
        (3, "Replacement Components", "PLC I/O Expansion Cartridge", 21, 590.00),
        (3, "Replacement Components", "Cooling Fan & Thermal Assembly", 19, 380.00),
        (3, "Replacement Components", "Actuator Calibration Sensor Kit", 13, 720.00),
        (3, "Maintenance Contracts", "Bronze Annual Preventive SLA", 18, 1650.00),
        (3, "Maintenance Contracts", "Silver 24x7 Remote Support SLA", 18, 3400.00),
        (3, "Maintenance Contracts", "Gold On-Site Rapid Response SLA", 17, 6800.00),
        (3, "Maintenance Contracts", "Platinum Mission-Critical SLA", 16, 10500.00),
        (3, "Field Engineering", "On-Site Commissioning Day Pack", 13, 2400.00),
        (3, "Field Engineering", "Factory Calibration & Audit", 13, 1950.00),
        (3, "Field Engineering", "Legacy Control Retrofit Package", 16, 5600.00),
        (3, "Field Engineering", "Emergency Breakdown Dispatch", 17, 1480.00),
        (3, "Training & Certification", "Operator Certification Workshop", 14, 920.00),
        (3, "Training & Certification", "Site Automation Engineer Bootcamp", 24, 1850.00),
    ]
    bu_map = {bu["key"]: bu for bu in cfg["business_units"]}
    rows = []
    for idx, (bu_key, cat, name, sup_key, list_price) in enumerate(catalog, start=1):
        lo, hi = bu_map[bu_key]["cogs_ratio_range"]
        # Deliberate realistic SKU margin dispersion inside BU corridor
        cogs_ratio = float(rng.uniform(lo, hi))
        std_cost = round(list_price * cogs_ratio, 2)
        rows.append(
            {
                "product_key": idx,
                "sku_code": f"NX-{bu_map[bu_key]['code'].split('-')[1]}-{idx:03d}",
                "product_name": name,
                "category": cat,
                "business_unit_key": bu_key,
                "supplier_key": sup_key,
                "list_price": round(list_price, 2),
                "standard_unit_cost": std_cost,
            }
        )
    return pd.DataFrame(rows)


def build_dim_customer(cfg: dict[str, Any], rng: np.random.Generator) -> tuple[pd.DataFrame, np.ndarray]:
    industries = [
        "Automotive Manufacturing",
        "Energy & Utilities",
        "Semiconductors & Electronics",
        "Pharmaceuticals & Life Sciences",
        "Food & Beverage Processing",
        "Aerospace & Defense",
        "Logistics & Warehousing",
        "Chemicals & Materials",
        "Data Centers & Infrastructure",
        "Metals & Mining",
    ]
    prefixes = [
        "Apex", "Vanguard", "Nordic", "Summit", "Meridian", "Atlas", "Helios", "Kestrel",
        "Solstice", "Orion", "Titan", "Cobalt", "Aurelia", "Stratos", "Pacific", "Continental",
        "Rhein", "Thames", "Alba", "Kyoto", "Boreal", "Caspian", "Veridian", "Quantum",
        "Argon", "Halcyon", "Kinetix", "Vortex", "Ironclad", "Crestline", "Pinnacle", "Sterling",
    ]
    suffixes = [
        "Industries", "Manufacturing", "Systems", "Holdings", "Energy", "Automation",
        "Dynamics", "Technologies", "Group", "Engineering", "Logistics", "Solutions",
        "Materials", "Corp", "Precision", "Works",
    ]
    country_keys = np.array([c["key"] for c in cfg["countries"]])
    country_weights = np.array([c["weight"] for c in cfg["countries"]], dtype=float)
    country_weights /= country_weights.sum()

    rows = []
    weights_all = []
    cust_key = 1
    for seg in cfg["customer_config"]["segments"]:
        count = seg["count"]
        alpha = seg["pareto_alpha"]
        seg_share = seg["revenue_share_target"]
        # Pareto-distributed account weights inside segment for realistic B2B concentration
        raw_w = (rng.pareto(alpha, size=count) + 1.0)
        # Boost top 10 enterprise accounts cleanly so Top-10 sits right in ~18-23% enterprise band
        if seg["name"] == "Enterprise":
            raw_w = np.sort(raw_w)[::-1]
            top_boost = np.linspace(1.75, 1.15, 10)
            raw_w[:10] *= top_boost
        seg_w = (raw_w / raw_w.sum()) * seg_share

        geo_choices = rng.choice(country_keys, size=count, p=country_weights)
        ind_choices = rng.choice(industries, size=count)
        acq_days = rng.integers(0, 365 * 6, size=count)
        base_acq = pd.Timestamp("2019-01-01")

        for i in range(count):
            p_name = prefixes[(cust_key * 7 + i * 3) % len(prefixes)]
            s_name = suffixes[(cust_key * 5 + i * 11) % len(suffixes)]
            cname = f"{p_name} {s_name} #{cust_key:04d}"
            acq_date = (base_acq + pd.Timedelta(days=int(acq_days[i]))).strftime("%Y-%m-%d")
            rows.append(
                {
                    "customer_key": cust_key,
                    "customer_id": f"CUST-{cust_key:05d}",
                    "customer_name": cname,
                    "segment": seg["name"],
                    "industry": str(ind_choices[i]),
                    "primary_geography_key": int(geo_choices[i]),
                    "acquisition_date": acq_date,
                }
            )
            weights_all.append(float(seg_w[i]))
            cust_key += 1

    df = pd.DataFrame(rows)
    w_arr = np.array(weights_all, dtype=float)
    w_arr /= w_arr.sum()
    return df, w_arr


def generate_clean_fact_sales(
    cfg: dict[str, Any],
    dim_date: pd.DataFrame,
    dim_geo: pd.DataFrame,
    dim_product: pd.DataFrame,
    dim_customer: pd.DataFrame,
    customer_weights: np.ndarray,
    rng: np.random.Generator,
) -> pd.DataFrame:
    years = cfg["fiscal_years_historical"]
    seasonality = {int(k): float(v) for k, v in cfg["seasonality_indices"].items()}
    target_rev_map = {int(k): float(v) for k, v in cfg["target_annual_revenue_usd"].items()}
    total_target_rows = int(cfg["target_clean_sales_rows"])

    # Allocate rows across 48 months proportionally to annual target revenue * seasonality
    month_specs = []
    for y in years:
        ann_rev = target_rev_map[y]
        # Subtle realistic AR(1)-style monthly macro noise (+-3%)
        m_noises = rng.normal(1.0, 0.025, size=12)
        m_noises = np.clip(m_noises, 0.93, 1.07)
        raw_weights = np.array([seasonality[m] * m_noises[m - 1] for m in range(1, 13)])
        raw_weights /= raw_weights.sum()
        for m in range(1, 13):
            month_specs.append((y, m, ann_rev * raw_weights[m - 1]))

    total_rev_4yr = sum(x[2] for x in month_specs)
    row_allocs = [max(1000, int(round(total_target_rows * (x[2] / total_rev_4yr)))) for x in month_specs]
    # Adjust final month so clean total equals exact target_clean_sales_rows
    row_allocs[-1] += total_target_rows - sum(row_allocs)

    # Pre-index dates per (year, month) with B2B weekday weighting (94% weekday, 6% weekend)
    hist_dates = dim_date[dim_date["fiscal_year"].isin(years)].copy()
    date_pools: dict[tuple[int, int], tuple[np.ndarray, np.ndarray, np.ndarray]] = {}
    for (y, m), grp in hist_dates.groupby(["fiscal_year", "month_num"]):
        d_keys = grp["date_key"].to_numpy()
        d_strs = grp["full_date"].to_numpy()
        is_wknd = grp["is_weekend"].to_numpy()
        w = np.where(is_wknd, 0.16, 1.0)
        w = w / w.sum()
        date_pools[(int(y), int(m))] = (d_keys, d_strs, w)

    geo_by_key = {c["key"]: c for c in cfg["countries"]}
    geo_name_by_key = dict(zip(dim_geo["geography_key"], dim_geo["country_name"]))
    bu_cfg = {b["key"]: b for b in cfg["business_units"]}
    seg_disc = {s["name"]: s["discount_mean"] for s in cfg["customer_config"]["segments"]}

    cust_keys = dim_customer["customer_key"].to_numpy()
    cust_seg = dim_customer["segment"].to_numpy()
    cust_geo = dim_customer["primary_geography_key"].to_numpy()

    # Pre-group products by BU with mild popularity skewness inside each BU
    prod_by_bu: dict[int, tuple[pd.DataFrame, np.ndarray]] = {}
    for bu_k, grp in dim_product.groupby("business_unit_key"):
        g = grp.reset_index(drop=True)
        pw = rng.lognormal(mean=0.0, sigma=0.45, size=len(g))
        pw /= pw.sum()
        prod_by_bu[int(bu_k)] = (g, pw)

    shock_suppliers = set(cfg["supplier_inflation_shock"]["affected_supplier_keys"])
    shock_date_int = int(cfg["supplier_inflation_shock"]["start_date"].replace("-", ""))
    shock_mult = float(cfg["supplier_inflation_shock"]["cost_multiplier"])

    channels = np.array(["Direct Enterprise", "Partner / Reseller", "Digital Portal"])
    chan_probs_by_seg = {
        "Enterprise": np.array([0.74, 0.18, 0.08]),
        "Mid-Market": np.array([0.42, 0.38, 0.20]),
        "SMB / Distributor": np.array([0.15, 0.55, 0.30]),
    }

    all_chunks = []
    sales_key_cursor = 1
    order_seq_cursor = 100001

    for (y, m, target_m_rev), n_rows in zip(month_specs, row_allocs):
        d_keys, d_strs, d_probs = date_pools[(y, m)]
        yr_idx = y - years[0]

        # Sample customers using Pareto weights
        c_idx = rng.choice(len(cust_keys), size=n_rows, p=customer_weights)
        chosen_ckey = cust_keys[c_idx]
        chosen_seg = cust_seg[c_idx]
        chosen_geo = cust_geo[c_idx]

        # Sample dates
        dt_idx = rng.choice(len(d_keys), size=n_rows, p=d_probs)
        chosen_dkey = d_keys[dt_idx]
        chosen_dstr = d_strs[dt_idx]

        # Sample Business Unit using evolving BU mix (Software grows faster over FY22->FY25)
        bu_shares = np.array(
            [
                bu_cfg[1]["base_share_2022"] + bu_cfg[1]["annual_share_shift"] * yr_idx,
                bu_cfg[2]["base_share_2022"] + bu_cfg[2]["annual_share_shift"] * yr_idx,
                bu_cfg[3]["base_share_2022"] + bu_cfg[3]["annual_share_shift"] * yr_idx,
            ],
            dtype=float,
        )
        bu_shares /= bu_shares.sum()
        # Slightly shift US & DE toward Software for authentic geographic margin divergence
        bu_keys = rng.choice(np.array([1, 2, 3]), size=n_rows, p=bu_shares)
        sw_tilt_mask = np.isin(chosen_geo, [1, 3]) & (bu_keys == 1) & (rng.random(n_rows) < 0.08)
        bu_keys[sw_tilt_mask] = 2

        prod_key = np.empty(n_rows, dtype=int)
        sup_key = np.empty(n_rows, dtype=int)
        acct_key = np.empty(n_rows, dtype=int)
        unit_price = np.empty(n_rows, dtype=float)
        unit_cost = np.empty(n_rows, dtype=float)

        for bu_k in (1, 2, 3):
            mask = bu_keys == bu_k
            cnt = int(mask.sum())
            if cnt == 0:
                continue
            p_df, p_probs = prod_by_bu[bu_k]
            p_idx = rng.choice(len(p_df), size=cnt, p=p_probs)
            prod_key[mask] = p_df["product_key"].to_numpy()[p_idx]
            sup_key[mask] = p_df["supplier_key"].to_numpy()[p_idx]
            acct_key[mask] = bu_cfg[bu_k]["rev_account_key"]
            # Mild annual list price realization (+1.5%/yr) + tiny negotiation jitter
            price_mult = (1.0 + 0.015 * yr_idx) * rng.normal(1.0, 0.025, size=cnt)
            unit_price[mask] = np.round(p_df["list_price"].to_numpy()[p_idx] * price_mult, 2)
            # Mild annual cost inflation (+1.2%/yr) + supplier shock after Jul 2024
            cost_mult = (1.0 + 0.012 * yr_idx) * rng.normal(1.0, 0.02, size=cnt)
            base_c = p_df["standard_unit_cost"].to_numpy()[p_idx] * cost_mult
            unit_cost[mask] = np.round(base_c, 2)

        # Apply mid-FY2024 Hardware Supplier COGS inflation shock (SUP-001 & SUP-004)
        shock_mask = (chosen_dkey >= shock_date_int) & np.isin(sup_key, list(shock_suppliers)) & (bu_keys == 1)
        unit_cost[shock_mask] = np.round(unit_cost[shock_mask] * shock_mult, 2)

        # Realistic B2B quantities by segment & BU
        qty = np.ones(n_rows, dtype=int)
        for seg_name, base_lam in (("Enterprise", 4.2), ("Mid-Market", 2.4), ("SMB / Distributor", 1.5)):
            sm = chosen_seg == seg_name
            cnt = int(sm.sum())
            if cnt > 0:
                q_vals = rng.poisson(lam=base_lam, size=cnt) + 1
                # Software seats slightly tighter quantity dispersion
                sw_m = bu_keys[sm] == 2
                q_vals[sw_m] = np.clip(np.round(q_vals[sw_m] * 0.65).astype(int), 1, 15)
                qty[sm] = np.clip(q_vals, 1, 40)

        # Realistic discounting by segment + country (France & UK discounting pressure in FY2024-2025)
        disc_rate = np.zeros(n_rows, dtype=float)
        for seg_name, d_mean in seg_disc.items():
            sm = chosen_seg == seg_name
            cnt = int(sm.sum())
            if cnt > 0:
                disc_rate[sm] = rng.normal(d_mean, 0.022, size=cnt)
        # Country discount adjustments + FY2024-2025 FR/GB competitive discounting
        for g_k, g_info in geo_by_key.items():
            gm = chosen_geo == g_k
            if np.any(gm):
                extra = 0.0
                if y >= 2024 and g_k in (4, 5):
                    extra = 0.022 if g_k == 5 else 0.015
                disc_rate[gm] += float(g_info["discount_adj"]) + extra
        disc_rate = np.round(np.clip(disc_rate, 0.0, 0.22), 4)

        # Scale unit prices slightly per month so monthly total hits target revenue corridor cleanly
        prelim_gross = np.round(qty * unit_price, 2)
        prelim_net = prelim_gross - np.round(prelim_gross * disc_rate, 2)
        scale_factor = target_m_rev / max(float(prelim_net.sum()), 1.0)
        # Apply smooth scaling proportionally to both price & cost so BU margins stay exact!
        unit_price = np.round(unit_price * scale_factor, 2)
        unit_cost = np.round(unit_cost * scale_factor, 2)

        # Recompute exact monetary identities after rounding
        gross_sales = np.round(qty * unit_price, 2)
        discount_amount = np.round(gross_sales * disc_rate, 2)
        net_revenue = np.round(gross_sales - discount_amount, 2)
        cogs_amount = np.round(qty * unit_cost, 2)

        # Assign order_ids (average ~2 lines per order)
        order_ids = []
        line_nums = []
        i = 0
        while i < n_rows:
            n_lines = int(rng.choice([1, 2, 3, 4], p=[0.38, 0.36, 0.18, 0.08]))
            n_lines = min(n_lines, n_rows - i)
            oid = f"ORD-{y}-{order_seq_cursor:06d}"
            order_seq_cursor += 1
            for ln in range(1, n_lines + 1):
                order_ids.append(oid)
                line_nums.append(ln)
            i += n_lines

        # Sample order channel by segment
        order_channel = np.empty(n_rows, dtype=object)
        for seg_name, probs in chan_probs_by_seg.items():
            sm = chosen_seg == seg_name
            cnt = int(sm.sum())
            if cnt > 0:
                order_channel[sm] = rng.choice(channels, size=cnt, p=probs)

        country_raw = np.array([geo_name_by_key[k] for k in chosen_geo], dtype=object)
        s_keys = np.arange(sales_key_cursor, sales_key_cursor + n_rows, dtype=np.int64)
        sales_key_cursor += n_rows

        chunk = pd.DataFrame(
            {
                "sales_key": s_keys,
                "order_id": order_ids,
                "order_line_num": line_nums,
                "date_key": chosen_dkey,
                "order_date_raw": chosen_dstr,
                "customer_key": chosen_ckey,
                "product_key": prod_key,
                "business_unit_key": bu_keys,
                "supplier_key": sup_key,
                "geography_key": chosen_geo,
                "country_raw": country_raw,
                "account_key": acct_key,
                "order_channel": order_channel,
                "order_status": "Completed",
                "quantity": qty,
                "unit_price": unit_price,
                "gross_sales": gross_sales,
                "discount_rate": disc_rate,
                "discount_amount": discount_amount,
                "net_revenue": net_revenue,
                "unit_cost": unit_cost,
                "cogs_amount": cogs_amount,
            }
        )
        all_chunks.append(chunk)

    return pd.concat(all_chunks, ignore_index=True)


def generate_clean_fact_expenses(
    cfg: dict[str, Any],
    fact_sales: pd.DataFrame,
    dim_geo: pd.DataFrame,
    dim_account: pd.DataFrame,
    rng: np.random.Generator,
) -> pd.DataFrame:
    # Aggregate monthly revenue & gross profit by (year, month, geography_key)
    fs = fact_sales.copy()
    fs["fiscal_year"] = fs["date_key"] // 10000
    fs["month_num"] = (fs["date_key"] // 100) % 100
    monthly_geo = (
        fs.groupby(["fiscal_year", "month_num", "geography_key"], as_index=False)
        .agg(net_revenue=("net_revenue", "sum"), cogs_amount=("cogs_amount", "sum"))
    )
    monthly_geo["gross_profit"] = monthly_geo["net_revenue"] - monthly_geo["cogs_amount"]

    geo_name_by_key = dict(zip(dim_geo["geography_key"], dim_geo["country_name"]))
    acct_dept = dict(zip(dim_account["account_key"], dim_account["default_department_key"]))
    opex_ratios = {int(k): float(v) for k, v in cfg["opex_benchmark_ratios_of_revenue"].items()}
    interest_ratio = float(cfg["interest_rate_of_revenue"])
    tax_rate = float(cfg["effective_tax_rate"])

    # Compute annual avg monthly revenue per country so Fixed costs stay smoother than Variable costs
    ann_geo_avg = (
        monthly_geo.groupby(["fiscal_year", "geography_key"], as_index=False)["net_revenue"]
        .mean()
        .rename(columns={"net_revenue": "avg_monthly_rev"})
    )
    monthly_geo = monthly_geo.merge(ann_geo_avg, on=["fiscal_year", "geography_key"], how="left")

    acct_behavior = dict(zip(dim_account["account_key"], dim_account["cost_behavior"]))
    rows = []
    exp_key = 1

    for row in monthly_geo.itertuples(index=False):
        y = int(row.fiscal_year)
        m = int(row.month_num)
        g_k = int(row.geography_key)
        d_key = y * 10000 + m * 100 + 1
        d_str = f"{y:04d}-{m:02d}-01"
        m_rev = float(row.net_revenue)
        avg_rev = float(row.avg_monthly_rev)
        gp = float(row.gross_profit)
        c_name = geo_name_by_key[g_k]

        # Mild operating leverage over FY22->FY25 (fixed costs grow slightly slower than revenue)
        leverage_adj = 1.0 - 0.012 * (y - 2022)
        total_opex_this = 0.0

        for a_key in range(7, 17):
            base_ratio = opex_ratios[a_key]
            behavior = acct_behavior[a_key]
            if behavior == "Fixed":
                base_amt = avg_rev * base_ratio * leverage_adj
                noise = float(rng.normal(1.0, 0.025))
            elif behavior == "Semi-Variable":
                base_amt = (0.55 * avg_rev + 0.45 * m_rev) * base_ratio * (0.5 + 0.5 * leverage_adj)
                noise = float(rng.normal(1.0, 0.035))
            else:
                # Variable (Commissions, Marketing) tracks monthly sales + Q4 campaign boost
                q4_mktg = 1.12 if (a_key == 9 and m in (10, 11)) else 1.0
                base_amt = m_rev * base_ratio * q4_mktg
                noise = float(rng.normal(1.0, 0.045))

            # Realistic H2 2024 Logistics & Supply Chain cost pressure (account 12)
            if a_key == 12 and (y == 2024 and m >= 7 or y == 2025 and m <= 3):
                base_amt *= 1.08

            amt = round(max(100.0, base_amt * noise), 2)
            total_opex_this += amt
            rows.append(
                {
                    "expense_key": exp_key,
                    "date_key": d_key,
                    "expense_date_raw": d_str,
                    "geography_key": g_k,
                    "country_raw": c_name,
                    "department_key": int(acct_dept[a_key]),
                    "account_key": a_key,
                    "expense_amount": amt,
                }
            )
            exp_key += 1

        # Account 17: Net Interest Expense (Fixed financing line)
        interest_amt = round(avg_rev * interest_ratio * float(rng.normal(1.0, 0.02)), 2)
        rows.append(
            {
                "expense_key": exp_key,
                "date_key": d_key,
                "expense_date_raw": d_str,
                "geography_key": g_k,
                "country_raw": c_name,
                "department_key": int(acct_dept[17]),
                "account_key": 17,
                "expense_amount": interest_amt,
            }
        )
        exp_key += 1

        # Account 18: Corporate Income Tax (21% effective rate on positive EBT)
        ebt = gp - total_opex_this - interest_amt
        tax_amt = round(max(0.0, ebt * tax_rate), 2)
        rows.append(
            {
                "expense_key": exp_key,
                "date_key": d_key,
                "expense_date_raw": d_str,
                "geography_key": g_k,
                "country_raw": c_name,
                "department_key": int(acct_dept[18]),
                "account_key": 18,
                "expense_amount": tax_amt,
            }
        )
        exp_key += 1

    return pd.DataFrame(rows)


def generate_clean_fact_budget(
    cfg: dict[str, Any],
    fact_sales: pd.DataFrame,
    fact_expenses: pd.DataFrame,
    dim_geo: pd.DataFrame,
    dim_account: pd.DataFrame,
    rng: np.random.Generator,
) -> pd.DataFrame:
    """
    Construct independent Annual Plans prospectively (not copied from actuals):
      - FY2022 Budget derived from calibrated FY2022 plan targets + seasonal phasing
      - FY2023-FY2025 Budgets derived from Prior Year Actuals * Executive Growth/Cost Targets
        + seasonal phasing + realistic planning variance (creating authentic Fav & Unfav variances)
    """
    fs = fact_sales.copy()
    fs["fiscal_year"] = fs["date_key"] // 10000
    fs["month_num"] = (fs["date_key"] // 100) % 100

    fe = fact_expenses.copy()
    fe["fiscal_year"] = fe["date_key"] // 10000
    fe["month_num"] = (fe["date_key"] // 100) % 100

    geo_name_by_key = dict(zip(dim_geo["geography_key"], dim_geo["country_name"]))
    acct_dept = dict(zip(dim_account["account_key"], dim_account["default_department_key"]))
    rev_acct_to_bu = {1: 1, 2: 2, 3: 3}
    cogs_acct_to_bu = {4: 1, 5: 2, 6: 3}

    # Build actual monthly tables by (year, month, geo, account) for prospective YoY planning
    rev_act = (
        fs.groupby(["fiscal_year", "month_num", "geography_key", "business_unit_key"], as_index=False)
        .agg(net_revenue=("net_revenue", "sum"), cogs_amount=("cogs_amount", "sum"))
    )
    exp_act = (
        fe.groupby(["fiscal_year", "month_num", "geography_key", "account_key"], as_index=False)["expense_amount"]
        .sum()
    )

    # Planned executive annual growth rates (prospective plan vs actual realizations)
    planned_rev_growth = {2022: 1.00, 2023: 1.092, 2024: 1.108, 2025: 1.088}
    planned_opex_growth = {2022: 1.00, 2023: 1.098, 2024: 1.082, 2025: 1.094}
    bu_plan_tilt = {1: 0.990, 2: 1.035, 3: 0.995}

    rows = []
    b_key = 1
    years = cfg["fiscal_years_historical"]

    for y in years:
        base_yr = 2022 if y == 2022 else (y - 1)
        rev_base = rev_act[rev_act["fiscal_year"] == base_yr]
        exp_base = exp_act[exp_act["fiscal_year"] == base_yr]

        # Country-level annual plan optimism/conservatism factor (creates real regional variances!)
        country_plan_bias = {
            c["key"]: float(rng.normal(1.00, 0.028)) for c in cfg["countries"]
        }

        # Revenue & COGS budgets (accounts 1-6)
        for row in rev_base.itertuples(index=False):
            m = int(row.month_num)
            g_k = int(row.geography_key)
            bu_k = int(row.business_unit_key)
            d_key = y * 10000 + m * 100 + 1
            d_str = f"{y:04d}-{m:02d}-01"
            c_name = geo_name_by_key[g_k]

            rev_mult = planned_rev_growth[y] * bu_plan_tilt[bu_k] * country_plan_bias[g_k]
            if y == 2022:
                rev_mult *= float(rng.normal(1.01, 0.035))
            else:
                rev_mult *= float(rng.normal(1.00, 0.025))

            b_rev = round(float(row.net_revenue) * rev_mult, 2)
            # Planned COGS assumes modest 0.4% efficiency improvement (so FY24 supplier shock causes real Unfav COGS variance!)
            cogs_mult = rev_mult * (0.994 if y >= 2023 else float(rng.normal(0.998, 0.02)))
            b_cogs = round(float(row.cogs_amount) * cogs_mult, 2)

            rows.append(
                {
                    "budget_key": b_key,
                    "date_key": d_key,
                    "budget_date_raw": d_str,
                    "geography_key": g_k,
                    "country_raw": c_name,
                    "business_unit_key": bu_k,
                    "department_key": pd.NA,
                    "account_key": bu_k,  # 1, 2, 3
                    "budget_version": "Approved Annual Plan",
                    "budget_amount": b_rev,
                }
            )
            b_key += 1

            rows.append(
                {
                    "budget_key": b_key,
                    "date_key": d_key,
                    "budget_date_raw": d_str,
                    "geography_key": g_k,
                    "country_raw": c_name,
                    "business_unit_key": bu_k,
                    "department_key": pd.NA,
                    "account_key": bu_k + 3,  # 4, 5, 6
                    "budget_version": "Approved Annual Plan",
                    "budget_amount": b_cogs,
                }
            )
            b_key += 1

        # OpEx & Non-Op/Tax budgets (accounts 7-18)
        for row in exp_base.itertuples(index=False):
            m = int(row.month_num)
            g_k = int(row.geography_key)
            a_k = int(row.account_key)
            d_key = y * 10000 + m * 100 + 1
            d_str = f"{y:04d}-{m:02d}-01"
            c_name = geo_name_by_key[g_k]

            exp_mult = planned_opex_growth[y] * float(rng.normal(1.00, 0.03))
            if y == 2022:
                exp_mult = float(rng.normal(0.995, 0.035))
            b_exp = round(float(row.expense_amount) * exp_mult, 2)

            rows.append(
                {
                    "budget_key": b_key,
                    "date_key": d_key,
                    "budget_date_raw": d_str,
                    "geography_key": g_k,
                    "country_raw": c_name,
                    "business_unit_key": pd.NA,
                    "department_key": int(acct_dept[a_k]),
                    "account_key": a_k,
                    "budget_version": "Approved Annual Plan",
                    "budget_amount": b_exp,
                }
            )
            b_key += 1

    df = pd.DataFrame(rows)
    df["business_unit_key"] = df["business_unit_key"].astype("Int64")
    df["department_key"] = df["department_key"].astype("Int64")
    return df


def inject_controlled_anomalies(
    cfg: dict[str, Any],
    dim_customer: pd.DataFrame,
    fact_sales: pd.DataFrame,
    fact_expenses: pd.DataFrame,
    fact_budget: pd.DataFrame,
    rng: np.random.Generator,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Inject strictly controlled (<1%) ERP export anomalies into raw copies while logging
    every single mutation into a separate Anomaly Ground-Truth Log for Phase 3 QA.
    """
    acfg = cfg["anomaly_injection"]
    dc = dim_customer.copy()
    fs = fact_sales.copy()
    fe = fact_expenses.copy()
    fb = fact_budget.copy()

    log_rows: list[dict[str, Any]] = []
    anom_id = 1

    def log(table: str, cat: str, rec_id: str, col: str, orig: Any, inj: Any, reason: str) -> None:
        nonlocal anom_id
        log_rows.append(
            {
                "anomaly_id": f"ANOM-{anom_id:05d}",
                "table_name": table,
                "anomaly_category": cat,
                "record_identifier": rec_id,
                "column_name": col,
                "original_value": "" if pd.isna(orig) else str(orig),
                "injected_value": "" if pd.isna(inj) else str(inj),
                "reason_for_injection": reason,
            }
        )
        anom_id += 1

    # 1. Missing Values: dim_customer.industry
    n_c_null = int(acfg["dim_customer_missing_industry"])
    c_null_idx = rng.choice(dc.index.to_numpy(), size=n_c_null, replace=False)
    for idx in sorted(c_null_idx):
        orig_val = dc.at[idx, "industry"]
        dc.at[idx, "industry"] = ""
        log(
            "dim_customer.csv",
            "Missing Value",
            f"customer_key={dc.at[idx, 'customer_key']}",
            "industry",
            orig_val,
            "",
            "Simulate incomplete CRM industry onboarding field for Phase 3 completeness audit",
        )

    # Disjoint index pool on fact_sales so anomalies don't collide unpredictably
    n_miss_ch = int(acfg["fact_sales_missing_channel"])
    n_inc_cty = int(acfg["fact_sales_inconsistent_country"])
    n_inc_dt = int(acfg["fact_sales_inconsistent_date"])
    n_orp_c = int(acfg["fact_sales_orphan_customer_fk"])
    n_orp_p = int(acfg["fact_sales_orphan_product_fk"])
    n_canc = int(acfg["fact_sales_cancelled_invalid_qty"])
    n_dups = int(acfg["fact_sales_duplicates"])

    total_mut = n_miss_ch + n_inc_cty + n_inc_dt + n_orp_c + n_orp_p + n_canc + n_dups
    chosen_pool = rng.choice(fs.index.to_numpy(), size=total_mut, replace=False)
    p = 0

    # 2. Missing Values: fact_sales.order_channel
    for idx in sorted(chosen_pool[p : p + n_miss_ch]):
        orig = fs.at[idx, "order_channel"]
        fs.at[idx, "order_channel"] = ""
        log(
            "fact_sales_raw.csv",
            "Missing Value",
            f"sales_key={fs.at[idx, 'sales_key']}",
            "order_channel",
            orig,
            "",
            "Simulate missing ERP channel tag on legacy EDI order import",
        )
    p += n_miss_ch

    # 3. Inconsistent Formats: fact_sales.country_raw casing/whitespace/aliases
    dirty_country_map = {
        "United States": ["usa", " United States ", "U.S.A."],
        "Canada": ["canada ", "CAN", " Canada"],
        "Germany": ["germany ", "GERMANY", "DE "],
        "United Kingdom": ["uk", "UK ", "united kingdom"],
        "France": ["france", " FRANCE ", "FR"],
        "Netherlands": ["netherlands ", "NL", "NETHERLANDS"],
        "Japan": ["japan", " JAPAN ", "JP"],
        "Australia": ["australia ", "AUS", " Australia"],
    }
    for idx in sorted(chosen_pool[p : p + n_inc_cty]):
        orig = str(fs.at[idx, "country_raw"])
        variants = dirty_country_map[orig]
        inj = variants[int(idx) % len(variants)]
        fs.at[idx, "country_raw"] = inj
        log(
            "fact_sales_raw.csv",
            "Inconsistent Format",
            f"sales_key={fs.at[idx, 'sales_key']}",
            "country_raw",
            orig,
            inj,
            "Simulate inconsistent regional ERP country casing, whitespace, and ISO abbreviations",
        )
    p += n_inc_cty

    # 4. Inconsistent Formats: fact_sales.order_date_raw (MM/DD/YYYY instead of YYYY-MM-DD)
    for idx in sorted(chosen_pool[p : p + n_inc_dt]):
        orig = str(fs.at[idx, "order_date_raw"])
        yyyy, mm, dd = orig.split("-")
        inj = f"{mm}/{dd}/{yyyy}"
        fs.at[idx, "order_date_raw"] = inj
        log(
            "fact_sales_raw.csv",
            "Inconsistent Format",
            f"sales_key={fs.at[idx, 'sales_key']}",
            "order_date_raw",
            orig,
            inj,
            "Simulate US locale MM/DD/YYYY date export mismatch in raw ERP extract",
        )
    p += n_inc_dt

    # 5. Invalid Business Relationships: Orphan customer_key & product_key in fact_sales
    for idx in sorted(chosen_pool[p : p + n_orp_c]):
        orig = int(fs.at[idx, "customer_key"])
        fs.at[idx, "customer_key"] = 99999
        log(
            "fact_sales_raw.csv",
            "Invalid Business Relationship",
            f"sales_key={fs.at[idx, 'sales_key']}",
            "customer_key",
            orig,
            99999,
            "Simulate orphan customer foreign key missing from dim_customer master",
        )
    p += n_orp_c

    for idx in sorted(chosen_pool[p : p + n_orp_p]):
        orig = int(fs.at[idx, "product_key"])
        fs.at[idx, "product_key"] = 9999
        log(
            "fact_sales_raw.csv",
            "Invalid Business Relationship",
            f"sales_key={fs.at[idx, 'sales_key']}",
            "product_key",
            orig,
            9999,
            "Simulate retired/unmapped SKU product foreign key missing from dim_product",
        )
    p += n_orp_p

    # 6. Invalid Business Relationships / Rules: Cancelled orders with zero or negative quantity
    for pos, idx in enumerate(sorted(chosen_pool[p : p + n_canc])):
        orig_status = fs.at[idx, "order_status"]
        orig_qty = int(fs.at[idx, "quantity"])
        inj_qty = 0 if pos % 2 == 0 else -2
        fs.at[idx, "order_status"] = "Cancelled"
        fs.at[idx, "quantity"] = inj_qty
        log(
            "fact_sales_raw.csv",
            "Invalid Business Relationship",
            f"sales_key={fs.at[idx, 'sales_key']}",
            "order_status|quantity",
            f"{orig_status}|{orig_qty}",
            f"Cancelled|{inj_qty}",
            "Simulate unpurged cancelled/invalid-quantity ERP test transactions requiring Phase 3 quarantine",
        )
    p += n_canc

    # 7. Exact Duplicates: Clone n_dups clean rows and append to fact_sales_raw
    dup_indices = sorted(chosen_pool[p : p + n_dups])
    dup_df = fs.loc[dup_indices].copy()
    for idx in dup_indices:
        log(
            "fact_sales_raw.csv",
            "Duplicate Record",
            f"sales_key={fs.at[idx, 'sales_key']}|order={fs.at[idx, 'order_id']}-{fs.at[idx, 'order_line_num']}",
            "FULL_ROW",
            "1 occurrence",
            "2 occurrences (exact duplicate)",
            "Simulate duplicate batch ingestion from regional ERP nightly extract",
        )
    fs = pd.concat([fs, dup_df], ignore_index=True)

    # 8. fact_expenses anomalies (strictly < 1%)
    fe_n_dup = int(acfg["fact_expenses_duplicates"])
    fe_n_cty = int(acfg["fact_expenses_inconsistent_country"])
    fe_n_orp = int(acfg["fact_expenses_orphan_dept_fk"])
    fe_pool = rng.choice(fe.index.to_numpy(), size=fe_n_dup + fe_n_cty + fe_n_orp, replace=False)
    fp = 0

    for idx in sorted(fe_pool[fp : fp + fe_n_cty]):
        orig = str(fe.at[idx, "country_raw"])
        inj = dirty_country_map[orig][0]
        fe.at[idx, "country_raw"] = inj
        log(
            "fact_expenses_raw.csv",
            "Inconsistent Format",
            f"expense_key={fe.at[idx, 'expense_key']}",
            "country_raw",
            orig,
            inj,
            "Simulate non-standard country code in regional GL expense feed",
        )
    fp += fe_n_cty

    for idx in sorted(fe_pool[fp : fp + fe_n_orp]):
        orig = int(fe.at[idx, "department_key"])
        fe.at[idx, "department_key"] = 99
        log(
            "fact_expenses_raw.csv",
            "Invalid Business Relationship",
            f"expense_key={fe.at[idx, 'expense_key']}",
            "department_key",
            orig,
            99,
            "Simulate unmapped temporary cost center missing from dim_department",
        )
    fp += fe_n_orp

    fe_dup_idx = sorted(fe_pool[fp : fp + fe_n_dup])
    fe_dup_df = fe.loc[fe_dup_idx].copy()
    for idx in fe_dup_idx:
        log(
            "fact_expenses_raw.csv",
            "Duplicate Record",
            f"expense_key={fe.at[idx, 'expense_key']}",
            "FULL_ROW",
            "1 occurrence",
            "2 occurrences (exact duplicate)",
            "Simulate duplicate monthly GL journal posting extract",
        )
    fe = pd.concat([fe, fe_dup_df], ignore_index=True)

    # 9. fact_budget anomalies (strictly < 1%)
    fb_n_cty = int(acfg["fact_budget_inconsistent_country"])
    fb_n_ver = int(acfg["fact_budget_missing_version"])
    fb_pool = rng.choice(fb.index.to_numpy(), size=fb_n_cty + fb_n_ver, replace=False)

    for idx in sorted(fb_pool[:fb_n_cty]):
        orig = str(fb.at[idx, "country_raw"])
        inj = dirty_country_map[orig][1]
        fb.at[idx, "country_raw"] = inj
        log(
            "fact_budget_raw.csv",
            "Inconsistent Format",
            f"budget_key={fb.at[idx, 'budget_key']}",
            "country_raw",
            orig,
            inj,
            "Simulate inconsistent FP&A spreadsheet country formatting in budget upload",
        )

    for idx in sorted(fb_pool[fb_n_cty : fb_n_cty + fb_n_ver]):
        orig = str(fb.at[idx, "budget_version"])
        fb.at[idx, "budget_version"] = ""
        log(
            "fact_budget_raw.csv",
            "Missing Value",
            f"budget_key={fb.at[idx, 'budget_key']}",
            "budget_version",
            orig,
            "",
            "Simulate blank version label in regional FP&A budget template",
        )

    ground_truth_df = pd.DataFrame(log_rows)
    return dc, fs, fe, fb, ground_truth_df


def run_generation(config_path: Path, output_dir: Path, write_samples: bool = True) -> dict[str, Any]:
    cfg = load_config(config_path)
    seed = int(cfg["random_seed"])
    random.seed(seed)
    rng = np.random.default_rng(seed)

    raw_dir = output_dir / "01_raw"
    gt_dir = output_dir / "00_ground_truth"
    sample_dir = output_dir / "samples"
    raw_dir.mkdir(parents=True, exist_ok=True)
    gt_dir.mkdir(parents=True, exist_ok=True)
    if write_samples:
        sample_dir.mkdir(parents=True, exist_ok=True)

    # Build clean dimensions
    dim_date = build_dim_date(cfg["dim_date_years"])
    dim_geo = build_dim_geography(cfg)
    dim_bu = build_dim_business_unit(cfg)
    dim_dept = build_dim_department(cfg)
    dim_account = build_dim_account()
    dim_scenario = build_dim_scenario()
    dim_supplier = build_dim_supplier(rng)
    dim_product = build_dim_product(cfg, rng)
    dim_customer_clean, customer_weights = build_dim_customer(cfg, rng)

    # Build clean facts
    fact_sales_clean = generate_clean_fact_sales(
        cfg, dim_date, dim_geo, dim_product, dim_customer_clean, customer_weights, rng
    )
    fact_expenses_clean = generate_clean_fact_expenses(
        cfg, fact_sales_clean, dim_geo, dim_account, rng
    )
    fact_budget_clean = generate_clean_fact_budget(
        cfg, fact_sales_clean, fact_expenses_clean, dim_geo, dim_account, rng
    )

    # Inject controlled <1% anomalies into raw exports + separate ground-truth log
    dim_customer_raw, fact_sales_raw, fact_expenses_raw, fact_budget_raw, gt_log = inject_controlled_anomalies(
        cfg, dim_customer_clean, fact_sales_clean, fact_expenses_clean, fact_budget_clean, rng
    )

    # Write immutable raw CSVs with LF line endings for deterministic cross-platform hashes
    tables = {
        "dim_date.csv": dim_date,
        "dim_geography.csv": dim_geo,
        "dim_business_unit.csv": dim_bu,
        "dim_department.csv": dim_dept,
        "dim_account.csv": dim_account,
        "dim_scenario.csv": dim_scenario,
        "dim_supplier.csv": dim_supplier,
        "dim_product.csv": dim_product,
        "dim_customer.csv": dim_customer_raw,
        "fact_sales_raw.csv": fact_sales_raw,
        "fact_expenses_raw.csv": fact_expenses_raw,
        "fact_budget_raw.csv": fact_budget_raw,
    }
    for fname, df in tables.items():
        df.to_csv(raw_dir / fname, index=False, lineterminator="\n")

    gt_log.to_csv(gt_dir / "anomaly_ground_truth_log.csv", index=False, lineterminator="\n")

    # Summary metadata JSON for auditability
    summary = {
        "data_classification": cfg["data_classification"],
        "disclaimer": cfg["disclaimer"],
        "random_seed": seed,
        "table_row_counts": {fname: int(len(df)) for fname, df in tables.items()},
        "clean_pre_injection_counts": {
            "fact_sales_clean": int(len(fact_sales_clean)),
            "fact_expenses_clean": int(len(fact_expenses_clean)),
            "fact_budget_clean": int(len(fact_budget_clean)),
        },
        "total_injected_anomalies": int(len(gt_log)),
        "anomalies_by_table": {k: int(v) for k, v in gt_log["table_name"].value_counts().sort_index().items()},
        "anomalies_by_category": {k: int(v) for k, v in gt_log["anomaly_category"].value_counts().sort_index().items()},
    }
    with (gt_dir / "anomaly_ground_truth_summary.json").open("w", encoding="utf-8", newline="\n") as fh:
        json.dump(summary, fh, indent=2)

    if write_samples:
        for s_name in ("dim_account.csv", "dim_product.csv", "dim_customer.csv", "fact_sales_raw.csv", "fact_expenses_raw.csv", "fact_budget_raw.csv"):
            tables[s_name].head(50).to_csv(sample_dir / f"sample_{s_name}", index=False, lineterminator="\n")

    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate NEXORA GLOBAL deterministic synthetic ERP datasets.")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH, help="Path to generator_config.json")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR, help="Output data root directory")
    parser.add_argument("--no-samples", action="store_true", help="Skip writing 50-row sample CSVs")
    args = parser.parse_args()

    summary = run_generation(args.config, args.output_dir, write_samples=not args.no_samples)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
