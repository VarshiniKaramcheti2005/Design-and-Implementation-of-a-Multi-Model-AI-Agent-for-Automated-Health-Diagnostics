from __future__ import annotations
from dataclasses import dataclass
from typing import Optional, Dict, Any, List

@dataclass
class ReferenceRange:
    low: Optional[float]
    high: Optional[float]
    text: Optional[str] = None

@dataclass
class LabParameter:
    name: str
    value: float
    unit: str
    ref: Optional[ReferenceRange] = None
    source: str = "report"   # report|canonical|user_edit
    raw_name: Optional[str] = None

@dataclass
class Model1Result:
    name: str
    status: str  # LOW|NORMAL|HIGH|BORDERLINE|UNKNOWN
    rationale: str
    value: float
    unit: str
    ref_low: Optional[float]
    ref_high: Optional[float]

@dataclass
class Model2Result:
    features: Dict[str, float]
    flags: List[Dict[str, Any]]
    narrative: str

@dataclass
class UserContext:
    age: Optional[int] = None
    sex: Optional[str] = None  # female|male|other|unknown
    conditions: Optional[List[str]] = None
    meds: Optional[List[str]] = None
    lifestyle: Optional[Dict[str, Any]] = None
