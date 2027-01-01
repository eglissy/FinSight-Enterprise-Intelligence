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
BG_SVG_SRC = PBI_DIR / "assets" / "finsight_exec_boardroom_bg.svg"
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
) -> dict[str, Any]:
    vis: dict[str, Any] = {
        "visualType": visual_type,
        "query": {"queryState": query_state},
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


def build_executive_overview_visuals() -> list[dict[str, Any]]:
    visuals: list[dict[str, Any]] = []

    # 1. Dynamic Subtitle Card (no border/bg, generous height so zero scrollbar)
    visuals.append(
        make_visual(
            "v01_subtitle",
            "card",
            204, 34, 515, 32, 1000,
            {"Values": {"projections": [meas_proj("Dynamic Exec Subtitle")]}},
            objects={
                "labels": [{"properties": {"fontSize": {"expr": {"Literal": {"Value": "8.5D"}}}, "color": {"solid": {"color": {"expr": {"Literal": {"Value": "'#64748B'"}}}}}}}],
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

    for d in (sm_dir, rpt_dir):
        if d.exists():
            shutil.rmtree(d)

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

    # Merge Phase 6 ref table _Measures measures right before column Placeholder in _Measures.tmdl
    extra_measures = extract_ref_measures_block(TMDL_SRC_DIR / "04_phase6_executive_dashboard_extras.tmdl", "_Measures")
    meas_tmdl = all_tables["_Measures"]
    anchor = "\tcolumn Placeholder"
    assert anchor in meas_tmdl, "Expected column Placeholder in _Measures"
    all_tables["_Measures"] = meas_tmdl.replace(anchor, extra_measures + "\n" + anchor)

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
    shutil.copy2(BG_SVG_SRC, rpt_reg_res / "finsight_exec_boardroom_bg.svg")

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
                    ],
                },
            ],
        },
    )

    # 11. Pages: Executive Overview (Active Page 1) + QA Reconciliation (Page 2)
    p1_id = "executive_overview_01"
    p2_id = "qa_reconciliation_02"
    write_json(
        rpt_pages / "pages.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.0.0/schema.json",
            "pageOrder": [p1_id, p2_id],
            "activePageName": p1_id,
        },
    )

    # Page 1: Executive Overview (Alternative A) with SVG Canvas Background
    write_json(
        rpt_pages / p1_id / "page.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.0.0/schema.json",
            "name": p1_id,
            "displayName": "Executive Overview",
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
                                    "name": {"expr": {"Literal": {"Value": "'finsight_exec_boardroom_bg.svg'"}}},
                                    "url": {
                                        "expr": {
                                            "ResourcePackageItem": {
                                                "PackageName": "RegisteredResources",
                                                "PackageType": 1,
                                                "ItemName": "finsight_exec_boardroom_bg.svg",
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
        },
    )
    exec_visuals = build_executive_overview_visuals()
    for vis in exec_visuals:
        write_json(rpt_pages / p1_id / "visuals" / vis["name"] / "visual.json", vis)

    # Page 2: QA Reconciliation
    write_json(
        rpt_pages / p2_id / "page.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.0.0/schema.json",
            "name": p2_id,
            "displayName": "QA Reconciliation",
            "displayOption": "FitToPage",
            "height": 720,
            "width": 1280,
        },
    )
    qa_visuals = build_qa_reconciliation_visuals()
    for vis in qa_visuals:
        write_json(rpt_pages / p2_id / "visuals" / vis["name"] / "visual.json", vis)

    # Also update unified FinSight_ALL_IN_ONE.tmdl to include Phase 6 Waterfall + UX measures!
    t1 = (TMDL_SRC_DIR / "01_load_star_schema_tables.tmdl").read_text(encoding="utf-8").splitlines()[1:]
    t2 = (TMDL_SRC_DIR / "02_star_schema_relationships.tmdl").read_text(encoding="utf-8").splitlines()[1:]
    t3 = (TMDL_SRC_DIR / "03_finsight_dax_measures.tmdl").read_text(encoding="utf-8").splitlines()[1:]
    t4 = (TMDL_SRC_DIR / "04_phase6_executive_dashboard_extras.tmdl").read_text(encoding="utf-8").splitlines()[1:]
    # Strip ref table _Measures line from t4? No — keep separate or include table + ref table cleanly after t3!
    combined = (
        "createOrReplace\n\n"
        + "\n".join(t1).strip("\n")
        + "\n\n"
        + "\n".join(t2).strip("\n")
        + "\n\n"
        + "\n".join(t3).strip("\n")
        + "\n\n"
        + "\n".join(t4).strip("\n")
        + "\n"
    )
    (TMDL_SRC_DIR / "FinSight_ALL_IN_ONE.tmdl").write_text(combined, encoding="utf-8", newline="\n")

    return {
        "pbip_file": str(pbip_path.relative_to(ROOT_DIR)),
        "tables": list(all_tables.keys()),
        "table_count": len(all_tables),
        "base_theme_copied": (rpt_shr_res / "CY24SU10.json").exists(),
        "executive_overview_visuals": len(exec_visuals),
        "qa_reconciliation_visuals": len(qa_visuals),
    }


if __name__ == "__main__":
    info = build_pbip()
    print(json.dumps(info, indent=2))
