from __future__ import annotations
from typing import List, Dict, Any, Optional
from core.types import Model1Result, UserContext

class ContextualAnalysisModel3:
    def apply(self, model1: List[Model1Result], ctx: Optional[UserContext]) -> Dict[str, Any]:
        if not ctx:
            return {"notes": [], "prioritized": []}

        notes = []
        prioritized = []

        conditions = [c.lower() for c in (ctx.conditions or [])]
        if any("diab" in c for c in conditions):
            for r in model1:
                if "glucose" in r.name.lower() or "hba1c" in r.name.lower():
                    prioritized.append(r.name)
            if prioritized:
                notes.append("User-reported diabetes history: glucose/HbA1c results are prioritized for clinician follow-up.")

        return {"notes": notes, "prioritized": prioritized}
