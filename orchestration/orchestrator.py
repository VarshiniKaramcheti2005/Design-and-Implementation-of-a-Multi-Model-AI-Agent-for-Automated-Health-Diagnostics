from __future__ import annotations
from typing import Dict, Any, Optional
from core.types import UserContext
from core.config import settings
from ingestion.pdf_text import extract_text_from_pdf
from ingestion.ocr import ocr_pdf, ocr_image_bytes
from ingestion.table_parser import extract_parameters_from_text
from standardization.validator import DataValidatorAndStandardizer
from models.model1_interpretation import ParameterInterpreterModel1
from models.model2_patterns import PatternRecognitionModel2
from models.model3_context import ContextualAnalysisModel3
from orchestration.groq_engine import GroqMultiModelEngine

class Orchestrator:
    def __init__(self):
        self.validator = DataValidatorAndStandardizer()
        self.model1 = ParameterInterpreterModel1(borderline_pct=settings.borderline_pct)
        self.model2 = PatternRecognitionModel2()
        self.model3 = ContextualAnalysisModel3()
        self.groq = GroqMultiModelEngine()

    def run(self, filename: str, mime_type: str, content_bytes: bytes, ctx: Optional[UserContext] = None) -> Dict[str, Any]:
        # 1) Extract text
        if mime_type == "application/pdf" or filename.lower().endswith(".pdf"):
            text = extract_text_from_pdf(content_bytes)
            used_ocr = False
            if len(text.strip()) < 200:
                text = ocr_pdf(content_bytes)
                used_ocr = True
        else:
            text = ocr_image_bytes(content_bytes)
            used_ocr = True

        # 2) Parse parameters (deterministic)
        params, parse_issues = extract_parameters_from_text(text)

        # Optional: LLM repair if deterministic parse found nothing
        llm_repair = None
        if not params and self.groq.enabled():
            try:
                llm_repair = self.groq.json_repair_extraction(text)
            except Exception as e:
                llm_repair = {"enabled": True, "error": str(e)}

        # 3) Standardize/validate
        params_std, std_issues = self.validator.standardize(params)

        # 4) Model 1
        m1 = self.model1.interpret(params_std)

        # 5) Model 2
        m2 = self.model2.compute(params_std, ctx=ctx)

        # 6) Model 3
        m3 = self.model3.apply(m1, ctx)

        abnormal = [r for r in m1 if r.status in ["LOW", "HIGH", "BORDERLINE"]]
        synthesis = {
            "summary": f"Found {len(abnormal)} abnormal/borderline parameters out of {len(m1)} interpreted parameters.",
            "abnormal_parameters": [r.name for r in abnormal],
            "disclaimer": "This tool provides screening-style interpretation and is not medical advice. Consult a licensed clinician for diagnosis and treatment.",
        }

        return {
            "meta": {"filename": filename, "mime_type": mime_type, "used_ocr": used_ocr},
            "raw_text_preview": text[:2500],
            "parameters": [p.__dict__ | {"ref": (p.ref.__dict__ if p.ref else None)} for p in params_std],
            "issues": {"parse": parse_issues, "standardization": std_issues},
            "model1": [r.__dict__ for r in m1],
            "model2": {"features": m2.features, "flags": m2.flags, "narrative": m2.narrative},
            "model3": m3,
            "synthesis": synthesis,
            "llm_repair": llm_repair,
        }
