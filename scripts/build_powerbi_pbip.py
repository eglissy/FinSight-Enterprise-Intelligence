"""
FinSight Enterprise Intelligence — Native Power BI Project (.pbip) Builder
==========================================================================
Generates a 100% Microsoft-schema-compliant Power BI Desktop Project (.pbip)
containing:
  1. Complete TMDL Semantic Model (14 tables: 12 PostgreSQL dw tables +
     dim_waterfall_bridge + _Measures with 67 DAX measures + 16 active 1:*
     single-direction Star Schema relationships)
  2. Complete PBIR Report (v2.0.0) with genuine Microsoft CY24SU10 BaseTheme,
     FinSight custom theme JSON, Executive Boardroom 1280x720 SVG background,
     and TWO fully authored native Power BI pages:
       - Page 1: Executive Overview (Approved Alternative A — 13 visuals)
       - Page 2: QA Reconciliation (3-Way Reconciliation Table + Budget Card)

All lineageTags and GUIDs are deterministically derived (uuid5) for clean Git diffs.
"""

from __future__ import annotations

import json
import re
import shutil
import uuid
from pathlib import Path
from typing import Any


ROOT_DIR = Path(__file__).resolve().parent.parent
PBI_DIR = ROOT_DIR / "powerbi"
TMDL_SRC_DIR = PBI_DIR / "tmdl"
THEME_SRC = PBI_DIR / "theme" / "finsight-theme.json"
BG_SVG_EXEC = PBI_DIR / "assets" / "finsight_exec_boardroom_bg.svg"
BG_SVG_FIN = PBI_DIR / "assets" / "finsight_financial_perf_bg.svg"
BG_SVG_COMM = PBI_DIR / "assets" / "finsight_customer_product_bg.svg"
PBI_BASE_THEME_SRC = Path(
    r"C:\Program Files\Microsoft Power BI Desktop\bin\WebView2Resources\minerva\sharedresources\BaseThemes\CY24SU10.json"
)

PROJECT_NAME = "FinSight_Enterprise_Intelligence"
NAMESPACE = uuid.UUID("7f3b9a10-4c6e-4d21-9b5a-112233445566")
VISUAL_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.0.0/schema.json"


def det_uuid(label: str) -> str:
    return str(uuid.uuid5(NAMESPACE, label))


def dedent_one_tab(block: str) -> str:
    out = []
    for line in block.splitlines():
        if line.startswith("\t"):
            out.append(line[1:])
        else:
            out.append(line)
    return "\n".join(out).strip() + "\n"


def split_tables_from_tmdl(script_path: Path) -> dict[str, str]:
    txt = script_path.read_text(encoding="utf-8")
    lines = txt.splitlines()
    tables: dict[str, list[str]] = {}
    cur_name: str | None = None
    cur_lines: list[str] = []

    for line in lines:
        if line.lstrip().startswith("//"):
            continue
        m_tbl = re.match(r"^\ttable\s+([A-Za-z0-9_]+)\s*$", line)
        m_ref = re.match(r"^\tref table\s+([A-Za-z0-9_]+)\s*$", line)
        if m_tbl:
            if cur_name is not None:
                tables[cur_name] = cur_lines
            cur_name = m_tbl.group(1)
            cur_lines = [line]
        elif m_ref:
            if cur_name is not None:
                tables[cur_name] = cur_lines
            cur_name = None
            cur_lines = []
        elif cur_name is not None:
            cur_lines.append(line)

    if cur_name is not None:
        tables[cur_name] = cur_lines

    result: dict[str, str] = {}
    for tname, tlines in tables.items():
        body = dedent_one_tab("\n".join(tlines))
        body_lines = body.splitlines()
        injected = [body_lines[0], f"\tlineageTag: {det_uuid(f'table:{tname}')}"] + body_lines[1:]
        result[tname] = "\n".join(injected) + "\n"
    return result


def extract_ref_measures_block(script_path: Path, target_table: str) -> str:
    """Extract indented measure definitions under `ref table <target_table>` and dedent one tab."""
    txt = script_path.read_text(encoding="utf-8")
    lines = txt.splitlines()
    capturing = False
    captured: list[str] = []
    for line in lines:
        if line.lstrip().startswith("//"):
            continue
        if re.match(rf"^\tref table\s+{re.escape(target_table)}\s*$", line):
            capturing = True
            continue
        if capturing:
            if re.match(r"^\t(table|ref table|relationship)\s+", line):
                break
            captured.append(line[1:] if line.startswith("\t") else line)
    return "\n".join(captured).strip("\n") + "\n"


def extract_relationships_tmdl(script_path: Path) -> str:
    txt = script_path.read_text(encoding="utf-8")
    out = []
    started = False
    for line in txt.splitlines():
        if line.lstrip().startswith("//"):
            continue
        if line.startswith("\trelationship "):
            started = True
        if started:
            out.append(line[1:] if line.startswith("\t") else line)
    return "\n".join(out).strip() + "\n"


