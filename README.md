# MEP Mechanical Equipment Selection & Schedules

Automation chain: **IES Load Import ? equipment_input.json ? select_equipment.py ? equipment_selections.json ? pyRevit apply ? Revit schedules**

## Layout

| Path | Role |
|------|------|
| `HVAC_Equipment_Selection_Cursor_Automation_Guide_v9.pdf` | Full workflow spec (AHU, FCU, FAHU, chiller, CHW pumps, smoke, ventilation fans, VAV) |
| `07_AI_System/project_config.json` | User choices: chiller type, CHW system, pump heads, smoke fan counts, EXF E.S.P |
| `07_AI_System/equipment_input.json` | Exported from Revit after IES Load Import (pyRevit hook) |
| `07_AI_System/vav_size_table.json` | Master PI-VAV size rows — values for schedule cols C–J only |
| `07_AI_System/equipment_selections.json` | Output manifest for schedule apply script |
| `scripts/select_equipment.py` | Selection engine |
| `scripts/vav_selection.py` | VAV schedule fill (highlighted cols C–J only) |
| Vendor JSON | `D:\Recovered Data\18-Claude Results\01-Claude Cowork\01_MEP AI Automation System\07_EQUIPMENT_CATALOGUES` |

## Quick test

```powershell
copy "07_AI_System\equipment_input.sample.json" "07_AI_System\equipment_input.json"
py -3 scripts\select_equipment.py
```

## VAV schedule (PI-VAV boxes)

Target: **SCHEDULE OF PRESSURE INDEPENDENT VARIABLE AIR VOLUME (VAV) BOXES**

- **Read from Revit:** UNIT NO. (col A) and QTY. (col B) — already populated in the model
- **Fill only:** FLOW MAX/MIN, INLET DIA, PRESSURE DROP, MAX DBA, V, PH, HZ (cols C–J)
- **Do not overwrite:** REMARKS (col K)
- Export rows as `vav_schedule_rows` in `equipment_input.json`; selection uses `vav_size_table.json`

## Cursor Automation

1. **Trigger:** Webhook (from pyRevit after IES Load Import)
2. **Repo:** This folder
3. **Instructions:** Run `python scripts/select_equipment.py`; write `equipment_selections.json`; flag `pending_user_input` when config incomplete
4. **Apply:** pyRevit `Apply Equipment Selections` reads output JSON and updates Revit schedules

## Next build steps

1. pyRevit hook on IES Load Import — export spaces + calc schedules + VAV schedule rows
2. `apply_equipment_schedules.py` — Revit schedule write-back (VAV: cols C–J only)
3. Wire FAHU cooling into plant total from FAHU catalogue
4. Point AHU/FCU catalogues to project-specific set (GEM / JADC / GENERIC)
