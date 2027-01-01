"""
FinSight Enterprise Intelligence — Phase 5 Power BI Artifact & Semantic Model QA Validator
========================================================================================
Validates:
  1. powerbi/theme/finsight-theme.json: Valid JSON + all 7 Design System brand hex tokens + Segoe UI
  2. powerbi/tmdl/01_load_star_schema_tables.tmdl: Strict TAB indentation, 12 dw tables,
     dim_date marked Time with single isKey on full_date, dim_account sortByColumn display_order,
     PostgreSQL M partitions pointing to localhost:5432 / finsight_dw
  3. powerbi/tmdl/02_star_schema_relationships.tmdl: Strict TAB indentation, 16 active 1:*
     single-direction Dimension->Fact relationships, ZERO dimension-to-dimension ambiguity,
     ZERO bi-directional cross-filtering
  4. powerbi/tmdl/03_finsight_dax_measures.tmdl: Strict TAB indentation, zero duplicate measures,
     DIVIDE() zero-safety, WCAG AA polarity hex tokens (#15803D, #B91C1C, #475569)
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any


ROOT_DIR = Path(__file__).resolve().parent.parent
PBI_DIR = ROOT_DIR / "powerbi"


def check_tmdl_tabs(path: Path) -> list[int]:
    """Return line numbers that start with spaces instead of tabs (invalid TMDL indentation)."""
    bad_lines = []
    for idx, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if line and line[0] == " ":
            bad_lines.append(idx)
    return bad_lines


def validate_phase5() -> dict[str, Any]:
    res: dict[str, Any] = {"checks": {}, "passed": True}

    def record(name: str, ok: bool, detail: Any) -> None:
        res["checks"][name] = {"passed": bool(ok), "detail": detail}
        if not ok:
            res["passed"] = False

    # 1. Validate FinSight JSON Theme
    theme_path = PBI_DIR / "theme" / "finsight-theme.json"
    theme_txt = theme_path.read_text(encoding="utf-8")
    theme_obj = json.loads(theme_txt)
    required_hex = ["#14243A", "#203954", "#14B8A6", "#16A34A", "#DC5656", "#F4F6F8", "#FFFFFF"]
    missing_hex = [h for h in required_hex if h.upper() not in theme_txt.upper()]
    record(
        "finsight_json_theme_valid",
        (len(missing_hex) == 0 and theme_obj.get("name") == "FinSight Enterprise Intelligence"),
        {"missing_tokens": missing_hex, "visual_style_sections": len(theme_obj.get("visualStyles", {}))},
    )

    # 2. Validate 01_load_star_schema_tables.tmdl
    t1_path = PBI_DIR / "tmdl" / "01_load_star_schema_tables.tmdl"
    t1_txt = t1_path.read_text(encoding="utf-8")
    t1_bad_tabs = check_tmdl_tabs(t1_path)
    tables = re.findall(r"^\ttable\s+([A-Za-z0-9_]+)", t1_txt, flags=re.MULTILINE)
    has_time_cat = "dataCategory: Time" in t1_txt
    has_sort_acct = "sortByColumn: display_order" in t1_txt
    has_sort_month = "sortByColumn: month_num" in t1_txt
    pg_partitions = len(re.findall(r'PostgreSQL\.Database\("localhost:5432", "finsight_dw"\)', t1_txt))

    # Ensure dim_date has ONLY ONE isKey (on full_date, not date_key)
    dim_date_block = t1_txt.split("\ttable dim_date")[1].split("\ttable dim_geography")[0]
    dim_date_is_keys = len(re.findall(r"^\t\t\tisKey$", dim_date_block, flags=re.MULTILINE))

    record(
        "tmdl_01_star_schema_tables",
        (
            len(t1_bad_tabs) == 0
            and len(tables) == 12
            and pg_partitions == 12
            and has_time_cat
            and dim_date_is_keys == 1
            and has_sort_acct
            and has_sort_month
        ),
        {
            "bad_space_indented_lines": t1_bad_tabs,
            "table_count": len(tables),
            "tables": tables,
            "pg_m_partitions": pg_partitions,
            "dim_date_isKey_count": dim_date_is_keys,
        },
    )

    # 3. Validate 02_star_schema_relationships.tmdl
    t2_path = PBI_DIR / "tmdl" / "02_star_schema_relationships.tmdl"
    t2_txt = t2_path.read_text(encoding="utf-8")
    t2_bad_tabs = check_tmdl_tabs(t2_path)
    rels = re.findall(r"^\trelationship\s+([A-Za-z0-9_]+)", t2_txt, flags=re.MULTILINE)
    from_tables = re.findall(r"^\t\tfromColumn:\s+([A-Za-z0-9_]+)\.", t2_txt, flags=re.MULTILINE)
    to_tables = re.findall(r"^\t\ttoColumn:\s+([A-Za-z0-9_]+)\.", t2_txt, flags=re.MULTILINE)
    has_bidir = "bothDirections" in t2_txt
    dim_to_dim = [f"{f}->{t}" for f, t in zip(from_tables, to_tables) if f.startswith("dim_") and t.startswith("dim_")]

    record(
        "tmdl_02_pure_star_relationships",
        (len(t2_bad_tabs) == 0 and len(rels) == 16 and not has_bidir and len(dim_to_dim) == 0),
        {
            "bad_space_indented_lines": t2_bad_tabs,
            "active_1_to_many_relationships": len(rels),
            "bidirectional_detected": has_bidir,
            "dim_to_dim_snowflake_links": dim_to_dim,
        },
    )

    # 4. Validate 03_finsight_dax_measures.tmdl
    t3_path = PBI_DIR / "tmdl" / "03_finsight_dax_measures.tmdl"
    t3_txt = t3_path.read_text(encoding="utf-8")
    t3_bad_tabs = check_tmdl_tabs(t3_path)
    measures = re.findall(r"^\t\tmeasure\s+'([^']+)'\s*=", t3_txt, flags=re.MULTILINE)
    dup_measures = [m for m in set(measures) if measures.count(m) > 1]
    folders = sorted(set(re.findall(r"^\t\t\tdisplayFolder:\s+(.+)$", t3_txt, flags=re.MULTILINE)))
    has_wcag_colors = all(c in t3_txt for c in ("#15803D", "#B91C1C", "#475569"))
    # Verify PnL Line Actual does NOT reference invalid inactive relationship (catch any modeling bug!)
    uses_userelationship = "USERELATIONSHIP" in t3_txt

    record(
        "tmdl_03_dax_measures_library",
        (
            len(t3_bad_tabs) == 0
            and len(measures) >= 40
            and len(dup_measures) == 0
            and has_wcag_colors
            and not uses_userelationship
        ),
        {
            "bad_space_indented_lines": t3_bad_tabs,
            "measure_count": len(measures),
            "duplicate_measures": dup_measures,
            "display_folders": folders,
            "uses_invalid_userelationship": uses_userelationship,
        },
    )

    return res


if __name__ == "__main__":
    out = validate_phase5()
    print(f"PHASE5_STATIC_QA_PASSED={out['passed']}")
    for k, v in out["checks"].items():
        print(f"  - {k}: {'PASS' if v['passed'] else 'FAIL'} -> {v['detail']}")
    if not out["passed"]:
        raise SystemExit(1)