def write_json(path: Path, obj: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as fh:
        json.dump(obj, fh, indent=2)
        fh.write("\n")


# ----------------------------------------------------------------------------
# PBIR Visual Container Helpers
# ----------------------------------------------------------------------------

def col_proj(entity: str, prop: str, display_name: str | None = None) -> dict[str, Any]:
    out: dict[str, Any] = {
        "field": {
            "Column": {
                "Expression": {"SourceRef": {"Entity": entity}},
                "Property": prop,
            }
        },
        "queryRef": f"{entity}.{prop}",
        "nativeQueryRef": prop,
    }
    if display_name:
        out["displayName"] = display_name
    return out


def meas_proj(prop: str, entity: str = "_Measures", display_name: str | None = None) -> dict[str, Any]:
    out: dict[str, Any] = {
        "field": {
            "Measure": {
                "Expression": {"SourceRef": {"Entity": entity}},
                "Property": prop,
            }
        },
        "queryRef": f"{entity}.{prop}",
        "nativeQueryRef": prop,
    }
    if display_name:
        out["displayName"] = display_name
    return out


def title_obj(title: str, subtitle: str | None = None) -> dict[str, Any]:
    vco: dict[str, Any] = {
        "title": [
            {
                "properties": {
                    "show": {"expr": {"Literal": {"Value": "true"}}},
                    "text": {"expr": {"Literal": {"Value": f"'{title}'"}}},
                }
            }
        ]
    }
    if subtitle:
        vco["subTitle"] = [
            {
                "properties": {
                    "show": {"expr": {"Literal": {"Value": "true"}}},
                    "text": {"expr": {"Literal": {"Value": f"'{subtitle}'"}}},
                }
            }
        ]
    return vco


def make_visual(
    name: str,
    visual_type: str,
    x: int,
    y: int,
    w: int,
    h: int,
    z: int,
    query_state: dict[str, Any],
    objects: dict[str, Any] | None = None,
    vc_objects: dict[str, Any] | None = None,
    sort_def: dict[str, Any] | None = None,
) -> dict[str, Any]:
    query_obj: dict[str, Any] = {"queryState": query_state}
    if sort_def:
        query_obj["sortDefinition"] = sort_def
    vis: dict[str, Any] = {
        "visualType": visual_type,
        "query": query_obj,
        "drillFilterOtherVisuals": True,
    }
    if objects:
        vis["objects"] = objects
    if vc_objects:
        vis["visualContainerObjects"] = vc_objects
    return {
        "$schema": VISUAL_SCHEMA,
        "name": name,
        "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": z},
        "visual": vis,
    }


def sort_by_measure(prop: str, direction: str = "Descending", entity: str = "_Measures") -> dict[str, Any]:
    return {
        "sort": [
            {
                "field": {
                    "Measure": {
                        "Expression": {"SourceRef": {"Entity": entity}},
                        "Property": prop,
                    }
                },
                "direction": direction,
            }
        ]
    }


def sort_by_column(entity: str, prop: str, direction: str = "Ascending") -> dict[str, Any]:
    return {
        "sort": [
            {
                "field": {
                    "Column": {
                        "Expression": {"SourceRef": {"Entity": entity}},
                        "Property": prop,
                    }
                },
                "direction": direction,
            }
        ]
    }


