from __future__ import annotations
from typing import Tuple
from core.types import LabParameter

def _u(unit: str) -> str:
    return (unit or "").strip().lower()

def convert_glucose_to_mgdl(value: float, unit: str) -> Tuple[float, str]:
    if _u(unit) in ["mmol/l", "mmol\l"]:
        return value * 18.0182, "mg/dL"
    return value, unit

def convert_cholesterol_to_mgdl(value: float, unit: str) -> Tuple[float, str]:
    if _u(unit) in ["mmol/l", "mmol\l"]:
        return value * 38.67, "mg/dL"
    return value, unit

def convert_triglycerides_to_mgdl(value: float, unit: str) -> Tuple[float, str]:
    if _u(unit) in ["mmol/l", "mmol\l"]:
        return value * 88.57, "mg/dL"
    return value, unit

def normalize_units(param: LabParameter) -> LabParameter:
    name = (param.name or "").lower()
    if "glucose" in name:
        param.value, param.unit = convert_glucose_to_mgdl(param.value, param.unit)
    if "cholesterol" in name and "hdl" not in name and "ldl" not in name:
        param.value, param.unit = convert_cholesterol_to_mgdl(param.value, param.unit)
    if "triglycer" in name:
        param.value, param.unit = convert_triglycerides_to_mgdl(param.value, param.unit)
    return param
