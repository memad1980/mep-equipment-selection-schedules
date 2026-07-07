"""
HVAC equipment selection from IES / Revit schedule exports + vendor JSON catalogues.
Run after pyRevit exports equipment_input.json (post IES Load Import webhook chain).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from fahu_selection import select_fahu
from vav_selection import fill_vav_schedule

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG = ROOT / "07_AI_System" / "project_config.json"
DEFAULT_INPUT = ROOT / "07_AI_System" / "equipment_input.json"
DEFAULT_OUTPUT = ROOT / "07_AI_System" / "equipment_selections.json"


def load_json(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def save_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def catalogue_path(config: dict[str, Any], filename: str) -> Path:
    root = Path(config["catalogue_root"])
    if not root.is_absolute():
        root = ROOT / root
    overrides = config.get("catalogue_overrides") or {}
    subset = overrides.get(filename) or config.get("catalogue_set", "GENERIC")
    return root / subset / filename


def load_catalogue(config: dict[str, Any], filename: str) -> dict[str, Any]:
    path = catalogue_path(config, filename)
    if not path.is_file():
        path = Path(config["catalogue_root"]) / filename.replace("_vendor_catalogue", "").split("_")[0] / filename
    if not path.is_file():
        raise FileNotFoundError(f"Catalogue not found: {filename}")
    return load_json(path)


def pick_next_size_up(
    units: list[dict[str, Any]],
    value: float,
    key: str,
    *,
    safety: float = 1.0,
) -> dict[str, Any] | None:
    required = value * safety
    candidates = [u for u in units if (u.get(key) or 0) >= required]
    if not candidates:
        candidates = [u for u in units if _nested_ge(u, key, required)]
    if not candidates:
        return None
    candidates.sort(key=lambda u: _nested_get(u, key) or float("inf"))
    return candidates[0]


def _nested_get(unit: dict[str, Any], key: str) -> float | None:
    if key in unit and unit[key] is not None:
        return float(unit[key])
    perf = unit.get("performance_range") or {}
    mapping = {
        "cooling_capacity_kw": ["cooling_capacity_kw", "cooling_capacity_kW", "total_cooling_kw"],
        "supply_air_ls": ["supply_air_ls", "airflow_ls"],
        "flow_ls": ["flow_ls", "evap_fluid_flow_ls"],
        "head_m": ["head_m"],
    }
    for k in mapping.get(key, [key]):
        if k in unit and unit[k] is not None:
            return float(unit[k])
        if k in perf and perf[k] is not None:
            return float(perf[k])
    cap = unit.get("capacity_or_duty") or {}
    if key == "airflow_ls" and "max_airflow_m3_h" in perf:
        return float(perf["max_airflow_m3_h"]) / 3.6
    return None


def _nested_ge(unit: dict[str, Any], key: str, required: float) -> bool:
    v = _nested_get(unit, key)
    return v is not None and v >= required


def _positive_float(value: Any) -> float | None:
    if value in (None, ""):
        return None
    try:
        parsed = float(value)
    except (TypeError, ValueError):
        return None
    return parsed if parsed > 0 else None


def group_sum_spaces(spaces: list[dict[str, Any]], key: str, field: str) -> dict[str, dict[str, float]]:
    groups: dict[str, dict[str, float]] = {}
    for sp in spaces:
        tag = sp.get(key) or ""
        if not tag:
            continue
        g = groups.setdefault(tag, {"airflow_ls": 0.0, "cooling_kw": 0.0, "count": 0})
        g["airflow_ls"] += float(sp.get("airflow_ls") or 0)
        g["cooling_kw"] += float(sp.get("cooling_kw") or 0)
        g["count"] += 1
    return groups


def select_ahu_fcu(spaces: list[dict[str, Any]], config: dict[str, Any]) -> tuple[list[dict], list[dict], float]:
    ahu_groups = group_sum_spaces(spaces, "ahu", "ahu")
    fcu_groups = group_sum_spaces(spaces, "fcu", "fcu")
    ahu_results: list[dict] = []
    fcu_results: list[dict] = []
    total_cooling = 0.0

    try:
        ahu_cat = load_catalogue(config, "AHU_vendor_catalogue.json")
        for tag, totals in sorted(ahu_groups.items()):
            model = pick_next_size_up(ahu_cat.get("units", []), totals["cooling_kw"], "cooling_capacity_kw")
            if model:
                total_cooling += totals["cooling_kw"]
                ahu_results.append({
                    "schedule": "CHILLED WATER RECIRCULATING AIR HANDLING UNIT SCHEDULE",
                    "unit_no": tag,
                    "required": totals,
                    "selected": {"brand": model.get("brand"), "model": model.get("model")},
                })
    except FileNotFoundError:
        pass

    try:
        fcu_cat = load_catalogue(config, "FCU_vendor_catalogue.json")
        for tag, totals in sorted(fcu_groups.items()):
            model = pick_next_size_up(fcu_cat.get("units", []), totals["cooling_kw"], "cooling_capacity_kw")
            if model:
                total_cooling += totals["cooling_kw"]
                fcu_results.append({
                    "schedule": "SCHEDULE OF CHILLED WATER FAN COIL UNITS",
                    "unit_no": tag,
                    "required": totals,
                    "selected": {"brand": model.get("brand"), "model": model.get("model")},
                })
    except FileNotFoundError:
        pass

    return ahu_results, fcu_results, total_cooling


def select_chillers(total_cooling_kw: float, config: dict[str, Any]) -> dict[str, Any]:
    chiller_file = "CHILLER_vendor_catalogue.json"
    if config.get("chiller_type") == "air_cooled":
        chiller_file = "CHILLER_vendor_catalogue.json"
    cat = load_catalogue(config, chiller_file)
    units = cat.get("units", [])
    max_kw = max((_nested_get(u, "cooling_capacity_kw") or 0) for u in units)
    count = math.ceil(total_cooling_kw / max_kw) if max_kw else 0
    max_model = max(units, key=lambda u: _nested_get(u, "cooling_capacity_kw") or 0)
    return {
        "schedule": "SCHEDULE OF AIR COOLED WATER CHILLER",
        "total_cooling_kw": total_cooling_kw,
        "max_chiller_kw": max_kw,
        "chiller_count": count,
        "selected": {"brand": max_model.get("brand"), "model": max_model.get("model")},
        "flow_ls_per_unit": max_model.get("evap_fluid_flow_ls"),
        "rows": [f"CH-{i:02d}" for i in range(1, count + 1)],
    }


def pick_pump(units: list[dict[str, Any]], flow_ls: float, head_m: float) -> dict[str, Any] | None:
    candidates = [
        u for u in units
        if (_nested_get(u, "flow_ls") or 0) >= flow_ls
        and (_nested_get(u, "head_m") or 0) >= head_m
    ]
    if not candidates:
        return None
    candidates.sort(key=lambda u: (_nested_get(u, "flow_ls") or 1e9, _nested_get(u, "head_m") or 1e9))
    return candidates[0]


def select_chw_pumps(chiller: dict[str, Any], config: dict[str, Any]) -> list[dict]:
    chw = config.get("chw_system") or {}
    if not chw.get("type"):
        return [{"status": "pending_user_input", "questions": [
            "CHW system: primary_secondary or variable_primary?",
            "Suggested pump head(s) in metres?",
        ]}]

    count = chiller.get("chiller_count") or 0
    flow_per = float(chiller.get("flow_ls_per_unit") or 0)
    total_flow = count * flow_per
    pumps: list[dict] = []

    try:
        cat = load_catalogue(config, "PUMPS_vendor_catalogue.json")
        units = cat.get("units", [])
    except FileNotFoundError:
        return [{"status": "error", "message": "PUMPS_vendor_catalogue.json not found"}]

    if chw["type"] == "primary_secondary":
        for role, head_key in [("primary", "pump_head_primary_m"), ("secondary", "pump_head_secondary_m")]:
            head = _positive_float(chw.get(head_key))
            if head is None:
                pumps.append({
                    "role": role,
                    "status": "pending_user_input",
                    "questions": [f"Suggested {role} CHW pump head in metres?"],
                    "required_flow_ls": total_flow,
                })
                continue
            model = pick_pump(units, total_flow, head)
            status = "catalogue_undersized" if model is None else None
            pumps.append({
                "schedule": "SCHEDULE OF CHILLED WATER PUMPS",
                "role": role,
                "required_flow_ls": total_flow,
                "required_head_m": head,
                "selected": model and {"brand": model.get("brand"), "model": model.get("model")},
                **({"status": status, "message": "No JADC pump catalogue row meets required flow and head"} if status else {}),
            })
    else:
        head = _positive_float(chw.get("pump_head_m"))
        if head is None:
            return [{
                "role": "variable_primary",
                "status": "pending_user_input",
                "questions": ["Suggested variable-primary CHW pump head in metres?"],
                "required_flow_ls": total_flow,
            }]
        model = pick_pump(units, total_flow, head)
        status = "catalogue_undersized" if model is None else None
        pumps.append({
            "schedule": "SCHEDULE OF CHILLED WATER PUMPS",
            "role": "variable_primary",
            "required_flow_ls": total_flow,
            "required_head_m": head,
            "selected": model and {"brand": model.get("brand"), "model": model.get("model")},
            **({"status": status, "message": "No JADC pump catalogue row meets required flow and head"} if status else {}),
        })
    return pumps


def _fan_airflow_ls(unit: dict[str, Any]) -> float | None:
    perf = unit.get("performance_range") or {}
    if "max_airflow_m3_h" in perf:
        return float(perf["max_airflow_m3_h"]) / 3.6
    if "volume_max_m3_h" in perf:
        return float(perf["volume_max_m3_h"]) / 3.6
    if "airflow_ls" in unit:
        return float(unit["airflow_ls"])
    return None


def _fan_static_pa(unit: dict[str, Any]) -> float | None:
    perf = unit.get("performance_range") or {}
    for k in ("static_pressure_max_Pa", "esp_pa", "static_pa"):
        if k in perf:
            return float(perf[k])
        if k in unit:
            return float(unit[k])
    return None


def pick_fan(units: list[dict], flow_ls: float, static_pa: float) -> dict | None:
    ok = []
    for u in units:
        af = _fan_airflow_ls(u)
        sp = _fan_static_pa(u)
        if af is not None and sp is not None and af >= flow_ls and sp >= static_pa:
            ok.append(u)
    if not ok:
        return None
    ok.sort(key=lambda u: (_fan_airflow_ls(u) or 1e9, _fan_static_pa(u) or 1e9))
    return ok[0]


def select_smoke_fans(smoke_zones: list[dict], config: dict[str, Any]) -> list[dict]:
    cfg = config.get("smoke_fans") or {}
    results: list[dict] = []
    try:
        smef_cat = load_catalogue(config, "SMOKE_EXHAUST_FANS_vendor_catalogue.json")
        smaf_cat = load_catalogue(config, "SMOKE_MAKEUP_FANS_vendor_catalogue.json")
    except FileNotFoundError as e:
        return [{"status": "error", "message": str(e)}]

    for zone in smoke_zones:
        zid = zone["zone"]
        zcfg = cfg.get(zid)
        missing_questions: list[str] = []
        if not zcfg:
            missing_questions = [
                f"How many SMEF for {zid}?",
                f"SMEF static pressure (Pa) for {zid}?",
                f"How many SMAF for {zid}?",
                f"SMAF static pressure (Pa) for {zid}?",
            ]
        else:
            if _positive_float(zcfg.get("smef_count")) is None:
                missing_questions.append(f"How many SMEF for {zid}?")
            if _positive_float(zcfg.get("smef_static_pa")) is None:
                missing_questions.append(f"SMEF static pressure (Pa) for {zid}?")
            if _positive_float(zcfg.get("smaf_count")) is None:
                missing_questions.append(f"How many SMAF for {zid}?")
            if _positive_float(zcfg.get("smaf_static_pa")) is None:
                missing_questions.append(f"SMAF static pressure (Pa) for {zid}?")
        if missing_questions:
            results.append({
                "zone": zid,
                "status": "pending_user_input",
                "questions": missing_questions,
            })
            continue

        se_total = float(zone.get("smoke_extraction_ls") or 0)
        ma_total = float(zone.get("makeup_air_ls") or 0)
        smef_n = int(_positive_float(zcfg.get("smef_count")) or 1)
        smaf_n = int(_positive_float(zcfg.get("smaf_count")) or 1)
        smef_duty = se_total / smef_n
        smaf_duty = ma_total / smaf_n
        smef = pick_fan(smef_cat.get("units", []), smef_duty, _positive_float(zcfg.get("smef_static_pa")) or 0)
        smaf = pick_fan(smaf_cat.get("units", []), smaf_duty, _positive_float(zcfg.get("smaf_static_pa")) or 0)
        results.append({
            "zone": zid,
            "smef": {"duty_ls": smef_duty, "count": smef_n, "selected": smef and {"brand": smef.get("brand"), "model": smef.get("model")}},
            "smaf": {"duty_ls": smaf_duty, "count": smaf_n, "selected": smaf and {"brand": smaf.get("brand"), "model": smaf.get("model")}},
        })
    return results


def select_ventilation_fans(vent_fans: list[dict], config: dict[str, Any]) -> list[dict]:
    vcfg = config.get("ventilation_fans") or {}
    default_esp = float(vcfg.get("default_esp_pa") or 0)
    results: list[dict] = []

    try:
        cat = load_catalogue(config, "GENERAL_EXHAUST_FANS_vendor_catalogue.json")
        units = cat.get("units", [])
    except FileNotFoundError as e:
        return [{"status": "error", "message": str(e)}]

    for fan in vent_fans:
        fan_no = fan["fan_no"]
        required_ls = float(fan.get("extract_air_ls") or 0)
        esp = _positive_float((vcfg.get(fan_no) or {}).get("esp_pa")) or _positive_float(default_esp)
        if esp is None:
            results.append({
                "fan_no": fan_no,
                "status": "pending_user_input",
                "questions": [f"Suggested E.S.P (Pa) for {fan_no}?"],
                "required_flow_ls": required_ls,
            })
            continue
        model = pick_fan(units, required_ls, esp)
        results.append({
            "schedule": "SCHEDULE OF VENTILATION FANS",
            "fan_no": fan_no,
            "required_flow_ls": required_ls,
            "esp_pa": esp,
            "selected": model and {"brand": model.get("brand"), "model": model.get("model")},
        })
    return results


def select_fahu_from_input(
    equipment_input: dict[str, Any],
    config: dict[str, Any],
) -> tuple[list[dict[str, Any]], float]:
    groups = equipment_input.get("fahu_ventilation") or []
    if not groups:
        return [], 0.0
    try:
        cat = load_catalogue(config, "FAHU_vendor_catalogue.json")
    except FileNotFoundError:
        return [{"status": "error", "message": "FAHU_vendor_catalogue.json not found"}], 0.0
    return select_fahu(groups, cat.get("units", []))


def run_selection(
    equipment_input: dict[str, Any],
    config: dict[str, Any],
) -> dict[str, Any]:
    spaces = equipment_input.get("spaces") or []
    ahu, fcu, cooling_from_terminals = select_ahu_fcu(spaces, config)
    fahu, fahu_cooling = select_fahu_from_input(equipment_input, config)
    total_cooling = cooling_from_terminals + fahu_cooling

    chiller = select_chillers(total_cooling, config) if total_cooling > 0 else {}
    pumps = select_chw_pumps(chiller, config) if chiller else []
    smoke = select_smoke_fans(equipment_input.get("smoke_zones") or [], config)
    vent = select_ventilation_fans(equipment_input.get("ventilation_fans") or [], config)
    vav = fill_vav_schedule(equipment_input)

    pending = [
        x for x in [*smoke, *vent, *pumps, *vav, *fahu]
        if isinstance(x, dict) and x.get("status") in ("pending_user_input", "catalogue_undersized", "error")
    ]

    return {
        "project": equipment_input.get("project"),
        "summary": {
            "total_plant_cooling_kw": total_cooling,
            "cooling_from_ahu_fcu_kw": cooling_from_terminals,
            "cooling_from_fahu_kw": fahu_cooling,
            "chiller_count": chiller.get("chiller_count"),
            "vav_row_count": len(vav),
            "fahu_row_count": len(fahu),
            "pending_user_input_count": len(pending),
        },
        "ahu": ahu,
        "fcu": fcu,
        "fahu": fahu,
        "chiller": chiller,
        "chw_pumps": pumps,
        "smoke_fans": smoke,
        "ventilation_fans": vent,
        "vav_boxes": vav,
        "flags": pending,
    }


def main() -> None:
    config_path = DEFAULT_CONFIG
    input_path = DEFAULT_INPUT
    output_path = DEFAULT_OUTPUT

    config = load_json(config_path)
    if input_path.is_file():
        equipment_input = load_json(input_path)
    else:
        equipment_input = {"project": "sample", "spaces": [], "smoke_zones": [], "ventilation_fans": []}

    result = run_selection(equipment_input, config)
    save_json(output_path, result)
    print(f"Written: {output_path}")
    print(json.dumps(result["summary"], indent=2))


if __name__ == "__main__":
    main()