def build_executive_overview_visuals() -> list[dict[str, Any]]:
    visuals: list[dict[str, Any]] = []

    # 1. Dynamic Subtitle Card (no border/bg, generous height so zero scrollbar)
    visuals.append(
        make_visual(
            "v01_subtitle",
            "card",
            204, 34, 522, 34, 1000,
            {"Values": {"projections": [meas_proj("Dynamic Exec Subtitle")]}},
            objects={
                "labels": [{"properties": {"fontSize": {"expr": {"Literal": {"Value": "7.5D"}}}, "color": {"solid": {"color": {"expr": {"Literal": {"Value": "'#64748B'"}}}}}}}],
                "categoryLabels": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
            },
            vc_objects={
                "background": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
                "border": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
                "title": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
            },
        )
    )

    # 2-4. Top Global Dropdown Slicers (58px tall so Dropdown control never clips)
    slicer_specs = [
        ("v02_slicer_year", 734, "dim_date", "fiscal_year", "Fiscal Year", 160),
        ("v03_slicer_region", 904, "dim_geography", "region_name", "Region", 172),
        ("v04_slicer_bu", 1086, "dim_business_unit", "bu_code", "Business Unit", 178),
    ]
    for idx, (vname, x, ent, col, lbl, w) in enumerate(slicer_specs, start=1):
        visuals.append(
            make_visual(
                vname,
                "slicer",
                x, 8, w, 58, 1000 + idx * 100,
                {"Values": {"projections": [col_proj(ent, col)]}},
                objects={
                    "data": [{"properties": {"mode": {"expr": {"Literal": {"Value": "'Dropdown'"}}}}}],
                    "header": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "text": {"expr": {"Literal": {"Value": f"'{lbl}'"}}}, "textSize": {"expr": {"Literal": {"Value": "8.5D"}}}}}],
                },
                vc_objects={"title": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}]},
            )
        )

    # 5-9. Five Uniform KPI Hero Cards (Alternative A Band 1)
    kpi_specs = [
        ("v05_kpi_revenue", 204, "Total Revenue", "KPI Revenue Sublabel"),
        ("v06_kpi_gp", 418, "Gross Profit", "KPI Gross Profit Sublabel"),
        ("v07_kpi_opex", 632, "Operating Expenses", "KPI OpEx Sublabel"),
        ("v08_kpi_ebit", 846, "Operating Profit (EBIT)", "KPI EBIT Sublabel"),
        ("v09_kpi_net", 1060, "Net Profit", "KPI Net Profit Sublabel"),
    ]
    for idx, (vname, x, m_name, sub_m) in enumerate(kpi_specs, start=1):
        visuals.append(
            make_visual(
                vname,
                "card",
                x, 76, 204, 96, 2000 + idx * 100,
                {"Values": {"projections": [meas_proj(m_name)]}},
                objects={
                    "categoryLabels": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
                },
                vc_objects={
                    "title": [
                        {
                            "properties": {
                                "show": {"expr": {"Literal": {"Value": "true"}}},
                                "text": {"expr": {"Literal": {"Value": f"'{m_name}'"}}},
                                "fontSize": {"expr": {"Literal": {"Value": "10D"}}},
                            }
                        }
                    ],
                    "subTitle": [
                        {
                            "properties": {
                                "show": {"expr": {"Literal": {"Value": "true"}}},
                                "text": {
                                    "expr": {
                                        "Measure": {
                                            "Expression": {"SourceRef": {"Entity": "_Measures"}},
                                            "Property": sub_m,
                                        }
                                    }
                                },
                                "fontSize": {"expr": {"Literal": {"Value": "8.5D"}}},
                            }
                        }
                    ],
                },
            )
        )

    # 10. Monthly Revenue vs. Budget & Net Margin % Combo Chart (Band 2 Left — Y2 binds Net Margin %!)
    visuals.append(
        make_visual(
            "v10_combo_trend",
            "lineClusteredColumnComboChart",
            204, 184, 664, 258, 3000,
            {
                "Category": {"projections": [col_proj("dim_date", "month_short")]},
                "Y": {"projections": [meas_proj("Total Revenue"), meas_proj("Budget Revenue")]},
                "Y2": {"projections": [meas_proj("Net Profit Margin %")]},
            },
            objects={
                "categoryAxis": [{"properties": {"showAxisTitle": {"expr": {"Literal": {"Value": "false"}}}}}],
                "valueAxis": [{"properties": {"showAxisTitle": {"expr": {"Literal": {"Value": "false"}}}, "secShow": {"expr": {"Literal": {"Value": "true"}}}, "secShowAxisTitle": {"expr": {"Literal": {"Value": "false"}}}}}],
                "dataPoint": [
                    {"selector": {"metadata": "_Measures.Total Revenue"}, "properties": {"fill": {"solid": {"color": {"expr": {"Literal": {"Value": "'#14243A'"}}}}}}},
                    {"selector": {"metadata": "_Measures.Budget Revenue"}, "properties": {"fill": {"solid": {"color": {"expr": {"Literal": {"Value": "'#CBD5E1'"}}}}}}},
                    {"selector": {"metadata": "_Measures.Net Profit Margin %"}, "properties": {"fill": {"solid": {"color": {"expr": {"Literal": {"Value": "'#14B8A6'"}}}}}}},
                ],
            },
            vc_objects=title_obj(
                "Monthly Revenue vs. Budget & Net Margin %",
                "USD Millions (Bars) & Net Margin % (Teal Line)",
            ),
        )
    )

    # 11. Budget-to-Actual Net Profit Waterfall Bridge (Band 2 Right — clean $M labels, zero axis clutter)
    visuals.append(
        make_visual(
            "v11_waterfall_bridge",
            "waterfallChart",
            880, 184, 384, 258, 3100,
            {
                "Category": {"projections": [col_proj("dim_waterfall_bridge", "bridge_step")]},
                "Y": {"projections": [meas_proj("Net Profit Bridge Value")]},
            },
            objects={
                "categoryAxis": [{"properties": {"showAxisTitle": {"expr": {"Literal": {"Value": "false"}}}}}],
                "valueAxis": [{"properties": {"showAxisTitle": {"expr": {"Literal": {"Value": "false"}}}, "labelDisplayUnits": {"expr": {"Literal": {"Value": "1000000D"}}}}}],
                "labels": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "labelDisplayUnits": {"expr": {"Literal": {"Value": "1000000D"}}}, "labelPrecision": {"expr": {"Literal": {"Value": "2L"}}}}}],
            },
            vc_objects=title_obj(
                "Budget-to-Actual Net Profit Bridge",
                "USD Millions | Approved Plan to Realized Net Profit",
            ),
        )
    )

    # 12. Business Unit Revenue Clustered Bar Chart (Band 3 Left — direct data labels, clean axis)
    visuals.append(
        make_visual(
            "v12_bu_bar",
            "clusteredBarChart",
            204, 454, 472, 230, 4000,
            {
                "Category": {"projections": [col_proj("dim_business_unit", "bu_name")]},
                "Y": {"projections": [meas_proj("Total Revenue")]},
                "Tooltips": {"projections": [meas_proj("Gross Margin %"), meas_proj("BU Revenue Mix %")]},
            },
            objects={
                "categoryAxis": [{"properties": {"showAxisTitle": {"expr": {"Literal": {"Value": "false"}}}, "maxMarginFactor": {"expr": {"Literal": {"Value": "42L"}}}}}],
                "valueAxis": [{"properties": {"showAxisTitle": {"expr": {"Literal": {"Value": "false"}}}, "labelDisplayUnits": {"expr": {"Literal": {"Value": "1000000D"}}}}}],
                "labels": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "labelDisplayUnits": {"expr": {"Literal": {"Value": "1000000D"}}}, "labelPrecision": {"expr": {"Literal": {"Value": "1L"}}}}}],
            },
            vc_objects=title_obj(
                "Business Unit Revenue & Margin Mix",
                "USD Net Revenue (Hover for Gross Margin % & Mix %)",
            ),
            sort_def=sort_by_measure("Total Revenue", "Descending"),
        )
    )

    # 13. Regional Performance Executive Summary Table (Band 3 Right — clean executive column aliases)
    visuals.append(
        make_visual(
            "v13_regional_table",
            "tableEx",
            688, 454, 576, 230, 4100,
            {
                "Values": {
                    "projections": [
                        col_proj("dim_geography", "region_name", "Region"),
                        meas_proj("Total Revenue", display_name="Actual Rev"),
                        meas_proj("Budget Revenue", display_name="Budget Rev"),
                        meas_proj("Regional Rev Var Label", display_name="Var vs Bud"),
                        meas_proj("Gross Margin %", display_name="Gross Margin %"),
                    ]
                }
            },
            vc_objects=title_obj(
                "Regional Financial Performance vs. Budget",
                "USD Consolidated Revenue, Plan Attainment & Gross Margin %",
            ),
            sort_def=sort_by_measure("Total Revenue", "Descending"),
        )
    )

    return visuals


