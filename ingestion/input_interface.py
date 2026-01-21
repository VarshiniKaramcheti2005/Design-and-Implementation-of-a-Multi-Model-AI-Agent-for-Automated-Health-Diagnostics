from __future__ import annotations
from dataclasses import dataclass
from typing import Optional
import os

@dataclass
class InputPayload:
    filename: str
    content_bytes: bytes
    mime_type: str

class InputInterface:
    def from_streamlit_upload(self, uploaded_file) -> Optional[InputPayload]:
        if uploaded_file is None:
            return None
        filename = uploaded_file.name
        content = uploaded_file.getvalue()
        mime = uploaded_file.type or self._infer_mime(filename)
        return InputPayload(filename=filename, content_bytes=content, mime_type=mime)

    def _infer_mime(self, filename: str) -> str:
        ext = os.path.splitext(filename.lower())[1]
        if ext == ".pdf":
            return "application/pdf"
        if ext in [".png", ".jpg", ".jpeg", ".webp"]:
            return "image/*"
        return "application/octet-stream"
