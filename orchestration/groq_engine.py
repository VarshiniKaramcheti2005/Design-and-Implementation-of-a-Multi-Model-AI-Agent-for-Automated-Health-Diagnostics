from __future__ import annotations
from typing import Dict, Any, Optional
import requests
from core.config import settings

GROQ_ENDPOINT = "https://api.groq.com/openai/v1/chat/completions"

class GroqMultiModelEngine:
    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        self.api_key = api_key if api_key is not None else settings.groq_api_key
        self.model = model if model is not None else settings.groq_model

    def enabled(self) -> bool:
        return bool(self.api_key)

    def json_repair_extraction(self, raw_text: str) -> Dict[str, Any]:
        if not self.enabled():
            return {"enabled": False, "rows": [], "note": "Groq disabled (missing GROQ_API_KEY)."}

        system = (
            "You are a medical report parsing assistant. "
            "Extract lab test rows from raw OCR/text. "
            "Return STRICT JSON: {rows:[{name:string,value:number,unit:string,ref_text:string|null}]}. "
            "If unsure, omit the row. No extra keys."
        )
        user = raw_text[:12000]

        payload = {
            "model": self.model,
            "temperature": 0.1,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "response_format": {"type": "json_object"},
        }
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        r = requests.post(GROQ_ENDPOINT, json=payload, headers=headers, timeout=60)
        r.raise_for_status()
        return r.json()
