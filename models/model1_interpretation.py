from __future__ import annotations
from typing import List
from core.types import LabParameter, Model1Result

def _is_borderline(value: float, boundary: float, pct: float) -> bool:
    if boundary == 0:
        return False
    return abs(value - boundary) <= abs(boundary) * pct

class ParameterInterpreterModel1:
    def __init__(self, borderline_pct: float = 0.05):
        self.borderline_pct = borderline_pct

    def interpret(self, params: List[LabParameter]) -> List[Model1Result]:
        results: List[Model1Result] = []
        for p in params:
            if not p.ref or (p.ref.low is None and p.ref.high is None):
                results.append(Model1Result(
                    name=p.name, status="UNKNOWN",
                    rationale="Reference range not available from report; unable to classify deterministically.",
                    value=p.value, unit=p.unit, ref_low=None, ref_high=None
                ))
                continue

            low, high = p.ref.low, p.ref.high
            if low is not None and p.value < low:
                status = "LOW"
                rationale = f"Value {p.value:g} is below the lower bound {low:g}."
            elif high is not None and p.value > high:
                status = "HIGH"
                rationale = f"Value {p.value:g} is above the upper bound {high:g}."
            else:
                if low is not None and _is_borderline(p.value, low, self.borderline_pct):
                    status = "BORDERLINE"
                    rationale = f"Value {p.value:g} is close to the lower bound {low:g} (±{self.borderline_pct*100:.0f}%)."
                elif high is not None and _is_borderline(p.value, high, self.borderline_pct):
                    status = "BORDERLINE"
                    rationale = f"Value {p.value:g} is close to the upper bound {high:g} (±{self.borderline_pct*100:.0f}%)."
                else:
                    status = "NORMAL"
                    rationale = "Value is within the stated reference range."

            results.append(Model1Result(
                name=p.name, status=status, rationale=rationale,
                value=p.value, unit=p.unit, ref_low=low, ref_high=high
            ))
        return results
