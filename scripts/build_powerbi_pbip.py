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
BG_SVG_FCST = PBI_DIR / "assets" / "finsight_forecasting_bg.svg"
BG_SVG_SCEN = PBI_DIR / "assets" / "finsight_scenarios_bg.svg"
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
        elif m_ref or re.match(r"^\trelationship\s+", line):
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
    capturing = False
    for line in txt.splitlines():
        if line.lstrip().startswith("//"):
            continue
        if re.match(r"^\trelationship\s+", line):
            capturing = True
        elif re.match(r"^\t(table|ref table)\s+", line):
            capturing = False
        if capturing:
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


def build_financial_forecasting_visuals() -> list[dict[str, Any]]:
    """Module 4: Financial Forecasting (Approved Alternative 4A — Trajectory & Accuracy Command)."""
    visuals: list[dict[str, Any]] = []

    # 1. Dynamic Subtitle
    visuals.append(
        make_visual(
            "m4_01_subtitle",
            "card",
            204, 34, 522, 34, 1000,
            {"Values": {"projections": [meas_proj("Dynamic Fcst Subtitle")]}},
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

    # 2-4. Global Slicers
    slicer_specs = [
        ("m4_02_slicer_scen", 734, "dim_scenario", "scenario_name", "Scenario", 160),
        ("m4_03_slicer_reg", 904, "dim_geography", "region_name", "Region", 172),
        ("m4_04_slicer_bu", 1086, "dim_business_unit", "bu_code", "Business Unit", 178),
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

    # 5-8. Four Forecast KPI Cards (x=204, 472, 740, 1008; w=256)
    kpi_specs = [
        ("m4_05_kpi_rev", 204, "FY2026 Forecast Revenue", "Forecast Revenue (Forward)", "KPI Fcst Rev Sublabel"),
        ("m4_06_kpi_opex", 472, "FY2026 Forecast OpEx", "Forecast OpEx (Forward)", "KPI Fcst OpEx Sublabel"),
        ("m4_07_kpi_np", 740, "FY2026 Forecast Net Profit", "Forecast Net Profit (Forward)", "KPI Fcst NP Sublabel"),
        ("m4_08_kpi_wape", 1008, "FY25 Unseen Holdout WAPE", "Holdout Revenue WAPE %", "KPI Fcst WAPE Sublabel"),
    ]
    for idx, (vname, x, title_txt, m_name, sub_m) in enumerate(kpi_specs, start=1):
        visuals.append(
            make_visual(
                vname,
                "card",
                x, 76, 256, 96, 2000 + idx * 100,
                {"Values": {"projections": [meas_proj(m_name)]}},
                objects={"categoryLabels": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}]},
                vc_objects={
                    "title": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "text": {"expr": {"Literal": {"Value": f"'{title_txt}'"}}}, "fontSize": {"expr": {"Literal": {"Value": "10D"}}}}}],
                    "subTitle": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "text": {"expr": {"Measure": {"Expression": {"SourceRef": {"Entity": "_Measures"}}, "Property": sub_m}}}, "fontSize": {"expr": {"Literal": {"Value": "8.5D"}}}}}],
                },
            )
        )

    # 9. Hero 60-Month Actual + FY2026 Forecast & 80% Confidence Bounds Line Chart (BQ-14 — Continuous Monthly Axis!)
    visuals.append(
        make_visual(
            "m4_09_forecast_line",
            "lineChart",
            204, 184, 1060, 244, 3000,
            {
                "Category": {"projections": [col_proj("dim_date", "month_start_date")]},
                "Y": {
                    "projections": [
                        meas_proj("Total Revenue", display_name="Actual Revenue"),
                        meas_proj("Forecast Revenue (Forward)", display_name="FY26 Forecast"),
                        meas_proj("Forecast Revenue Lower 80%", display_name="Lower 80%"),
                        meas_proj("Forecast Revenue Upper 80%", display_name="Upper 80%"),
                    ]
                },
            },
            objects={
                "categoryAxis": [{"properties": {"showAxisTitle": {"expr": {"Literal": {"Value": "false"}}}, "axisType": {"expr": {"Literal": {"Value": "'Scalar'"}}}}}],
                "valueAxis": [{"properties": {"showAxisTitle": {"expr": {"Literal": {"Value": "false"}}}, "labelDisplayUnits": {"expr": {"Literal": {"Value": "1000000D"}}}}}],
                "dataPoint": [
                    {"selector": {"metadata": "_Measures.Total Revenue"}, "properties": {"fill": {"solid": {"color": {"expr": {"Literal": {"Value": "'#14243A'"}}}}}}},
                    {"selector": {"metadata": "_Measures.Forecast Revenue (Forward)"}, "properties": {"fill": {"solid": {"color": {"expr": {"Literal": {"Value": "'#14B8A6'"}}}}}}},
                    {"selector": {"metadata": "_Measures.Forecast Revenue Lower 80%"}, "properties": {"fill": {"solid": {"color": {"expr": {"Literal": {"Value": "'#94A3B8'"}}}}}}},
                    {"selector": {"metadata": "_Measures.Forecast Revenue Upper 80%"}, "properties": {"fill": {"solid": {"color": {"expr": {"Literal": {"Value": "'#CBD5E1'"}}}}}}},
                ],
            },
            vc_objects=title_obj(
                "60-Month Revenue Trajectory: FY2022-FY2025 Actuals vs. FY2026 Forecast & 80% Band",
                "USD Millions | Navy = Historical Actuals (48M) | Teal = FY2026 Forecast (12M) | Slate = 80% Prediction Bounds",
            ),
            sort_def=sort_by_column("dim_date", "month_start_date", "Ascending"),
        )
    )

    # 10. Bottom-Left: Monthly Seasonal Profile (Revenue Bars + OpEx Line, BQ-15)
    visuals.append(
        make_visual(
            "m4_10_seasonality",
            "lineClusteredColumnComboChart",
            204, 440, 524, 244, 4000,
            {
                "Category": {"projections": [col_proj("dim_date", "month_short")]},
                "Y": {"projections": [meas_proj("Revenue Seasonal Index", display_name="Revenue Index")]},
                "Y2": {"projections": [meas_proj("OpEx Seasonal Index", display_name="OpEx Index")]},
            },
            objects={
                "categoryAxis": [{"properties": {"showAxisTitle": {"expr": {"Literal": {"Value": "false"}}}}}],
                "valueAxis": [{"properties": {"showAxisTitle": {"expr": {"Literal": {"Value": "false"}}}, "secShow": {"expr": {"Literal": {"Value": "true"}}}, "secShowAxisTitle": {"expr": {"Literal": {"Value": "false"}}}}}],
                "dataPoint": [
                    {"selector": {"metadata": "_Measures.Revenue Seasonal Index"}, "properties": {"fill": {"solid": {"color": {"expr": {"Literal": {"Value": "'#14243A'"}}}}}}},
                    {"selector": {"metadata": "_Measures.OpEx Seasonal Index"}, "properties": {"fill": {"solid": {"color": {"expr": {"Literal": {"Value": "'#DC5656'"}}}}}}},
                ],
            },
            vc_objects=title_obj(
                "Monthly Seasonal Profile: Revenue vs. OpEx Index",
                "1.00x = Monthly Avg | Dec Peak 1.31x Revenue vs. 1.13x OpEx",
            ),
        )
    )

    # 11. Bottom-Right: FY2025 Unseen Holdout Backtest Scorecard (BQ-16)
    visuals.append(
        make_visual(
            "m4_11_backtest_table",
            "tableEx",
            740, 440, 524, 244, 4100,
            {
                "Values": {
                    "projections": [
                        col_proj("dim_backtest_models", "model_label", "Candidate Model"),
                        col_proj("dim_backtest_models", "rev_wape", "Rev WAPE"),
                        col_proj("dim_backtest_models", "rev_bias", "Bias %"),
                        col_proj("dim_backtest_models", "opex_wape", "OpEx WAPE"),
                        col_proj("dim_backtest_models", "net_profit_wape", "Net Pft WAPE"),
                    ]
                }
            },
            objects={"total": [{"properties": {"totals": {"expr": {"Literal": {"Value": "false"}}}}}]},
            vc_objects=title_obj(
                "FY2025 Unseen Holdout Backtest Scorecard (Train FY22-24 -> Test FY25)",
                "Champion Blended ETS Beats Seasonal Naive Across Revenue, OpEx & Net Profit",
            ),
        )
    )

    return visuals


