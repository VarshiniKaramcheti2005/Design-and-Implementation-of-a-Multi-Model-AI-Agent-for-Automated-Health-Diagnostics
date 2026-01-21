# Blood Report Interpreter — Starter Codebase (Streamlit + Groq + Supabase)

This repository is a **starter implementation** for an end-to-end system that:
1) uploads a blood report (PDF/image),
2) extracts parameters (PDF text + OCR fallback),
3) standardizes/validates,
4) runs Model 1 (parameter interpretation) and Model 2 (pattern recognition),
5) (optional) runs Model 3 (contextual analysis),
6) stores artifacts in Supabase,
7) renders results in Streamlit.

## 1) Quickstart

### Install
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate

pip install -r requirements.txt
```

### Configure
```bash
cp .env.example .env
# Fill GROQ_API_KEY, SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY
```

### Run
```bash
streamlit run app_streamlit.py
```

## 2) OCR prerequisite
OCR uses `pytesseract`. You must install the **Tesseract binary** on your OS and ensure it is on PATH.

## 3) Supabase schema
Run `storage/schema.sql` in Supabase SQL editor.

## 4) Safety
This tool provides screening-style interpretation and is not medical advice.
Consult a licensed clinician for diagnosis and treatment.
