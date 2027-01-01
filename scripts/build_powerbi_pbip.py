"""
FinSight Enterprise Intelligence — Native Power BI Project (.pbip) Builder
==========================================================================
Generates a 100% Microsoft-schema-compliant Power BI Desktop Project (.pbip)
combining:
  - TMDL Semantic Model (12 PostgreSQL dw tables + _Measures with 59 DAX measures
    + 16 pure 1:* single-direction Star Schema relationships)
  - PBIR Report (v2.0.0) pre-wired with FinSight custom JSON theme
    (powerbi/theme/finsight-theme.json) and an initial 16:9 QA Reconciliation canvas

All lineageTags and GUIDs are deterministically derived (uuid5) for clean Git diffs.
"""

from __future__ import annotations

import json
import re
import shutil
import uuid
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent.parent
PBI_DIR = ROOT_DIR / "powerbi"
TMDL_SRC_DIR = PBI_DIR / "tmdl"
THEME_SRC = PBI_DIR / "theme" / "finsight-theme.json"

PROJECT_NAME = "FinSight_Enterprise_Intelligence"
NAMESPACE = uuid.UUID("7f3b9a10-4c6e-4d21-9b5a-112233445566")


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
        m = re.match(r"^\ttable\s+([A-Za-z0-9_]+)\s*$", line)
        if m:
            if cur_name is not None:
                tables[cur_name] = cur_lines
            cur_name = m.group(1)
            cur_lines = [line]
        elif cur_name is not None:
            # Skip top-level divider comments outside table if any
            if line.startswith("\t// ---"):
                continue
            cur_lines.append(line)

    if cur_name is not None:
        tables[cur_name] = cur_lines

    result: dict[str, str] = {}
    for tname, tlines in tables.items():
        body = dedent_one_tab("\n".join(tlines))
        # Inject deterministic lineageTag right under `table <name>`
        body_lines = body.splitlines()
        injected = [body_lines[0], f"\tlineageTag: {det_uuid(f'table:{tname}')}"] + body_lines[1:]
        result[tname] = "\n".join(injected) + "\n"
    return result


def extract_relationships_tmdl(script_path: Path) -> str:
    txt = script_path.read_text(encoding="utf-8")
    out = []
    started = False
    for line in txt.splitlines():
        if line.startswith("\trelationship "):
            started = True
        if started:
            if line.startswith("\t//"):
                continue
            out.append(line[1:] if line.startswith("\t") else line)
    return "\n".join(out).strip() + "\n"


def write_json(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as fh:
        json.dump(obj, fh, indent=2)
        fh.write("\n")


def build_pbip() -> dict:
    sm_dir = PBI_DIR / f"{PROJECT_NAME}.SemanticModel"
    sm_def = sm_dir / "definition"
    sm_tables = sm_def / "tables"

    rpt_dir = PBI_DIR / f"{PROJECT_NAME}.Report"
    rpt_def = rpt_dir / "definition"
    rpt_pages = rpt_def / "pages"
    rpt_res = rpt_dir / "StaticResources" / "RegisteredResources"

    # Clean previous generated folders cleanly before rebuilding
    for d in (sm_dir, rpt_dir):
        if d.exists():
            shutil.rmtree(d)

    sm_tables.mkdir(parents=True, exist_ok=True)
    rpt_pages.mkdir(parents=True, exist_ok=True)
    rpt_res.mkdir(parents=True, exist_ok=True)

    # 1. Root .pbip shortcut file
    pbip_path = PBI_DIR / f"{PROJECT_NAME}.pbip"
    write_json(
        pbip_path,
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/pbip/v1.0.0/schema.json",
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

    # 4. Extract all 13 tables (12 PostgreSQL dw tables + _Measures)
    all_tables: dict[str, str] = {}
    all_tables.update(split_tables_from_tmdl(TMDL_SRC_DIR / "01_load_star_schema_tables.tmdl"))
    all_tables.update(split_tables_from_tmdl(TMDL_SRC_DIR / "03_finsight_dax_measures.tmdl"))

    for tname, tcontent in all_tables.items():
        (sm_tables / f"{tname}.tmdl").write_text(tcontent, encoding="utf-8", newline="\n")

    # 5. relationships.tmdl
    rels_content = extract_relationships_tmdl(TMDL_SRC_DIR / "02_star_schema_relationships.tmdl")
    (sm_def / "relationships.tmdl").write_text(rels_content, encoding="utf-8", newline="\n")

    # 6. model.tmdl (explicit ref table order matching all 13 tables)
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

    # 8. Copy FinSight custom theme into StaticResources/RegisteredResources
    theme_dest = rpt_res / "finsight-theme.json"
    shutil.copy2(THEME_SRC, theme_dest)

    # 9. PBIR definition/version.json
    write_json(
        rpt_def / "version.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/versionMetadata/1.0.0/schema.json",
            "version": "2.0.0",
        },
    )

    # 10. PBIR definition/report.json wired to CY24SU10 baseTheme + FinSight customTheme
    write_json(
        rpt_def / "report.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/report/3.0.0/schema.json",
            "themeCollection": {
                "baseTheme": {
                    "name": "CY24SU10",
                    "reportVersionAtImport": {
                        "visual": "2.1.0",
                        "report": "3.0.0",
                        "page": "2.0.0",
                    },
                    "type": "SharedResources",
                },
                "customTheme": {
                    "name": "finsight-theme.json",
                    "reportVersionAtImport": {
                        "visual": "2.1.0",
                        "report": "3.0.0",
                        "page": "2.0.0",
                    },
                    "type": "RegisteredResources",
                },
            },
            "resourcePackages": [
                {
                    "name": "SharedResources",
                    "type": "SharedResources",
                    "items": [
                        {
                            "name": "CY24SU10",
                            "path": "BaseThemes/CY24SU10.json",
                            "type": "BaseTheme",
                        }
                    ],
                },
                {
                    "name": "RegisteredResources",
                    "type": "RegisteredResources",
                    "items": [
                        {
                            "name": "finsight-theme.json",
                            "path": "finsight-theme.json",
                            "type": "CustomTheme",
                        }
                    ],
                },
            ],
        },
    )

    # 11. PBIR pages.json + initial 16:9 QA Reconciliation page
    page_id = "qa_reconciliation_01"
    write_json(
        rpt_pages / "pages.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.0.0/schema.json",
            "pageOrder": [page_id],
            "activePageName": page_id,
        },
    )
    write_json(
        rpt_pages / page_id / "page.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.0.0/schema.json",
            "name": page_id,
            "displayName": "QA Reconciliation",
            "displayOption": "FitToPage",
            "height": 720,
            "width": 1280,
        },
    )

    return {
        "pbip_file": str(pbip_path.relative_to(ROOT_DIR)),
        "tables_written": list(all_tables.keys()),
        "table_count": len(all_tables),
        "theme_registered": "finsight-theme.json",
        "initial_page": "QA Reconciliation (1280x720)",
    }


if __name__ == "__main__":
    info = build_pbip()
    print(json.dumps(info, indent=2))
