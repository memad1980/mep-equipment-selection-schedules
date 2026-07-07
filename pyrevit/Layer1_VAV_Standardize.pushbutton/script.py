# -*- coding: utf-8 -*-
"""Layer 1 — Standardize VAV M-UNIT NO. tags in the open Revit model."""

from __future__ import print_function

import json
import os

from Autodesk.Revit.DB import BuiltInCategory, BuiltInParameter, FilteredElementCollector, StorageType
from pyrevit import revit, script

doc = revit.doc
logger = script.get_logger()

ROOT = r"D:\Recovered Data\20-AI Cursor\02-Projects\01_MEP AI Automation System (Cursor)\01_Mechanical Equipment Selection & Schedules"
TYPE_MAP_PATH = os.path.join(ROOT, "07_AI_System", "vav_type_map.json")
FAMILY_NAME = "IMP_HV_VAV_Terminals-Single_Duct"
PARAM_UNIT = "M-UNIT NO."


def load_type_map():
    with open(TYPE_MAP_PATH, "r") as f:
        return json.load(f)


def get_param_string(element, name):
    p = element.LookupParameter(name)
    if p is None or not p.HasValue or p.StorageType != StorageType.String:
        return None
    return p.AsString()


def set_param_string(element, name, value):
    p = element.LookupParameter(name)
    if p is None or p.IsReadOnly or p.StorageType != StorageType.String:
        return False
    p.Set(str(value))
    return True


def type_name(symbol):
    p = symbol.get_Parameter(BuiltInParameter.SYMBOL_NAME_PARAM)
    return p.AsString() if p else symbol.Name


def main():
    cfg = load_type_map()
    type_to_unit = cfg.get("type_to_unit_no") or {}
    deprecated = cfg.get("deprecated_unit_nos") or {}

    instances = (
        FilteredElementCollector(doc)
        .OfCategory(BuiltInCategory.OST_MechanicalEquipment)
        .WhereElementIsNotElementType()
        .ToElements()
    )

    merged = 0
    normalized = 0
    counts = {}

    with revit.Transaction("Layer1 VAV Standardize M-UNIT NO."):
        for el in instances:
            sym = doc.GetElement(el.GetTypeId())
            if sym is None or sym.Family.Name != FAMILY_NAME:
                continue

            tname = type_name(sym)
            expected = type_to_unit.get(tname, tname)
            current = get_param_string(el, PARAM_UNIT)

            if current in deprecated:
                current = deprecated[current]
                if set_param_string(el, PARAM_UNIT, current):
                    merged += 1

            if not current:
                if set_param_string(el, PARAM_UNIT, expected):
                    normalized += 1
                    current = expected

            if current:
                counts[current] = counts.get(current, 0) + 1

    print("Layer 1 VAV standardize complete")
    print("  merged deprecated tags: {}".format(merged))
    print("  filled empty tags: {}".format(normalized))
    for unit_no in sorted(counts):
        print("    {} : {}".format(unit_no, counts[unit_no]))


if __name__ == "__main__":
    main()