def build_strategic_scenarios_visuals() -> list[dict[str, Any]]:
    """Module 5: Strategic Scenario Analysis (Approved Alternative 5A — Executive What-If Simulator)."""
    visuals: list[dict[str, Any]] = []

    # 1. Dynamic Active Levers Subtitle
    visuals.append(
        make_visual(
            "m5_01_subtitle",
            "card",
            204, 34, 522, 34, 1000,
            {"Values": {"projections": [meas_proj("Dynamic Scen Subtitle")]}},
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

    # 2-5. Four Live Simulated KPI Hero Cards (x=204, 472, 740, 1008; w=256)
    kpi_specs = [
        ("m5_02_kpi_rev", 204, "Simulated FY26 Revenue", "Simulated FY26 Revenue", "KPI Sim Rev Sublabel"),
        ("m5_03_kpi_gm", 472, "Simulated Gross Margin", "Simulated FY26 Gross Margin %", "KPI Sim GM Sublabel"),
        ("m5_04_kpi_ebit", 740, "Simulated FY26 EBIT", "Simulated FY26 EBIT", "KPI Sim EBIT Sublabel"),
        ("m5_05_kpi_np", 1008, "Simulated Net Profit", "Simulated FY26 Net Profit", "KPI Sim NP Sublabel"),
    ]
    for idx, (vname, x, title_txt, m_name, sub_m) in enumerate(kpi_specs, start=1):
        visuals.append(
            make_visual(
                vname,
                "card",
                x, 76, 256, 96, 2000 + idx * 100,
                {"Values": {"projections": [meas_proj(m_name)]}},
                objects={"categoryLabels": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}]},
                vc_objects={
                    "title": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "text": {"expr": {"Literal": {"Value": f"'{title_txt}'"}}}, "fontSize": {"expr": {"Literal": {"Value": "10D"}}}}}],
                    "subTitle": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "text": {"expr": {"Measure": {"Expression": {"SourceRef": {"Entity": "_Measures"}}, "Property": sub_m}}}, "fontSize": {"expr": {"Literal": {"Value": "8.5D"}}}}}],
                },
            )
        )

    # 6-9. Left 30% Interactive What-If Levers (4 Native Single-Value Dropdown/Slider Controls, x=204, w=296)
    lever_specs = [
        ("m5_06_sl_vol", 184, "param_volume_growth", "volume_growth_pct", "1. Volume Growth Lever (%)"),
        ("m5_07_sl_prc", 311, "param_pricing_lever", "pricing_lever_pct", "2. Pricing / Discount Recovery (%)"),
        ("m5_08_sl_cogs", 438, "param_cogs_inflation", "cogs_inflation_pct", "3. COGS / Supplier Inflation (%)"),
        ("m5_09_sl_opex", 565, "param_opex_shift", "opex_shift_pct", "4. OpEx Optimization / Shift (%)"),
    ]
    for idx, (vname, y, ent, col, lbl) in enumerate(lever_specs, start=1):
        visuals.append(
            make_visual(
                vname,
                "slicer",
                204, y, 296, 119, 3000 + idx * 50,
                {"Values": {"projections": [col_proj(ent, col)]}},
                objects={
                    "data": [{"properties": {"mode": {"expr": {"Literal": {"Value": "'Dropdown'"}}}}}],
                    "header": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "text": {"expr": {"Literal": {"Value": f"'{lbl}'"}}}, "textSize": {"expr": {"Literal": {"Value": "9.5D"}}}}}],
                },
                vc_objects={
                    "title": [{"properties": {"show": {"expr": {"Literal": {"Value": "false"}}}}}],
                },
            )
        )

    # 10. Right Top: Best / Base / Worst + Live Custom What-If Net Profit Bar (BQ-17)
    visuals.append(
        make_visual(
            "m5_10_scenario_bar",
            "clusteredBarChart",
            512, 184, 752, 244, 3500,
            {
                "Category": {"projections": [col_proj("dim_scenario_compare", "scenario_label")]},
                "Y": {"projections": [meas_proj("Scenario Compare Net Profit")]},
                "Tooltips": {"projections": [meas_proj("Scenario Compare Revenue"), meas_proj("Scenario Compare Gross Margin %"), meas_proj("Scenario Compare Net Margin %")]},
            },
            objects={
                "categoryAxis": [{"properties": {"showAxisTitle": {"expr": {"Literal": {"Value": "false"}}}, "maxMarginFactor": {"expr": {"Literal": {"Value": "32L"}}}}}],
                "valueAxis": [{"properties": {"showAxisTitle": {"expr": {"Literal": {"Value": "false"}}}, "labelDisplayUnits": {"expr": {"Literal": {"Value": "1000000D"}}}}}],
                "labels": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "labelDisplayUnits": {"expr": {"Literal": {"Value": "1000000D"}}}, "labelPrecision": {"expr": {"Literal": {"Value": "2L"}}}}}],
            },
            vc_objects=title_obj(
                "FY2026 Strategic Scenarios vs. Live Custom What-If Net Profit",
                "USD Millions | $22.10M Strategic Profit Swing ($35.44M Worst to $57.54M Best)",
            ),
        )
    )

    # 11. Right Bottom-Left: Scenario P&L Matrix Table (BQ-17 — widened to 418px so NM% fits cleanly)
    visuals.append(
        make_visual(
            "m5_11_scenario_table",
            "tableEx",
            512, 440, 418, 244, 4000,
            {
                "Values": {
                    "projections": [
                        col_proj("dim_scenario_compare", "scenario_label", "Scenario"),
                        meas_proj("Scenario Compare Revenue", display_name="Revenue"),
                        meas_proj("Scenario Compare Gross Margin %", display_name="GM %"),
                        meas_proj("Scenario Compare Net Profit", display_name="Net Profit"),
                        meas_proj("Scenario Compare Net Margin %", display_name="NM %"),
                    ]
                }
            },
            objects={"total": [{"properties": {"totals": {"expr": {"Literal": {"Value": "false"}}}}}]},
            vc_objects=title_obj(
                "Scenario P&L Summary Matrix",
                "FY25 Actual, FY26 Worst/Base/Best & Live What-If",
            ),
        )
    )

    # 12. Right Bottom-Right: +1% Lever Tornado Sensitivity Bar (BQ-19)
    visuals.append(
        make_visual(
            "m5_12_tornado_bar",
            "clusteredBarChart",
            940, 440, 324, 244, 4100,
            {
                "Category": {"projections": [col_proj("dim_tornado_levers", "lever_name")]},
                "Y": {"projections": [meas_proj("Tornado 1% Net Profit Impact")]},
            },
            objects={
                "categoryAxis": [{"properties": {"showAxisTitle": {"expr": {"Literal": {"Value": "false"}}}, "maxMarginFactor": {"expr": {"Literal": {"Value": "44L"}}}}}],
                "valueAxis": [{"properties": {"showAxisTitle": {"expr": {"Literal": {"Value": "false"}}}, "labelDisplayUnits": {"expr": {"Literal": {"Value": "1000000D"}}}}}],
                "labels": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "labelDisplayUnits": {"expr": {"Literal": {"Value": "1000000D"}}}, "labelPrecision": {"expr": {"Literal": {"Value": "2L"}}}}}],
            },
            vc_objects=title_obj(
                "1% Lever Tornado Sensitivity",
                "After-Tax Net Profit Lift | Pricing = 2.0x Volume",
            ),
            sort_def=sort_by_measure("Tornado 1% Net Profit Impact", "Descending"),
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

    # 4. Extract all 22 tables (12 dw + fact_forecast + dim_waterfall_bridge + 4 What-If params + 3 Phase 8 helper dims + _Measures)
    all_tables: dict[str, str] = {}
    all_tables.update(split_tables_from_tmdl(TMDL_SRC_DIR / "01_load_star_schema_tables.tmdl"))
    all_tables.update(split_tables_from_tmdl(TMDL_SRC_DIR / "04_phase6_executive_dashboard_extras.tmdl"))
    all_tables.update(split_tables_from_tmdl(TMDL_SRC_DIR / "06_phase8_forecast_and_scenarios.tmdl"))
    all_tables.update(split_tables_from_tmdl(TMDL_SRC_DIR / "03_finsight_dax_measures.tmdl"))

    # Merge Phase 6 + Phase 7 + Phase 8 ref table _Measures measures right before column Placeholder in _Measures.tmdl
    extra_p6 = extract_ref_measures_block(TMDL_SRC_DIR / "04_phase6_executive_dashboard_extras.tmdl", "_Measures")
    extra_p7 = extract_ref_measures_block(TMDL_SRC_DIR / "05_phase7_financial_commercial_measures.tmdl", "_Measures")
    extra_p8 = extract_ref_measures_block(TMDL_SRC_DIR / "06_phase8_forecast_and_scenarios.tmdl", "_Measures")
    meas_tmdl = all_tables["_Measures"]
    anchor = "\tcolumn Placeholder"
    assert anchor in meas_tmdl, "Expected column Placeholder in _Measures"
    all_tables["_Measures"] = meas_tmdl.replace(anchor, extra_p6 + "\n" + extra_p7 + "\n" + extra_p8 + "\n" + anchor)

    for tname, tcontent in all_tables.items():
        (sm_tables / f"{tname}.tmdl").write_text(tcontent, encoding="utf-8", newline="\n")

    # 5. relationships.tmdl (16 core Star Schema links + 5 fact_forecast links = 21 active single-direction links)
    rels_core = extract_relationships_tmdl(TMDL_SRC_DIR / "02_star_schema_relationships.tmdl")
    rels_p8 = extract_relationships_tmdl(TMDL_SRC_DIR / "06_phase8_forecast_and_scenarios.tmdl")
    (sm_def / "relationships.tmdl").write_text(rels_core.strip() + "\n\n" + rels_p8.strip() + "\n", encoding="utf-8", newline="\n")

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
    shutil.copy2(BG_SVG_FCST, rpt_reg_res / "finsight_forecasting_bg.svg")
    shutil.copy2(BG_SVG_SCEN, rpt_reg_res / "finsight_scenarios_bg.svg")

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
                        {"name": "finsight_forecasting_bg.svg", "path": "finsight_forecasting_bg.svg", "type": "Image"},
                        {"name": "finsight_scenarios_bg.svg", "path": "finsight_scenarios_bg.svg", "type": "Image"},
                    ],
                },
            ],
        },
    )

    # 11. Pages: Executive Overview (1), Financial Performance (2), Customer & Product (3),
    #            Financial Forecasting (4), Strategic Scenarios (5), QA Reconciliation (6)
    p1_id = "executive_overview_01"
    p2_id = "financial_performance_02"
    p3_id = "customer_product_03"
    p4_id = "financial_forecasting_04"
    p5_id = "strategic_scenarios_05"
    p6_id = "qa_reconciliation_06"
    write_json(
        rpt_pages / "pages.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.0.0/schema.json",
            "pageOrder": [p1_id, p2_id, p3_id, p4_id, p5_id, p6_id],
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

    # Page 4: Financial Forecasting (Alternative 4A)
    write_json(rpt_pages / p4_id / "page.json", make_page_with_bg(p4_id, "Financial Forecasting", "finsight_forecasting_bg.svg"))
    fcst_visuals = build_financial_forecasting_visuals()
    for vis in fcst_visuals:
        write_json(rpt_pages / p4_id / "visuals" / vis["name"] / "visual.json", vis)

    # Page 5: Strategic Scenarios (Alternative 5A)
    write_json(rpt_pages / p5_id / "page.json", make_page_with_bg(p5_id, "Strategic Scenarios", "finsight_scenarios_bg.svg"))
    scen_visuals = build_strategic_scenarios_visuals()
    for vis in scen_visuals:
        write_json(rpt_pages / p5_id / "visuals" / vis["name"] / "visual.json", vis)

    # Page 6: QA Reconciliation
    write_json(
        rpt_pages / p6_id / "page.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.0.0/schema.json",
            "name": p6_id,
            "displayName": "QA Reconciliation",
            "displayOption": "FitToPage",
            "height": 720,
            "width": 1280,
        },
    )
    qa_visuals = build_qa_reconciliation_visuals()
    for vis in qa_visuals:
        write_json(rpt_pages / p6_id / "visuals" / vis["name"] / "visual.json", vis)

    # Also update unified FinSight_ALL_IN_ONE.tmdl to include Phase 6 + Phase 7 + Phase 8!
    t1 = (TMDL_SRC_DIR / "01_load_star_schema_tables.tmdl").read_text(encoding="utf-8").splitlines()[1:]
    t2 = (TMDL_SRC_DIR / "02_star_schema_relationships.tmdl").read_text(encoding="utf-8").splitlines()[1:]
    t3 = (TMDL_SRC_DIR / "03_finsight_dax_measures.tmdl").read_text(encoding="utf-8").splitlines()[1:]
    t4 = (TMDL_SRC_DIR / "04_phase6_executive_dashboard_extras.tmdl").read_text(encoding="utf-8").splitlines()[1:]
    t5 = (TMDL_SRC_DIR / "05_phase7_financial_commercial_measures.tmdl").read_text(encoding="utf-8").splitlines()[1:]
    t6 = (TMDL_SRC_DIR / "06_phase8_forecast_and_scenarios.tmdl").read_text(encoding="utf-8").splitlines()[1:]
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
        + "\n\n"
        + "\n".join(t6).strip("\n")
        + "\n"
    )
    (TMDL_SRC_DIR / "FinSight_ALL_IN_ONE.tmdl").write_text(combined, encoding="utf-8", newline="\n")

    return {
        "pbip_file": str(pbip_path.relative_to(ROOT_DIR)),
        "tables": list(all_tables.keys()),
        "table_count": len(all_tables),
        "base_theme_copied": (rpt_shr_res / "CY24SU10.json").exists(),
        "pages": ["Executive Overview", "Financial Performance", "Customer & Product", "Financial Forecasting", "Strategic Scenarios", "QA Reconciliation"],
        "executive_overview_visuals": len(exec_visuals),
        "financial_performance_visuals": len(fin_visuals),
        "customer_product_visuals": len(comm_visuals),
        "financial_forecasting_visuals": len(fcst_visuals),
        "strategic_scenarios_visuals": len(scen_visuals),
        "qa_reconciliation_visuals": len(qa_visuals),
    }


if __name__ == "__main__":
    info = build_pbip()
    print(json.dumps(info, indent=2))
