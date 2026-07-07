"""Build vav_schedule_rows from a Revit MCP / pyRevit audit export (Option 1: M-UNIT NO. master)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_AUDIT = ROOT / "07_AI_System" / "vav_revit_audit.json"
DEFAULT_INPUT = ROOT / "07_AI_System" / "equipment_input.json"


def load_json(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def save_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def rows_from_audit(audit: dict[str, Any]) -> list[dict[str, Any]]:
    rows = audit.get("vav_schedule_rows") or []
    return [{"unit_no": r["unit_no"], "qty": r.get("qty")} for r in rows if r.get("unit_no")]


def merge_into_equipment_input(
    equipment_input: dict[str, Any],
    audit: dict[str, Any],
) -> dict[str, Any]:
    out = dict(equipment_input)
    out["vav_schedule_rows"] = rows_from_audit(audit)
    out["vav_source_of_truth"] = audit.get("source_of_truth", "M-UNIT NO.")
    if audit.get("flags"):
        out["vav_flags"] = audit["flags"]
    return out


def main() -> None:
    audit_path = DEFAULT_AUDIT
    input_path = DEFAULT_INPUT
    audit = load_json(audit_path)
    equipment_input = load_json(input_path) if input_path.is_file() else {"project": audit.get("project")}
    merged = merge_into_equipment_input(equipment_input, audit)
    save_json(input_path, merged)
    print(f"Updated: {input_path}")
    print(f"  vav_schedule_rows: {len(merged['vav_schedule_rows'])}")
    for row in merged["vav_schedule_rows"]:
        print(f"    {row['unit_no']}  qty={row.get('qty')}")


if __name__ == "__main__":
    main()
