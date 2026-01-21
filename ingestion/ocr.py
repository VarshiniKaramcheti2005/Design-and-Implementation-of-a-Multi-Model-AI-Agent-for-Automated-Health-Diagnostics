from __future__ import annotations
import io
from typing import List
import fitz  # pymupdf
from PIL import Image
import pytesseract

def pdf_to_images(pdf_bytes: bytes, dpi: int = 200) -> List[Image.Image]:
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    images: List[Image.Image] = []
    for i in range(len(doc)):
        page = doc[i]
        mat = fitz.Matrix(dpi/72, dpi/72)
        pix = page.get_pixmap(matrix=mat, alpha=False)
        img = Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB")
        images.append(img)
    return images

def ocr_images(images: List[Image.Image]) -> str:
    return "\n".join(pytesseract.image_to_string(img) for img in images).strip()

def ocr_pdf(pdf_bytes: bytes, dpi: int = 200) -> str:
    return ocr_images(pdf_to_images(pdf_bytes, dpi=dpi))

def ocr_image_bytes(image_bytes: bytes) -> str:
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    return pytesseract.image_to_string(img).strip()
