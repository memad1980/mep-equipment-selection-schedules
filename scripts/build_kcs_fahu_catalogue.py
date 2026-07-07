"""Build KCS MEKAR FAHU catalogue from Data sheet-FAHU-KHALIFA CITY SCHOOL.pdf."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pdfplumber

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "catalogues" / "JADC" / "FAHU_vendor_catalogue.json"
PDF = Path(
    r"D:\Recovered Data\06-All Companies I worked with\IMPLEMENT ENGINEERING CONSULTANTS"
    r"\01-Projects\01-KCS\MEP Calculations\01-HVAC\Selections\20241114 MEKAR"
    r"\Data sheet-FAHU-KHALIFA CITY SCHOOL.pdf"
)


def extract_pdf_text(pdf_path: Path) -> str:
    with pdfplumber.open(pdf_path) as pdf:
        return "\n".join(page.extract_text() or "" for page in pdf.pages)


def _f(text: str, pat: str) -> float | None:
    m = re.search(pat, text, re.I | re.S)
    return float(m.group(1)) if m else None


def _s(text: str, pat: str) -> str | None:
    m = re.search(pat, text, re.I | re.S)
    return m.group(1).strip() if m else None


def build_units(extract: str) -> list[dict]:
    units: list[dict] = []
    for chunk in re.split(r"Unit reference ", extract)[1:]:
        tag = chunk.splitlines()[0].strip()
        supply_m3h = _f(chunk, r"SUPPLY AIR FLOW\s+([\d.]+)\s*m")
        if supply_m3h is None:
            continue
        return_m3h = _f(chunk, r"RETURN AIR FLOW\s+([\d.]+)\s*m")
        cool_total = _f(chunk, r"Total capacity\s+([\d.]+)\s*kW")
        cool_sens = _f(chunk, r"Sensible capacity\s+([\d.]+)\s*kW")
        hm = re.search(r"Height\s+([\d.]+)\s*\+\s*([\d.]+)\s*mm", chunk)
        if hm:
            height_mm = float(hm.group(1)) + float(hm.group(2))
        else:
            height_mm = _f(chunk, r"Height\s+([\d.]+)\s*mm")
        supply_ls = round(supply_m3h / 3.6, 2)
        return_ls = round(return_m3h / 3.6, 2) if return_m3h else None
        units.append({
            "brand": "MEKAR",
            "model": _s(chunk, r"UNIT SIZE:\s*(\S+)"),
            "tag": tag,
            "source_file": "Data sheet-FAHU-KHALIFA CITY SCHOOL.pdf",
            "project_reference": "Khalifa City School / KCS-MZA",
            "type": "100% Fresh Air Handling Unit with sorption energy recovery wheel + CHW cooling coil",
            "weight_kg": _f(chunk, r"Gross dry weight\s+([\d.]+)\s*kg"),
            "dimensions_mm": {
                "length": _f(chunk, r"Length\s+([\d.]+)\s*mm"),
                "width": _f(chunk, r"Width\s+([\d.]+)\s*mm"),
                "height": height_mm,
            },
            "supply_air_flow_ls": supply_ls,
            "supply_air_flow_m3h": supply_m3h,
            "exhaust_air_flow_ls": return_ls,
            "exhaust_air_flow_m3h": return_m3h,
            "fresh_air_pct": 100,
            "cooling_capacity_kw": cool_total,
            "energy_recovery_wheel": {
                "brand": "MEKAR / Sorption",
                "model": _s(chunk, r"MODEL\s*:\s*(HRW-[^\n]+)"),
                "total_effectiveness_pct": _f(chunk, r"TOTAL EFFECTIVENESS\s*:\s*([\d.]+)\s*%"),
            },
            "hshp": {
                "total_capacity_kW": cool_total,
                "sensible_capacity_kW": cool_sens,
                "airflow_ls": supply_ls,
            },
            "supply_fan": {
                "esp_Pa": _f(chunk, r"SUPPLY EXTERNAL STATIC PRESSURE\s+([\d.]+)\s*Pa"),
            },
            "exhaust_fan": {
                "esp_Pa": _f(chunk, r"RETURN EXTERNAL STATIC PRESSURE\s+([\d.]+)\s*Pa"),
            },
            "total_electrical_power_kW": _f(chunk, r"Tot\. electrical power\s+([\d.]+)\s*kW"),
            "offer_reference": "MEKAR Offer 7386-24",
            "saved_date": "2024-11-14",
        })
    return sorted(units, key=lambda u: u["supply_air_flow_ls"] or 0)


def main() -> None:
    if not PDF.is_file():
        raise FileNotFoundError(f"PDF not found: {PDF}")
    extract = extract_pdf_text(PDF)
    units = build_units(extract)
    catalogue = {
        "equipment_type": "FAHU",
        "source_project": "KCS-MZA",
        "description": (
            "MEKAR Pro Air Evolution FAHUs for Khalifa City School. "
            "Extracted from Data sheet-FAHU-KHALIFA CITY SCHOOL.pdf (Offer 7386-24, 14-Nov-2024)."
        ),
        "source_folder": "01-KCS/MEP Calculations/01-HVAC/Selections/20241114 MEKAR",
        "source_pdf": str(PDF),
        "generated_date": "2026-07-07",
        "vendor": "MEKAR srl",
        "unit_count": len(units),
        "data_integrity_notes": [
            "Single source PDF only: Data sheet-FAHU-KHALIFA CITY SCHOOL.pdf.",
            "Cooling duty for plant total = COOLING COIL Total capacity (kW).",
            "Airflow: m3/h converted to l/s (divide by 3.6).",
            "Units: FAHU-15(A)&(B), FAHU-17, FAHU-19, FAHU-20, FAHU-21, FAHU-23.",
        ],
        "units": units,
    }
    OUT.write_text(json.dumps(catalogue, indent=2), encoding="utf-8")
    print(f"Wrote {len(units)} units -> {OUT}")
    for u in units:
        print(f"  {u['tag']}: {u['supply_air_flow_ls']} l/s, {u['cooling_capacity_kw']} kW")


if __name__ == "__main__":
    main()
