# MEP Mechanical Equipment Selection & Schedules

Automation chain: **IES Load Import -> equipment_input.json -> select_equipment.py -> equipment_selections.json -> pyRevit apply -> Revit schedules**

## Layout

| Path | Role |
|------|------|
| `HVAC_Equipment_Selection_Cursor_Automation_Guide_v9.pdf` | Full workflow spec (AHU, FCU, FAHU, chiller, CHW pumps, smoke, ventilation fans, VAV) |
| `07_AI_System/project_config.json` | User choices: catalogues, CHW, smoke fans, EXF E.S.P, webhook URL |
| `07_AI_System/automation_prompt.txt` | Paste into Cursor Automation Instructions |
| `07_AI_System/equipment_input.json` | Exported from Revit after IES Load Import |
| `07_AI_System/vav_size_table.json` | Master PI-VAV rows keyed by M-UNIT NO. |
| `catalogues/` | GEM (AHU/FCU), JADC (chiller/pumps), GENERIC (fans) - for cloud automation |
| `scripts/select_equipment.py` | Selection engine |
| `scripts/vav_selection.py` | VAV schedule fill (cols C-J only) |

## Quick test

```powershell
copy "07_AI_System\equipment_input.sample.json" "07_AI_System\equipment_input.json"
py -3 scripts\select_equipment.py
```

## VAV schedule (PI-VAV boxes) - Option 1: M-UNIT NO. master

Target: **SCHEDULE OF PRESSURE INDEPENDENT VARIABLE AIR VOLUME (VAV) BOXES**

1. Export from Revit: count by `M-UNIT NO.` -> `07_AI_System/vav_revit_audit.json`
2. Merge: `py -3 scripts/export_vav_schedule.py`
3. Select: `py -3 scripts/select_equipment.py`
4. Apply manifest: `py -3 scripts/apply_vav_by_unit_no.py`
5. Revit apply: cols C-J on every instance where `M-UNIT NO.` matches

## Cursor Automation

**Repo:** `memad1980/mep-equipment-selection-schedules` (branch `main`)

1. **Trigger:** Incoming webhook (URL in `07_AI_System/project_config.json`)
2. **Instructions:** Paste from `07_AI_System/automation_prompt.txt`
3. **Tools:** Git checkout only (no Revit MCP in cloud)
4. **Auth:** Automations UI -> Webhook -> Generate auth header; set env var `CURSOR_AUTOMATION_WEBHOOK_AUTH`
5. **Catalogues:** `catalogues/` in repo (GEM + JADC + GENERIC)
6. **Apply:** Local pyRevit or Revit MCP (cloud does not write Revit)

### Test webhook (PowerShell)

```powershell
$headers = @{ "Authorization" = $env:CURSOR_AUTOMATION_WEBHOOK_AUTH }
$body = Get-Content "07_AI_System\equipment_input.json" -Raw
Invoke-RestMethod -Uri (Get-Content "07_AI_System\project_config.json" | ConvertFrom-Json).webhook_url -Method POST -Headers $headers -Body $body -ContentType "application/json"
```

## KCS catalogue routing

| Equipment | Folder |
|-----------|--------|
| AHU, FCU | `catalogues/GEM/` |
| Chiller, CHW pumps | `catalogues/JADC/` |
| Smoke + EXF fans | `catalogues/GENERIC/` |
| VAV | `07_AI_System/vav_size_table.json` |

Set in `07_AI_System/project_config.json` -> `catalogue_overrides`.

## Next build steps

1. pyRevit export hook + POST webhook after IES Load Import
2. Apply script for all equipment schedules
3. FAHU selection + plant cooling total