def build_financial_performance_visuals() -> list[dict[str, Any]]:
    """Module 2: Financial Performance Analytics (Approved Alternative 2A — Institutional P&L Command)."""
    visuals: list[dict[str, Any]] = []

    # 1. Dynamic Subtitle
    visuals.append(
        make_visual(
            "f01_subtitle",
            "card",
            204, 34, 522, 34, 1000,
            {"Values": {"projections": [meas_proj("Dynamic Fin Subtitle")]}},
            objects={
                "labels": [{"properties": {"fontSize": {"expr": {"Literal": {"Value": "7.5D"}}}, "color": {"solid": {"color": {"expr": {"Literal": {"Value": "'#64748B'"}}}}}}}],
                "categoryLabels": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
            },
            vc_objects={
                "background": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
                "border": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
                "title": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
            },
        )
    )

    # 2-4. Top Global Dropdown Slicers
    slicer_specs = [
        ("f02_slicer_year", 734, "dim_date", "fiscal_year", "Fiscal Year", 160),
        ("f03_slicer_region", 904, "dim_geography", "region_name", "Region", 172),
        ("f04_slicer_dept", 1086, "dim_department", "dept_name", "Department", 178),
    ]
    for idx, (vname, x, ent, col, lbl, w) in enumerate(slicer_specs, start=1):
        visuals.append(
            make_visual(
                vname,
                "slicer",
                x, 8, w, 58, 1000 + idx * 100,
                {"Values": {"projections": [col_proj(ent, col)]}},
                objects={
                    "data": [{"properties": {"mode": {"expr": {"Literal": {"Value": "'Dropdown'"}}}}}],
                    "header": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "text": {"expr": {"Literal": {"Value": f"'{lbl}'"}}}, "textSize": {"expr": {"Literal": {"Value": "8.5D"}}}}}],
                },
                vc_objects={"title": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}]},
            )
        )

    # 5-8. Four Uniform Financial Health KPI Cards (x=204, 472, 740, 1008; w=256)
    kpi_specs = [
        ("f05_kpi_opex", 204, "Total Operating Expenses", "Operating Expenses", "KPI Fin OpEx Sublabel"),
        ("f06_kpi_gm", 472, "Gross Margin % vs. Plan", "Gross Margin %", "KPI Fin GM Sublabel"),
        ("f07_kpi_leverage", 740, "Operating Leverage (OpEx %)", "OpEx Ratio %", "KPI Fin Leverage Sublabel"),
        ("f08_kpi_cogs", 1008, "Total Cost of Goods Sold", "COGS", "KPI Fin COGS Sublabel"),
    ]
    for idx, (vname, x, title_txt, m_name, sub_m) in enumerate(kpi_specs, start=1):
        visuals.append(
            make_visual(
                vname,
                "card",
                x, 76, 256, 96, 2000 + idx * 100,
                {"Values": {"projections": [meas_proj(m_name)]}},
                objects={
                    "categoryLabels": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
                },
                vc_objects={
                    "title": [
                        {
                            "properties": {
                                "show": {"expr": {"Literal": {"Value": "true"}}},
                                "text": {"expr": {"Literal": {"Value": f"'{title_txt}'"}}},
                                "fontSize": {"expr": {"Literal": {"Value": "10D"}}},
                            }
                        }
                    ],
                    "subTitle": [
                        {
                            "properties": {
                                "show": {"expr": {"Literal": {"Value": "true"}}},
                                "text": {
                                    "expr": {
                                        "Measure": {
                                            "Expression": {"SourceRef": {"Entity": "_Measures"}},
                                            "Property": sub_m,
                                        }
                                    }
                                },
                                "fontSize": {"expr": {"Literal": {"Value": "8.5D"}}},
                            }
                        }
                    ],
                },
            )
        )

    # 9. Left Hero: Complete 18-Account Structured P&L Statement (ordered by dim_account display_order)
    visuals.append(
        make_visual(
            "f09_pnl_table",
            "tableEx",
            204, 184, 652, 500, 3000,
            {
                "Values": {
                    "projections": [
                        col_proj("dim_account", "account_code", "Code"),
                        col_proj("dim_account", "account_name", "P&L Account"),
                        meas_proj("PnL Line Actual", display_name="Actual"),
                        meas_proj("PnL Line Budget", display_name="Budget"),
                        meas_proj("PnL Line Var % Label", display_name="Var vs Plan"),
                        meas_proj("PnL Line % of Revenue", display_name="% Rev"),
                    ]
                }
            },
            objects={
                "total": [{"properties": {"totals": {"expr": {"Literal": {"Value": "false"}}}}}],
            },
            vc_objects=title_obj(
                "Consolidated Management P&L Statement (18 Accounts)",
                "Ordered 4000-7200 | Actual vs. Budget & Polarity (Fav = Under Cost Plan / Above Rev Plan)",
            ),
        )
    )

    # 10. Right Top: Departmental OpEx Variance vs. Budget Bar (BQ-06)
    visuals.append(
        make_visual(
            "f10_dept_opex_bar",
            "clusteredBarChart",
            868, 184, 396, 244, 3100,
            {
                "Category": {"projections": [col_proj("dim_department", "dept_name")]},
                "Y": {"projections": [meas_proj("OpEx Var vs Budget $")]},
                "Tooltips": {"projections": [meas_proj("Operating Expenses"), meas_proj("Budget OpEx"), meas_proj("OpEx Var vs Budget %")]},
            },
            objects={
                "categoryAxis": [{"properties": {"showAxisTitle": {"expr": {"Literal": {"Value": "false"}}}, "maxMarginFactor": {"expr": {"Literal": {"Value": "44L"}}}}}],
                "valueAxis": [{"properties": {"showAxisTitle": {"expr": {"Literal": {"Value": "false"}}}, "labelDisplayUnits": {"expr": {"Literal": {"Value": "1000000D"}}}}}],
                "labels": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "labelDisplayUnits": {"expr": {"Literal": {"Value": "1000000D"}}}, "labelPrecision": {"expr": {"Literal": {"Value": "2L"}}}}}],
            },
            vc_objects=title_obj(
                "Departmental OpEx Variance vs. Budget",
                "USD Millions | Negative (-) = Favorable Savings vs. Plan",
            ),
            sort_def=sort_by_measure("OpEx Var vs Budget $", "Descending"),
        )
    )

    # 11. Right Bottom: Multi-Year Cost Structure & Operating Leverage (BQ-07 — native hundredPercentStackedColumnChart!)
    visuals.append(
        make_visual(
            "f11_leverage_stack",
            "hundredPercentStackedColumnChart",
            868, 440, 396, 244, 3200,
            {
                "Category": {"projections": [col_proj("dim_date", "fiscal_year")]},
                "Y": {
                    "projections": [
                        meas_proj("COGS % of Revenue", display_name="COGS %"),
                        meas_proj("OpEx Ratio %", display_name="OpEx %"),
                        meas_proj("Operating Margin %", display_name="EBIT %"),
                    ]
                },
            },
            objects={
                "categoryAxis": [{"properties": {"showAxisTitle": {"expr": {"Literal": {"Value": "false"}}}}}],
                "valueAxis": [{"properties": {"showAxisTitle": {"expr": {"Literal": {"Value": "false"}}}}}],
                "labels": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}}}],
                "dataPoint": [
                    {"selector": {"metadata": "_Measures.COGS % of Revenue"}, "properties": {"fill": {"solid": {"color": {"expr": {"Literal": {"Value": "'#14243A'"}}}}}}},
                    {"selector": {"metadata": "_Measures.OpEx Ratio %"}, "properties": {"fill": {"solid": {"color": {"expr": {"Literal": {"Value": "'#3B6E9C'"}}}}}}},
                    {"selector": {"metadata": "_Measures.Operating Margin %"}, "properties": {"fill": {"solid": {"color": {"expr": {"Literal": {"Value": "'#14B8A6'"}}}}}}},
                ],
            },
            vc_objects=title_obj(
                "Multi-Year Cost Structure & Operating Leverage",
                "% of Net Revenue (COGS % + OpEx % + EBIT % = 100%)",
            ),
            sort_def=sort_by_column("dim_date", "fiscal_year", "Ascending"),
        )
    )

    return visuals


