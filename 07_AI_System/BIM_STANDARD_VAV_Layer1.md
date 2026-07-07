# BIM Standard — PI-VAV Terminals (Layer 1)

Project: KCS mechanical model  
Family: `IMP_HV_VAV_Terminals-Single_Duct`  
Schedule: `SCHEDULE OF PRESSURE INDEPENDENT VARIABLE AIR VOLUME (VAV) BOXES`

---

## Rule A — One serial format: `VAV-XX` (two digits)

| Revit family type (current) | Standard `M-UNIT NO.` | Schedule UNIT NO. |
|----------------------------|------------------------|-------------------|
| VAV-4  | **VAV-04** | VAV-04 |
| VAV-5  | **VAV-05** | VAV-05 |
| VAV-6  | **VAV-06** | VAV-06 |
| VAV-8  | **VAV-08** | VAV-08 |
| VAV-10 | **VAV-10** | VAV-10 |
| VAV-12 | **VAV-12** | VAV-12 |
| VAV-14 | **VAV-14** | VAV-14 |
| VAV-16 | **VAV-16** | VAV-16 |

**Action in family editor:** Rename types to match `M-UNIT NO.` (e.g. `VAV-4` → `VAV-04`).  
**Action in model:** Set default `M-UNIT NO.` on each type to the same value.

---

## Rule B — One physical size → one serial

- Do **not** create duplicate schedule serials for the same physical size (e.g. VAV-17 = VAV-06).
- Former untagged VAV-6 instances → **`M-UNIT NO. = VAV-06`** (merged).
- Use **REMARKS** or a zone parameter if a separate note is needed on drawings.

---

## Rule C — Catalogue data on **type** parameters (family edit)

Move these from instance to **type** parameters in the family (if currently instance-only):

| Schedule column | Shared parameter |
|-----------------|------------------|
| FLOW RATE MAX | M-MAX. AIR FLOW RATE |
| FLOW RATE MIN | M-MIN. AIR FLOW RATE |
| INLET DIA. | M-INLET SIZE |
| PRESSURE DROP | M-MAX. STATIC PRESSURE |
| MAX DBA | M-MAX. DBA LEVEL |
| V / PH / HZ | M-VOLTAGE / M-PHASE / M-HERTZ |

**Why:** One value per size → no `<varies>` when schedule groups by `M-UNIT NO.`

**Family edit steps:**
1. Open `IMP_HV_VAV_Terminals-Single_Duct.rfa`
2. Family Types → set default `M-UNIT NO.` per type from table above
3. For each catalogue field: change parameter from **Instance** to **Type** (or duplicate as type param and formula)
4. Load family into project → swap types if needed

---

## Rule D — Schedule view settings

Schedule: `SCHEDULE OF PRESSURE INDEPENDENT VARIABLE AIR VOLUME (VAV) BOXES`

| Setting | Value |
|---------|--------|
| Sort by | M-UNIT NO. (or UNIT NO.) |
| Itemize every instance | **Unchecked** |
| Blank line between groups | Optional |
| Columns written by automation | C–J only |
| Columns never overwritten | A (UNIT NO.), B (QTY.), K (REMARKS) |

---

## Validation (before export / webhook)

Run: `py -3 scripts/validate_vav_layer1.py`

Must pass:

- [ ] Every VAV instance has non-empty `M-UNIT NO.`
- [ ] Every `M-UNIT NO.` exists in `vav_size_table.json`
- [ ] No duplicate serial for same family type (except intentional REMARKS split)
- [ ] Instance `M-UNIT NO.` matches `vav_type_map.json` for its family type

---

## Files in this repo

| File | Role |
|------|------|
| `07_AI_System/vav_type_map.json` | Family type → standard M-UNIT NO. |
| `07_AI_System/vav_size_table.json` | Catalogue rows keyed by M-UNIT NO. |
| `pyrevit/Layer1_VAV_Standardize.pushbutton/script.py` | Model cleanup (merge tags, validate) |
