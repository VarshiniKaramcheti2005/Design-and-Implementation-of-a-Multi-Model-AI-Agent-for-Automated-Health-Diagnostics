from __future__ import annotations
import re
from typing import List, Tuple, Optional, Dict
from core.types import LabParameter, ReferenceRange

# Heuristic line parser. Works best on "test value unit range" style rows.
# Examples:
#   Hemoglobin 12.1 g/dL 12.0 - 15.5
#   Total Cholesterol 210 mg/dL <200
#   TSH 6.2 uIU/mL 0.4-4.0

LINE_RE = re.compile(
    r'^\s*(?P<name>[A-Za-z][A-Za-z0-9\-\s\(\)\/%\.]+?)\s{1,}(?P<value>[-+]?\d+(?:\.\d+)?)\s*(?P<unit>[A-Za-zµ%\/\.\-\^0-9]+)?(?:\s{1,}|\s*)(?P<ref>(?:\(?\s*(?:<|>|<=|>=)?\s*\d+(?:\.\d+)?\s*(?:-\s*\d+(?:\.\d+)?)?\s*\)?|(?:<|>|<=|>=)\s*\d+(?:\.\d+)?|(?:\d+(?:\.\d+)?\s*-\s*\d+(?:\.\d+)?)))?\s*$'
)

RANGE_RE = re.compile(r'(?P<low>\d+(?:\.\d+)?)\s*-\s*(?P<high>\d+(?:\.\d+)?)')
THRESH_RE = re.compile(r'(?P<op><=|>=|<|>)\s*(?P<x>\d+(?:\.\d+)?)')

def parse_reference(ref_text: str) -> ReferenceRange:
    ref_text = (ref_text or "").strip().strip("()")
    m = RANGE_RE.search(ref_text)
    if m:
        return ReferenceRange(low=float(m.group("low")), high=float(m.group("high")), text=ref_text)
    m = THRESH_RE.search(ref_text)
    if m:
        op, x = m.group("op"), float(m.group("x"))
        if op in ["<", "<="]:
            return ReferenceRange(low=None, high=x, text=ref_text)
        return ReferenceRange(low=x, high=None, text=ref_text)
    return ReferenceRange(low=None, high=None, text=ref_text or None)

def extract_parameters_from_text(text: str, max_lines: int = 4000) -> Tuple[List[LabParameter], List[Dict]]:
    params: List[LabParameter] = []
    issues: List[Dict] = []
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()][:max_lines]

    for ln in lines:
        if len(ln) < 4:
            continue
        if any(k in ln.lower() for k in ["patient", "doctor", "laboratory", "address", "date of", "specimen"]):
            continue

        m = LINE_RE.match(ln)
        if not m:
            continue

        name = m.group("name").strip()
        value = float(m.group("value"))
        unit = (m.group("unit") or "").strip()
        ref_raw = (m.group("ref") or "").strip()
        ref = parse_reference(ref_raw) if ref_raw else None

        if len(name) < 2 or name.lower() in ["value", "result"]:
            continue

        params.append(LabParameter(name=name, value=value, unit=unit, ref=ref, raw_name=name))

    if not params:
        issues.append({"type": "no_parameters_found", "message": "No lab parameters matched parsing patterns. Consider OCR or manual correction."})
    return params, issues