def build_customer_product_visuals() -> list[dict[str, Any]]:
    """Module 3: Customer & Product Intelligence (Approved Alternative 3A — Commercial & Margin Diagnostics)."""
    visuals: list[dict[str, Any]] = []

    # 1. Dynamic Subtitle
    visuals.append(
        make_visual(
            "c01_subtitle",
            "card",
            204, 34, 522, 34, 1000,
            {"Values": {"projections": [meas_proj("Dynamic Comm Subtitle")]}},
            objects={
                "labels": [{"properties": {"fontSize": {"expr": {"Literal": {"Value": "7.5D"}}}, "color": {"solid": {"color": {"expr": {"Literal": {"Value": "'#64748B'"}}}}}}}],
                "categoryLabels": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
            },
            vc_objects={
                "background": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
                "border": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
                "title": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
            },
        )
    )

    # 2-4. Top Global Dropdown Slicers
    slicer_specs = [
        ("c02_slicer_year", 734, "dim_date", "fiscal_year", "Fiscal Year", 160),
        ("c03_slicer_seg", 904, "dim_customer", "segment", "Segment", 172),
        ("c04_slicer_bu", 1086, "dim_business_unit", "bu_code", "Business Unit", 178),
    ]
    for idx, (vname, x, ent, col, lbl, w) in enumerate(slicer_specs, start=1):
        visuals.append(
            make_visual(
                vname,
                "slicer",
                x, 8, w, 58, 1000 + idx * 100,
                {"Values": {"projections": [col_proj(ent, col)]}},
                objects={
                    "data": [{"properties": {"mode": {"expr": {"Literal": {"Value": "'Dropdown'"}}}}}],
                    "header": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "text": {"expr": {"Literal": {"Value": f"'{lbl}'"}}}, "textSize": {"expr": {"Literal": {"Value": "8.5D"}}}}}],
                },
                vc_objects={"title": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}]},
            )
        )

    # 5-9. Five Uniform Commercial KPI Cards (x=204, 418, 632, 846, 1060; w=204)
    kpi_specs = [
        ("c05_kpi_cust", 204, "Active Customers", "Active Customers", "KPI Comm Cust Sublabel"),
        ("c06_kpi_conc", 418, "Top-10 Concentration", "Top 10 Customer Concentration %", "KPI Comm Conc Sublabel"),
        ("c07_kpi_disc", 632, "Average Discount %", "Avg Discount Rate %", "KPI Comm Disc Sublabel"),
        ("c08_kpi_gm", 846, "Blended Gross Margin", "Gross Margin %", "KPI Comm GM Sublabel"),
        ("c09_kpi_shock", 1060, "Peak Supplier Shock", "Supplier Shock Max (bps)", "KPI Comm Shock Sublabel"),
    ]
    for idx, (vname, x, title_txt, m_name, sub_m) in enumerate(kpi_specs, start=1):
        visuals.append(
            make_visual(
                vname,
                "card",
                x, 76, 204, 96, 2000 + idx * 100,
                {"Values": {"projections": [meas_proj(m_name)]}},
                objects={
                    "categoryLabels": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
                },
                vc_objects={
                    "title": [
                        {
                            "properties": {
                                "show": {"expr": {"Literal": {"Value": "true"}}},
                                "text": {"expr": {"Literal": {"Value": f"'{title_txt}'"}}},
                                "fontSize": {"expr": {"Literal": {"Value": "10D"}}},
                            }
                        }
                    ],
                    "subTitle": [
                        {
                            "properties": {
                                "show": {"expr": {"Literal": {"Value": "true"}}},
                                "text": {
                                    "expr": {
                                        "Measure": {
                                            "Expression": {"SourceRef": {"Entity": "_Measures"}},
                                            "Property": sub_m,
                                        }
                                    }
                                },
                                "fontSize": {"expr": {"Literal": {"Value": "8.5D"}}},
                            }
                        }
                    ],
                },
            )
        )

    # 10. Mid-Left: Customer Segment Revenue & Margin Mix (BQ-10)
    visuals.append(
        make_visual(
            "c10_segment_bar",
            "clusteredBarChart",
            204, 184, 524, 244, 3000,
            {
                "Category": {"projections": [col_proj("dim_customer", "segment")]},
                "Y": {"projections": [meas_proj("Total Revenue")]},
                "Tooltips": {"projections": [meas_proj("Gross Margin %"), meas_proj("Customer Segment Share %"), meas_proj("Active Customers"), meas_proj("ARPC")]},
            },
            objects={
                "categoryAxis": [{"properties": {"showAxisTitle": {"expr": {"Literal": {"Value": "false"}}}, "maxMarginFactor": {"expr": {"Literal": {"Value": "38L"}}}}}],
                "valueAxis": [{"properties": {"showAxisTitle": {"expr": {"Literal": {"Value": "false"}}}, "labelDisplayUnits": {"expr": {"Literal": {"Value": "1000000D"}}}}}],
                "labels": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "labelDisplayUnits": {"expr": {"Literal": {"Value": "1000000D"}}}, "labelPrecision": {"expr": {"Literal": {"Value": "1L"}}}}}],
            },
            vc_objects=title_obj(
                "Customer Segment Revenue & Margin Mix",
                "USD Net Revenue (Hover for Gross Margin %, Share % & ARPC)",
            ),
            sort_def=sort_by_measure("Total Revenue", "Descending"),
        )
    )

    # 11. Mid-Right: Product Category Revenue & Margin Profile (BQ-11)
    visuals.append(
        make_visual(
            "c11_category_bar",
            "clusteredBarChart",
            740, 184, 524, 244, 3100,
            {
                "Category": {"projections": [col_proj("dim_product", "category")]},
                "Y": {"projections": [meas_proj("Total Revenue")]},
                "Tooltips": {"projections": [meas_proj("Gross Margin %"), meas_proj("Avg Discount Rate %"), meas_proj("COGS")]},
            },
            objects={
                "categoryAxis": [{"properties": {"showAxisTitle": {"expr": {"Literal": {"Value": "false"}}}, "maxMarginFactor": {"expr": {"Literal": {"Value": "42L"}}}}}],
                "valueAxis": [{"properties": {"showAxisTitle": {"expr": {"Literal": {"Value": "false"}}}, "labelDisplayUnits": {"expr": {"Literal": {"Value": "1000000D"}}}}}],
                "labels": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "labelDisplayUnits": {"expr": {"Literal": {"Value": "1000000D"}}}, "labelPrecision": {"expr": {"Literal": {"Value": "1L"}}}}}],
            },
            vc_objects=title_obj(
                "Product Category Revenue & Margin Profile",
                "USD Net Revenue (Hover for Gross Margin % — Software 74% vs. Hardware 34%)",
            ),
            sort_def=sort_by_measure("Total Revenue", "Descending"),
        )
    )

    # 12. Bottom-Left: Supplier COGS Exposure & Post-Jul 2024 Margin Shock (BQ-12)
    visuals.append(
        make_visual(
            "c12_supplier_shock_table",
            "tableEx",
            204, 440, 524, 244, 4000,
            {
                "Values": {
                    "projections": [
                        col_proj("dim_supplier", "supplier_name", "Supplier"),
                        meas_proj("COGS", display_name="COGS"),
                        meas_proj("Pre-Jul2024 Gross Margin %", display_name="Pre-Jul24"),
                        meas_proj("Post-Jul2024 Gross Margin %", display_name="Post-Jul24"),
                        meas_proj("Supplier Shock GM Delta (bps)", display_name="Shock bps"),
                    ]
                }
            },
            vc_objects=title_obj(
                "Supplier COGS Exposure & Post-Jul 2024 Margin Shock",
                "Sorted by Largest Shock — SUP-001 (-698 bps) & SUP-004 (-696 bps) Top",
            ),
            sort_def=sort_by_measure("Supplier Shock GM Delta (bps)", "Ascending"),
        )
    )

    # 13. Bottom-Right: Country Revenue, Margin & Discounting Leakage (BQ-13)
    visuals.append(
        make_visual(
            "c13_country_discount_table",
            "tableEx",
            740, 440, 524, 244, 4100,
            {
                "Values": {
                    "projections": [
                        col_proj("dim_geography", "country_name", "Country"),
                        meas_proj("Total Revenue", display_name="Revenue"),
                        meas_proj("Revenue YoY %", display_name="YoY %"),
                        meas_proj("Gross Margin %", display_name="GM %"),
                        meas_proj("Avg Discount Rate %", display_name="Avg Disc %"),
                    ]
                }
            },
            vc_objects=title_obj(
                "Country Revenue, Margin & Discounting Leakage",
                "Sorted by Revenue — France (9.5-10.5%) & UK (9.3%) Discount Leakage",
            ),
            sort_def=sort_by_measure("Total Revenue", "Descending"),
        )
    )

    return visuals


