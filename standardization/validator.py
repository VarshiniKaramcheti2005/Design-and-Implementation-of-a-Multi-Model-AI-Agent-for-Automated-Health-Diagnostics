from __future__ import annotations
from typing import List, Dict, Tuple
import yaml
from core.types import LabParameter
from standardization.units import normalize_units

def load_synonyms(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}

def build_reverse_synonyms(syn: dict) -> dict:
    rev = {}
    for canonical, aliases in (syn or {}).items():
        rev[canonical.lower()] = canonical
        for a in (aliases or []):
            rev[a.lower()] = canonical
    return rev

class DataValidatorAndStandardizer:
    def __init__(self, synonyms_path: str = "standardization/synonyms.yaml"):
        self.synonyms = load_synonyms(synonyms_path)
        self.rev = build_reverse_synonyms(self.synonyms)

    def standardize(self, params: List[LabParameter]) -> Tuple[List[LabParameter], List[Dict]]:
        issues: List[Dict] = []
        out: List[LabParameter] = []

        for p in params:
            key = (p.name or "").strip().lower()
            if key in self.rev:
                p.name = self.rev[key]

            p = normalize_units(p)

            # Plausibility checks (extend)
            if p.name.lower() == "hemoglobin" and not (0 <= p.value <= 30):
                issues.append({"type": "plausibility", "parameter": p.name, "value": p.value, "message": "Hemoglobin out of plausibility range; check OCR."})
            if "glucose" in p.name.lower() and not (20 <= p.value <= 800):
                issues.append({"type": "plausibility", "parameter": p.name, "value": p.value, "message": "Glucose out of plausibility range; check OCR."})

            out.append(p)

        return out, issues
