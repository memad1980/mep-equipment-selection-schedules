"""PI-VAV schedule fill — highlighted columns C–J only."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
VAV_TABLE = ROOT / "07_AI_System" / "vav_size_table.json"


def load_vav_table(path: Path | None = None) -> dict[str, Any]:
    with (path or VAV_TABLE).open(encoding="utf-8") as f:
        return json.load(f)


def size_by_unit_no(table: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {row["unit_no"]: row for row in table["sizes"]}


def pick_vav_size_for_flow(flow_ls: float, table: dict[str, Any]) -> dict[str, Any]:
    for row in table["sizes"]:
        if flow_ls <= row["flow_max_ls"]:
            return row
    return table["sizes"][-1]


def schedule_fields_from_size(row: dict[str, Any]) -> dict[str, Any]:
    return {
        "FLOW RATE (L/S) - MAX": row["flow_max_ls"],
        "FLOW RATE (L/S) - MIN": row["flow_min_ls"],
        "INLET DIA. (MM)": row["inlet_dia_mm"],
        "PRESSURE DROP (Pa)": row["pressure_drop_pa"],
        "MAX DBA": row["max_dba"],
        "V": row["voltage"],
        "PH": row["phase"],
        "HZ": row["hz"],
    }


def count_sizes_from_spaces(spaces: list[dict[str, Any]], table: dict[str, Any]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for sp in spaces:
        flow = float(sp.get("airflow_ls") or sp.get("vav_flow_ls") or 0)
        if flow <= 0:
            continue
        if sp.get("vav_unit_no"):
            unit_no = sp["vav_unit_no"]
        else:
            unit_no = pick_vav_size_for_flow(flow, table)["unit_no"]
        counts[unit_no] = counts.get(unit_no, 0) + 1
    return counts


def fill_vav_schedule(
    equipment_input: dict[str, Any],
    table: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """
    Fill highlighted schedule cells only (cols C–J).
    Option 1: M-UNIT NO. is the master key — export vav_schedule_rows from Revit audit.
    UNIT NO. and QTY. come from Revit and are never overwritten on apply.
    """
    table = table or load_vav_table()
    by_unit = size_by_unit_no(table)
    schedule_name = table["schedule_name"]
    param_map = table.get("revit_parameter_map") or {}
    apply_mode = table.get("source_of_truth", "M-UNIT NO.")
    results: list[dict[str, Any]] = []

    exported_rows = equipment_input.get("vav_schedule_rows") or []
    deprecated = table.get("deprecated_unit_nos") or {}
    if exported_rows:
        for row in exported_rows:
            unit_no = row["unit_no"]
            if unit_no in deprecated:
                unit_no = deprecated[unit_no]
            size = by_unit.get(unit_no)
            if not size:
                results.append({
                    "unit_no": unit_no,
                    "status": "error",
                    "message": f"No catalogue row for M-UNIT NO. {unit_no} — add to vav_size_table.json",
                })
                continue
            results.append({
                "schedule": schedule_name,
                "unit_no": unit_no,
                "qty": row.get("qty"),
                "apply_by": apply_mode,
                "apply_target": table.get("apply_target", "type"),
                "family_type": size.get("family_type"),
                "match_parameter": "M-UNIT NO.",
                "match_parameter_id": param_map.get("M-UNIT NO."),
                "write_fields": schedule_fields_from_size(size),
                "catalogue": size.get("catalogue_match"),
                "do_not_write": table["columns_do_not_write"],
            })
        return results

    counts = count_sizes_from_spaces(equipment_input.get("spaces") or [], table)
    for unit_no, qty in sorted(counts.items()):
        size = by_unit[unit_no]
        results.append({
            "schedule": schedule_name,
            "unit_no": unit_no,
            "qty": qty,
            "apply_by": apply_mode,
            "match_parameter": "M-UNIT NO.",
            "match_parameter_id": param_map.get("M-UNIT NO."),
            "write_fields": schedule_fields_from_size(size),
            "catalogue": size.get("catalogue_match"),
            "do_not_write": table["columns_do_not_write"],
        })
    return results