def build_qa_reconciliation_visuals() -> list[dict[str, Any]]:
    return [
        make_visual(
            "qa01_annual_pnl_table",
            "tableEx",
            24, 24, 1232, 420, 1000,
            {
                "Values": {
                    "projections": [
                        col_proj("dim_date", "fiscal_year"),
                        meas_proj("Total Revenue"),
                        meas_proj("COGS"),
                        meas_proj("Gross Profit"),
                        meas_proj("Gross Margin %"),
                        meas_proj("Operating Expenses"),
                        meas_proj("Operating Profit (EBIT)"),
                        meas_proj("Non-Operating & Tax"),
                        meas_proj("Net Profit"),
                        meas_proj("Net Profit Margin %"),
                    ]
                }
            },
            vc_objects=title_obj(
                "Three-Way Reconciliation Verification (PostgreSQL = Excel = Power BI)",
                "Expected 4-Yr Totals: Revenue $847,945,543.61 | COGS $438,886,914.07 | OpEx $232,901,367.00 | Net Profit $133,766,077.78",
            ),
        ),
        make_visual(
            "qa02_total_budget_card",
            "card",
            24, 464, 380, 120, 1100,
            {"Values": {"projections": [meas_proj("Total Budget (All P&L)")]}},
            vc_objects=title_obj(
                "Total Budget (All 18 P&L Accounts)",
                "Expected Control Total: $1,552,846,288.99",
            ),
        ),
        make_visual(
            "qa03_top10_conc_card",
            "card",
            424, 464, 380, 120, 1200,
            {"Values": {"projections": [meas_proj("Top 10 Customer Concentration %")]}},
            vc_objects=title_obj(
                "Top-10 Customer Concentration %",
                "Expected 4-Yr Baseline: 17.0% (16.98%)",
            ),
        ),
        make_visual(
            "qa04_disclosure_card",
            "card",
            24, 620, 1232, 64, 1300,
            {"Values": {"projections": [meas_proj("Data Disclosure Footer")]}},
            objects={
                "labels": [{"properties": {"fontSize": {"expr": {"Literal": {"Value": "10D"}}}, "color": {"solid": {"color": {"expr": {"Literal": {"Value": "'#64748B'"}}}}}}}],
                "categoryLabels": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
            },
            vc_objects={"title": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}]},
        ),
    ]


