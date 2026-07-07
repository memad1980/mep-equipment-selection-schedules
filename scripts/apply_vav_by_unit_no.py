"""Apply VAV schedule cols C–J by M-UNIT NO. group (Option 1).

Reads equipment_selections.json and writes an apply manifest grouped by unit_no.
Use with pyRevit or Revit MCP: update every instance where M-UNIT NO. matches.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SELECTIONS = ROOT / "07_AI_System" / "equipment_selections.json"
DEFAULT_MANIFEST = ROOT / "07_AI_System" / "vav_apply_manifest.json"

# Revit shared parameters on IMP_HV_VAV_Terminals-Single_Duct (KCS model)
REVIT_PARAM_IDS = {
    "M-UNIT NO.": 1010633,
    "FLOW RATE (L/S) - MAX": 1068472,
    "FLOW RATE (L/S) - MIN": 1068473,
    "INLET DIA. (MM)": 1068523,
    "PRESSURE DROP (Pa)": 1068420,
    "MAX DBA": 1068467,
    "V": 1068429,
    "PH": 1068430,
    "HZ": 1068431,
}


def load_json(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def save_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def build_apply_manifest(selections: dict[str, Any]) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    for box in selections.get("vav_boxes") or []:
        if box.get("status") == "error":
            continue
        write_fields = box.get("write_fields") or {}
        param_updates = []
        for field, value in write_fields.items():
            pid = REVIT_PARAM_IDS.get(field)
            if pid is None:
                continue
            param_updates.append({"field": field, "idParameter": pid, "value": value})
        rows.append({
            "unit_no": box["unit_no"],
            "match_parameter": "M-UNIT NO.",
            "match_parameter_id": REVIT_PARAM_IDS["M-UNIT NO."],
            "schedule": box.get("schedule"),
            "qty_reference": box.get("qty"),
            "param_updates": param_updates,
            "do_not_write": box.get("do_not_write"),
        })
    return {
        "apply_mode": "by_M-UNIT_NO",
        "schedule_name": rows[0]["schedule"] if rows else "",
        "family_filter": "IMP_HV_VAV_Terminals-Single_Duct",
        "rows": rows,
        "instructions": (
            "For each row: find all Mechanical Equipment instances where "
            "M-UNIT NO. equals unit_no; set every param_updates value on each instance."
        ),
    }


def main() -> None:
    selections = load_json(DEFAULT_SELECTIONS)
    manifest = build_apply_manifest(selections)
    save_json(DEFAULT_MANIFEST, manifest)
    print(f"Written: {DEFAULT_MANIFEST}")
    print(f"  rows: {len(manifest['rows'])}")
    for row in manifest["rows"]:
        print(f"    {row['unit_no']}  -> {len(row['param_updates'])} parameters")


if __name__ == "__main__":
    main()
