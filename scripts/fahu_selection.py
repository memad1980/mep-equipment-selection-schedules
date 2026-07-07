"""FAHU selection from M-VENTILATION CALCULATIONS export (grouped by M-FAHU NO.)."""

from __future__ import annotations

from typing import Any


def fahu_cooling_kw(unit: dict[str, Any]) -> float | None:
    """CHW coil total capacity from JADC FAHU catalogue (HSHP section)."""
    hshp = unit.get("hshp") or {}
    if hshp.get("total_capacity_kW") is not None:
        return float(hshp["total_capacity_kW"])
    if unit.get("cooling_capacity_kw") is not None:
        return float(unit["cooling_capacity_kw"])
    return None


def pick_fahu_unit(
    units: list[dict[str, Any]],
    governing_supply_ls: float,
    exhaust_ls: float,
) -> dict[str, Any] | None:
    """Pick smallest catalogue unit meeting supply and exhaust airflow duties."""
    candidates: list[dict[str, Any]] = []
    for unit in units:
        supply = float(unit.get("supply_air_flow_ls") or 0)
        exhaust = float(unit.get("exhaust_air_flow_ls") or 0)
        if supply >= governing_supply_ls and exhaust >= exhaust_ls:
            candidates.append(unit)
    if not candidates:
        candidates = [
            u for u in units
            if float(u.get("supply_air_flow_ls") or 0) >= governing_supply_ls
        ]
    if not candidates:
        if not units:
            return None
        return max(
            units,
            key=lambda u: (
                float(u.get("supply_air_flow_ls") or 0),
                float(u.get("exhaust_air_flow_ls") or 0),
            ),
        )
    candidates.sort(
        key=lambda u: (
            float(u.get("supply_air_flow_ls") or 1e9),
            float(u.get("exhaust_air_flow_ls") or 1e9),
        )
    )
    return candidates[0]


def select_fahu(
    fahu_groups: list[dict[str, Any]],
    catalogue_units: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], float]:
    """
    Size each FAHU from ventilation schedule totals (cols R + S).

    Governing airflow = max(Calculated Exhaust Air, Calculated FA) in l/s.
    Plant cooling += selected unit hshp.total_capacity_kW.
    """
    results: list[dict[str, Any]] = []
    total_cooling = 0.0

    for group in fahu_groups:
        fahu_no = group.get("fahu") or group.get("unit_no") or ""
        if not fahu_no:
            continue

        exhaust = float(group.get("calculated_exhaust_air") or 0)
        calculated_fa = float(
            group.get("calculated_fa")
            or group.get("calculated_ea")
            or 0
        )
        governing_ls = max(exhaust, calculated_fa)

        model = pick_fahu_unit(catalogue_units, governing_ls, exhaust)
        cooling = fahu_cooling_kw(model) if model else None
        undersized = bool(
            model
            and (
                float(model.get("supply_air_flow_ls") or 0) < governing_ls
                or float(model.get("exhaust_air_flow_ls") or 0) < exhaust
            )
        )

        if cooling:
            total_cooling += cooling

        entry: dict[str, Any] = {
            "schedule": "CHILLED WATER FRESH AIR HANDLING UNIT SCHEDULE",
            "unit_no": fahu_no,
            "ahu": group.get("ahu"),
            "space_count": group.get("space_count"),
            "ventilation_schedule": group.get(
                "ventilation_schedule", "M-VENTILATION CALCULATIONS"
            ),
            "required": {
                "calculated_exhaust_air_ls": exhaust,
                "calculated_fa_ls": calculated_fa,
                "governing_airflow_ls": governing_ls,
            },
            "selected": None,
        }

        if model:
            entry["selected"] = {
                "brand": model.get("brand"),
                "model": model.get("model"),
                "tag": model.get("tag"),
                "supply_air_flow_ls": model.get("supply_air_flow_ls"),
                "exhaust_air_flow_ls": model.get("exhaust_air_flow_ls"),
                "cooling_kw": cooling,
            }
        if undersized:
            entry["status"] = "catalogue_undersized"
            entry["message"] = (
                f"No JADC FAHU meets {governing_ls:.0f} l/s supply / "
                f"{exhaust:.0f} l/s exhaust — largest catalogue unit returned"
            )

        results.append(entry)

    return results, total_cooling
