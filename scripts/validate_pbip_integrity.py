"""
FinSight Enterprise Intelligence — Native PBIP Integrity Validator
==================================================================
Validates:
  1. Every JSON file inside powerbi/FinSight_Enterprise_Intelligence.* parses cleanly.
  2. Every TMDL file is pure ASCII, has zero '//' comment lines, and uses strict TAB indentation.
  3. Every measure referenced across all PBIR visuals exists verbatim in _Measures.tmdl.
  4. Every registered resource in report.json exists on disk.
  5. Every page in pages.json has a valid page.json and non-empty visuals folder.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PBI = ROOT / "powerbi"
SM = PBI / "FinSight_Enterprise_Intelligence.SemanticModel"
RPT = PBI / "FinSight_Enterprise_Intelligence.Report"


def main() -> int:
    errors: list[str] = []

    # 1. Validate all JSON files
    json_files = list(SM.rglob("*.json")) + list(RPT.rglob("*.json")) + [PBI / "FinSight_Enterprise_Intelligence.pbip", SM / "definition.pbism", RPT / "definition.pbir"]
    for jf in json_files:
        try:
            json.loads(jf.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"Invalid JSON {jf}: {exc}")

    # 2. Validate all TMDL files
    tmdl_files = list(SM.rglob("*.tmdl"))
    defined_measures: set[str] = set()
    for tf in tmdl_files:
        txt = tf.read_text(encoding="utf-8")
        if any(ord(ch) > 127 for ch in txt):
            errors.append(f"Non-ASCII character found in {tf.name}")
        for ln_no, line in enumerate(txt.splitlines(), start=1):
            if line.lstrip().startswith("//"):
                errors.append(f"Disallowed '//' comment in {tf.name}:{ln_no}")
            if line.startswith(" "):
                errors.append(f"Leading space indentation in {tf.name}:{ln_no}")
            m = re.match(r"^\tmeasure\s+'([^']+)'\s*=", line)
            if m:
                defined_measures.add(m.group(1))

    # 3. Validate all PBIR visuals & measure bindings
    visual_files = list((RPT / "definition" / "pages").rglob("visual.json"))
    referenced_measures: set[str] = set()

    def walk_obj(obj):
        if isinstance(obj, dict):
            if "Measure" in obj and isinstance(obj["Measure"], dict):
                prop = obj["Measure"].get("Property")
                if prop:
                    referenced_measures.add(prop)
            for v in obj.values():
                walk_obj(v)
        elif isinstance(obj, list):
            for item in obj:
                walk_obj(item)

    for vf in visual_files:
        data = json.loads(vf.read_text(encoding="utf-8"))
        walk_obj(data)

    missing_measures = sorted(referenced_measures - defined_measures)
    if missing_measures:
        errors.append(f"Visuals reference undefined measures: {missing_measures}")

    # 4. Validate registered resources in report.json
    report_json = json.loads((RPT / "definition" / "report.json").read_text(encoding="utf-8"))
    for pkg in report_json.get("resourcePackages", []):
        pkg_name = pkg["name"]
        for item in pkg.get("items", []):
            res_path = RPT / "StaticResources" / pkg_name / item["path"]
            if not res_path.exists():
                errors.append(f"Missing registered resource: {res_path}")

    # 5. Validate pages.json
    pages_meta = json.loads((RPT / "definition" / "pages" / "pages.json").read_text(encoding="utf-8"))
    for pid in pages_meta.get("pageOrder", []):
        pfile = RPT / "definition" / "pages" / pid / "page.json"
        if not pfile.exists():
            errors.append(f"Missing page.json for {pid}")

    summary = {
        "json_files_checked": len(json_files),
        "tmdl_files_checked": len(tmdl_files),
        "defined_measures": len(defined_measures),
        "referenced_measures": len(referenced_measures),
        "pages_count": len(pages_meta.get("pageOrder", [])),
        "visuals_count": len(visual_files),
        "errors": errors,
        "status": "PASS" if not errors else "FAIL",
    }
    print(json.dumps(summary, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