def build_pbip() -> dict[str, Any]:
    sm_dir = PBI_DIR / f"{PROJECT_NAME}.SemanticModel"
    sm_def = sm_dir / "definition"
    sm_tables = sm_def / "tables"

    rpt_dir = PBI_DIR / f"{PROJECT_NAME}.Report"
    rpt_def = rpt_dir / "definition"
    rpt_pages = rpt_def / "pages"
    rpt_reg_res = rpt_dir / "StaticResources" / "RegisteredResources"
    rpt_shr_res = rpt_dir / "StaticResources" / "SharedResources" / "BaseThemes"

    # Preserve local Power BI Desktop cache (.pbi/) across rebuilds so users do not lose cached data unnecessarily
    for sub in (sm_def, rpt_def, rpt_dir / "StaticResources"):
        if sub.exists():
            shutil.rmtree(sub)

    sm_tables.mkdir(parents=True, exist_ok=True)
    rpt_pages.mkdir(parents=True, exist_ok=True)
    rpt_reg_res.mkdir(parents=True, exist_ok=True)
    rpt_shr_res.mkdir(parents=True, exist_ok=True)

    # 1. Root .pbip shortcut file (EXACT official Microsoft pbipProperties/1.0.0 schema!)
    pbip_path = PBI_DIR / f"{PROJECT_NAME}.pbip"
    write_json(
        pbip_path,
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
            "version": "1.0",
            "artifacts": [{"report": {"path": f"{PROJECT_NAME}.Report"}}],
            "settings": {"enableAutoRecovery": True},
        },
    )

    # 2. SemanticModel definition.pbism
    write_json(
        sm_dir / "definition.pbism",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
            "version": "4.0",
            "settings": {},
        },
    )

    # 3. database.tmdl
    (sm_def / "database.tmdl").write_text(
        f"database '{PROJECT_NAME}'\n\tcompatibilityLevel: 1567\n",
        encoding="utf-8",
        newline="\n",
    )

    # 4. Extract all 14 tables (12 dw + dim_waterfall_bridge + _Measures merged with Phase 6 UX measures!)
    all_tables: dict[str, str] = {}
    all_tables.update(split_tables_from_tmdl(TMDL_SRC_DIR / "01_load_star_schema_tables.tmdl"))
    all_tables.update(split_tables_from_tmdl(TMDL_SRC_DIR / "04_phase6_executive_dashboard_extras.tmdl"))
    all_tables.update(split_tables_from_tmdl(TMDL_SRC_DIR / "03_finsight_dax_measures.tmdl"))

    # Merge Phase 6 + Phase 7 ref table _Measures measures right before column Placeholder in _Measures.tmdl
    extra_p6 = extract_ref_measures_block(TMDL_SRC_DIR / "04_phase6_executive_dashboard_extras.tmdl", "_Measures")
    extra_p7 = extract_ref_measures_block(TMDL_SRC_DIR / "05_phase7_financial_commercial_measures.tmdl", "_Measures")
    meas_tmdl = all_tables["_Measures"]
    anchor = "\tcolumn Placeholder"
    assert anchor in meas_tmdl, "Expected column Placeholder in _Measures"
    all_tables["_Measures"] = meas_tmdl.replace(anchor, extra_p6 + "\n" + extra_p7 + "\n" + anchor)

    for tname, tcontent in all_tables.items():
        (sm_tables / f"{tname}.tmdl").write_text(tcontent, encoding="utf-8", newline="\n")

    # 5. relationships.tmdl
    rels_content = extract_relationships_tmdl(TMDL_SRC_DIR / "02_star_schema_relationships.tmdl")
    (sm_def / "relationships.tmdl").write_text(rels_content, encoding="utf-8", newline="\n")

    # 6. model.tmdl
    ref_lines = "\n".join(f"ref table {tname}" for tname in all_tables.keys())
    model_tmdl = (
        "model Model\n"
        "\tculture: en-US\n"
        "\tdefaultPowerBIDataSourceVersion: powerBI_V3\n"
        "\tsourceQueryCulture: en-US\n"
        "\tdataAccessOptions\n"
        "\t\tlegacyRedirects\n"
        "\t\treturnErrorValuesAsNull\n"
        "\n"
        f"{ref_lines}\n"
    )
    (sm_def / "model.tmdl").write_text(model_tmdl, encoding="utf-8", newline="\n")

    # 7. Report definition.pbir
    write_json(
        rpt_dir / "definition.pbir",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json",
            "version": "4.0",
            "datasetReference": {"byPath": {"path": f"../{PROJECT_NAME}.SemanticModel"}},
        },
    )

    # 8. Copy genuine Microsoft BaseTheme CY24SU10.json + FinSight theme + Boardroom SVG background
    if PBI_BASE_THEME_SRC.exists():
        shutil.copy2(PBI_BASE_THEME_SRC, rpt_shr_res / "CY24SU10.json")
    else:
        raise FileNotFoundError(f"BaseTheme not found at {PBI_BASE_THEME_SRC}")

    shutil.copy2(THEME_SRC, rpt_reg_res / "finsight-theme.json")
    shutil.copy2(BG_SVG_EXEC, rpt_reg_res / "finsight_exec_boardroom_bg.svg")
    shutil.copy2(BG_SVG_FIN, rpt_reg_res / "finsight_financial_perf_bg.svg")
    shutil.copy2(BG_SVG_COMM, rpt_reg_res / "finsight_customer_product_bg.svg")

    # 9. PBIR definition/version.json
    write_json(
        rpt_def / "version.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/versionMetadata/1.0.0/schema.json",
            "version": "2.0.0",
        },
    )

    # 10. PBIR definition/report.json
    write_json(
        rpt_def / "report.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/report/3.0.0/schema.json",
            "themeCollection": {
                "baseTheme": {
                    "name": "CY24SU10",
                    "reportVersionAtImport": {"visual": "2.1.0", "report": "3.0.0", "page": "2.0.0"},
                    "type": "SharedResources",
                },
                "customTheme": {
                    "name": "finsight-theme.json",
                    "reportVersionAtImport": {"visual": "2.1.0", "report": "3.0.0", "page": "2.0.0"},
                    "type": "RegisteredResources",
                },
            },
            "resourcePackages": [
                {
                    "name": "SharedResources",
                    "type": "SharedResources",
                    "items": [
                        {"name": "CY24SU10", "path": "BaseThemes/CY24SU10.json", "type": "BaseTheme"}
                    ],
                },
                {
                    "name": "RegisteredResources",
                    "type": "RegisteredResources",
                    "items": [
                        {"name": "finsight-theme.json", "path": "finsight-theme.json", "type": "CustomTheme"},
                        {"name": "finsight_exec_boardroom_bg.svg", "path": "finsight_exec_boardroom_bg.svg", "type": "Image"},
                        {"name": "finsight_financial_perf_bg.svg", "path": "finsight_financial_perf_bg.svg", "type": "Image"},
                        {"name": "finsight_customer_product_bg.svg", "path": "finsight_customer_product_bg.svg", "type": "Image"},
                    ],
                },
            ],
        },
    )

    # 11. Pages: Executive Overview (1), Financial Performance (2), Customer & Product (3), QA Reconciliation (4)
    p1_id = "executive_overview_01"
    p2_id = "financial_performance_02"
    p3_id = "customer_product_03"
    p4_id = "qa_reconciliation_04"
    write_json(
        rpt_pages / "pages.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.0.0/schema.json",
            "pageOrder": [p1_id, p2_id, p3_id, p4_id],
            "activePageName": p1_id,
        },
    )

    def make_page_with_bg(page_id: str, display_name: str, bg_svg_name: str) -> dict[str, Any]:
        return {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.0.0/schema.json",
            "name": page_id,
            "displayName": display_name,
            "displayOption": "FitToPage",
            "height": 720,
            "width": 1280,
            "objects": {
                "background": [
                    {
                        "properties": {
                            "transparency": {"expr": {"Literal": {"Value": "0D"}}},
                            "image": {
                                "image": {
                                    "name": {"expr": {"Literal": {"Value": f"'{bg_svg_name}'"}}},
                                    "url": {
                                        "expr": {
                                            "ResourcePackageItem": {
                                                "PackageName": "RegisteredResources",
                                                "PackageType": 1,
                                                "ItemName": bg_svg_name,
                                            }
                                        }
                                    },
                                    "scaling": {"expr": {"Literal": {"Value": "'Fit'"}}},
                                }
                            },
                        }
                    }
                ]
            },
        }

    # Page 1: Executive Overview (Alternative A)
    write_json(rpt_pages / p1_id / "page.json", make_page_with_bg(p1_id, "Executive Overview", "finsight_exec_boardroom_bg.svg"))
    exec_visuals = build_executive_overview_visuals()
    for vis in exec_visuals:
        write_json(rpt_pages / p1_id / "visuals" / vis["name"] / "visual.json", vis)

    # Page 2: Financial Performance (Alternative 2A)
    write_json(rpt_pages / p2_id / "page.json", make_page_with_bg(p2_id, "Financial Performance", "finsight_financial_perf_bg.svg"))
    fin_visuals = build_financial_performance_visuals()
    for vis in fin_visuals:
        write_json(rpt_pages / p2_id / "visuals" / vis["name"] / "visual.json", vis)

    # Page 3: Customer & Product (Alternative 3A)
    write_json(rpt_pages / p3_id / "page.json", make_page_with_bg(p3_id, "Customer & Product", "finsight_customer_product_bg.svg"))
    comm_visuals = build_customer_product_visuals()
    for vis in comm_visuals:
        write_json(rpt_pages / p3_id / "visuals" / vis["name"] / "visual.json", vis)

    # Page 4: QA Reconciliation
    write_json(
        rpt_pages / p4_id / "page.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.0.0/schema.json",
            "name": p4_id,
            "displayName": "QA Reconciliation",
            "displayOption": "FitToPage",
            "height": 720,
            "width": 1280,
        },
    )
    qa_visuals = build_qa_reconciliation_visuals()
    for vis in qa_visuals:
        write_json(rpt_pages / p4_id / "visuals" / vis["name"] / "visual.json", vis)

    # Also update unified FinSight_ALL_IN_ONE.tmdl to include Phase 6 + Phase 7 measures!
    t1 = (TMDL_SRC_DIR / "01_load_star_schema_tables.tmdl").read_text(encoding="utf-8").splitlines()[1:]
    t2 = (TMDL_SRC_DIR / "02_star_schema_relationships.tmdl").read_text(encoding="utf-8").splitlines()[1:]
    t3 = (TMDL_SRC_DIR / "03_finsight_dax_measures.tmdl").read_text(encoding="utf-8").splitlines()[1:]
    t4 = (TMDL_SRC_DIR / "04_phase6_executive_dashboard_extras.tmdl").read_text(encoding="utf-8").splitlines()[1:]
    t5 = (TMDL_SRC_DIR / "05_phase7_financial_commercial_measures.tmdl").read_text(encoding="utf-8").splitlines()[1:]
    combined = (
        "createOrReplace\n\n"
        + "\n".join(t1).strip("\n")
        + "\n\n"
        + "\n".join(t2).strip("\n")
        + "\n\n"
        + "\n".join(t3).strip("\n")
        + "\n\n"
        + "\n".join(t4).strip("\n")
        + "\n\n"
        + "\n".join(t5).strip("\n")
        + "\n"
    )
    (TMDL_SRC_DIR / "FinSight_ALL_IN_ONE.tmdl").write_text(combined, encoding="utf-8", newline="\n")

    return {
        "pbip_file": str(pbip_path.relative_to(ROOT_DIR)),
        "tables": list(all_tables.keys()),
        "table_count": len(all_tables),
        "base_theme_copied": (rpt_shr_res / "CY24SU10.json").exists(),
        "pages": ["Executive Overview", "Financial Performance", "Customer & Product", "QA Reconciliation"],
        "executive_overview_visuals": len(exec_visuals),
        "financial_performance_visuals": len(fin_visuals),
        "customer_product_visuals": len(comm_visuals),
        "qa_reconciliation_visuals": len(qa_visuals),
    }


if __name__ == "__main__":
    info = build_pbip()
    print(json.dumps(info, indent=2))
