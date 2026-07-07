# Family editor checklist — Layer 1 Rule C (type parameters)

Complete these steps in **Revit → Edit Family** for `IMP_HV_VAV_Terminals-Single_Duct.rfa`.

## 1. Rename family types (Rule A)

| Current name | Rename to |
|--------------|-----------|
| VAV-4  | VAV-04 |
| VAV-5  | VAV-05 |
| VAV-6  | VAV-06 |
| VAV-8  | VAV-08 |

(VAV-10, VAV-12, VAV-14, VAV-16 already correct.)

## 2. Default M-UNIT NO. on each type

Family Types dialog → for each type set **M-UNIT NO.** = type name (e.g. VAV-04).

## 3. Move catalogue fields to **Type** parameters (Rule C)

In Manage → Parameters, for each parameter below:

- If **Instance** → duplicate or change to **Type** (Revit may require duplicate + hide instance)
- Set default values from `07_AI_System/vav_size_table.json`

| Parameter | Example VAV-08 value |
|-----------|----------------------|
| M-MAX. AIR FLOW RATE | 250 l/s |
| M-MIN. AIR FLOW RATE | 35 l/s |
| M-INLET SIZE | 150 mm |
| M-MAX. STATIC PRESSURE | 100 Pa |
| M-MAX. DBA LEVEL | 24 |
| M-VOLTAGE | 230 |
| M-PHASE | 1 |
| M-HERTZ | 60 |

## 4. Load into project

- Load family (overwrite existing)
- **Do not** change instance tags if Layer 1 pyRevit script already ran
- Verify schedule grouped view — no `<varies>` on MAX/MIN

## 5. Schedule view (Rule D)

Properties → Sorting/Grouping:

- Sort: M-UNIT NO.
- **Itemize every instance:** OFF

---

After family edit, run:

```powershell
py -3 scripts\validate_vav_layer1.py
```
