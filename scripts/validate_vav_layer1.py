"""Layer 1 validation — VAV M-UNIT NO. vs family type map."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
TYPE_MAP = ROOT / "07_AI_System" / "vav_type_map.json"
SIZE_TABLE = ROOT / "07_AI_System" / "vav_size_table.json"
AUDIT = ROOT / "07_AI_System" / "vav_revit_audit.json"


def load_json(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def validate_audit(audit: dict[str, Any], type_map: dict[str, Any], size_table: dict[str, Any]) -> dict[str, Any]:
    known_units = {row["unit_no"] for row in size_table.get("sizes", [])}
    deprecated = type_map.get("deprecated_unit_nos") or size_table.get("deprecated_unit_nos") or {}
    errors: list[str] = []
    warnings: list[str] = []

    rows = audit.get("vav_schedule_rows") or []
    for row in rows:
        unit_no = row.get("unit_no")
        if not unit_no:
            errors.append("Schedule row missing unit_no")
            continue
        if unit_no in deprecated:
            errors.append(f"{unit_no} is deprecated — merge to {deprecated[unit_no]}")
        elif unit_no not in known_units:
            errors.append(f"{unit_no} not in vav_size_table.json")

    for flag in audit.get("flags") or []:
        if flag.get("status") == "pending_user_input":
            errors.append(flag.get("message", "pending_user_input"))

    for dep, target in deprecated.items():
        if any(r.get("unit_no") == dep for r in rows):
            errors.append(f"Audit still lists {dep} — should be merged into {target}")

    return {
        "ok": len(errors) == 0,
        "error_count": len(errors),
        "warning_count": len(warnings),
        "errors": errors,
        "warnings": warnings,
        "known_unit_nos": sorted(known_units),
    }


def main() -> None:
    type_map = load_json(TYPE_MAP)
    size_table = load_json(SIZE_TABLE)
    audit = load_json(AUDIT)
    result = validate_audit(audit, type_map, size_table)
    print(json.dumps(result, indent=2))
    if not result["ok"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
