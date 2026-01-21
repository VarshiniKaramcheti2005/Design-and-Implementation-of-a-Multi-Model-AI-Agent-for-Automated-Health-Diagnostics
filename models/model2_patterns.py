from __future__ import annotations
from typing import Dict, List, Any, Optional
from core.types import LabParameter, Model2Result, UserContext

def _safe_div(a: float, b: float) -> Optional[float]:
    return None if b == 0 else a / b

class PatternRecognitionModel2:
    def compute(self, parameters: List[LabParameter], ctx: Optional[UserContext] = None) -> Model2Result:
        by_name = {p.name: p for p in parameters}
        features: Dict[str, float] = {}
        flags: List[Dict[str, Any]] = []

        tc = by_name.get("Total Cholesterol")
        hdl = by_name.get("HDL Cholesterol")
        ldl = by_name.get("LDL Cholesterol")
        tg = by_name.get("Triglycerides")

        if tc and hdl:
            features["non_hdl_mgdl"] = float(tc.value - hdl.value)
            r = _safe_div(tc.value, hdl.value)
            if r is not None:
                features["tc_hdl_ratio"] = float(r)

        if ldl and hdl:
            r = _safe_div(ldl.value, hdl.value)
            if r is not None:
                features["ldl_hdl_ratio"] = float(r)

        if tg and hdl:
            r = _safe_div(tg.value, hdl.value)
            if r is not None:
                features["tg_hdl_ratio"] = float(r)

        # Conservative rules
        if tg and hdl:
            sex = (ctx.sex.lower() if ctx and ctx.sex else "unknown")
            hdl_low = 50.0 if sex == "female" else 40.0
            if tg.value >= 150 and hdl.value < hdl_low:
                flags.append({
                    "pattern": "atherogenic_dyslipidemia_signal",
                    "severity": "moderate",
                    "evidence": {"Triglycerides": tg.value, "HDL": hdl.value, "hdl_low_threshold": hdl_low},
                    "note": "Elevated triglycerides with low HDL can be associated with increased cardiometabolic risk."
                })

        if "non_hdl_mgdl" in features and features["non_hdl_mgdl"] >= 160:
            flags.append({
                "pattern": "elevated_non_hdl",
                "severity": "moderate",
                "evidence": {"non_hdl_mgdl": features["non_hdl_mgdl"]},
                "note": "Non-HDL cholesterol is elevated; discuss overall lipid management with a clinician."
            })

        narrative = self._narrative(features, flags)
        return Model2Result(features=features, flags=flags, narrative=narrative)

    def _narrative(self, features: Dict[str, float], flags: List[Dict[str, Any]]) -> str:
        if not features and not flags:
            return "No pattern-level features could be computed from the extracted parameters."
        parts = []
        if features:
            parts.append("Computed derived lipid features/ratios where applicable.")
        parts.append("Detected screening-style patterns based on conservative thresholds." if flags else "No screening-style patterns were triggered by the available values.")
        return " ".join(parts)
