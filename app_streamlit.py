import streamlit as st
import pandas as pd
from core.types import UserContext
from ingestion.input_interface import InputInterface
from orchestration.orchestrator import Orchestrator
from storage.supabase_client import SupabaseStore

st.set_page_config(page_title="Blood Report Interpreter", layout="wide")
st.title("Blood Report Interpreter — Multi-Model AI Agent")
st.caption("Upload a blood report, extract key parameters, run Model 1 (levels) and Model 2 (patterns), and optionally apply Model 3 (context).")

with st.expander("Safety disclaimer", expanded=True):
    st.warning("This tool provides screening-style interpretation and is not medical advice. Consult a licensed clinician for diagnosis and treatment.")

st.sidebar.header("Optional User Context (Model 3)")
age = st.sidebar.number_input("Age", min_value=0, max_value=120, value=0)
sex = st.sidebar.selectbox("Sex", ["unknown", "female", "male", "other"])
conditions = st.sidebar.text_input("Conditions (comma-separated)", "")
meds = st.sidebar.text_input("Medications (comma-separated)", "")
lifestyle = st.sidebar.text_area("Lifestyle notes (free text)", "")

ctx = UserContext(
    age=int(age) if age else None,
    sex=sex,
    conditions=[c.strip() for c in conditions.split(",") if c.strip()] if conditions else [],
    meds=[m.strip() for m in meds.split(",") if m.strip()] if meds else [],
    lifestyle={"notes": lifestyle.strip()} if lifestyle.strip() else {}
)

uploaded = st.file_uploader("Upload blood report (PDF / PNG / JPG)", type=["pdf", "png", "jpg", "jpeg", "webp"])

input_interface = InputInterface()
orchestrator = Orchestrator()
store = SupabaseStore()

if uploaded:
    payload = input_interface.from_streamlit_upload(uploaded)
    st.info(f"Loaded: {payload.filename} ({payload.mime_type})")

    if st.button("Run Extraction + Analysis"):
        with st.spinner("Processing..."):
            output = orchestrator.run(payload.filename, payload.mime_type, payload.content_bytes, ctx=ctx)

        st.success("Done. Review results below.")

        if store.enabled():
            report_id = store.insert_report({
                "filename": output["meta"]["filename"],
                "mime_type": output["meta"]["mime_type"],
                "meta": output["meta"],
            })
            if report_id:
                store.insert_extraction({
                    "report_id": report_id,
                    "parameters": output["parameters"],
                    "issues": output["issues"],
                    "raw_text_preview": output["raw_text_preview"],
                })
                store.insert_model_outputs({
                    "report_id": report_id,
                    "model1": output["model1"],
                    "model2": output["model2"],
                    "model3": output["model3"],
                    "synthesis": output["synthesis"],
                    "llm_repair": output.get("llm_repair"),
                })
                st.caption("Stored results in Supabase.")
        else:
            st.caption("Supabase not configured; running without persistence.")

        tab1, tab2, tab3, tab4 = st.tabs(["Extraction", "Model 1", "Model 2", "Synthesis"])

        with tab1:
            st.subheader("Raw text preview (first ~2500 chars)")
            st.code(output["raw_text_preview"] or "(empty)")

            st.subheader("Parsed parameters")
            dfp = pd.DataFrame([
                {
                    "name": p["name"],
                    "value": p["value"],
                    "unit": p["unit"],
                    "ref_low": (p["ref"]["low"] if p["ref"] else None),
                    "ref_high": (p["ref"]["high"] if p["ref"] else None),
                    "ref_text": (p["ref"]["text"] if p["ref"] else None),
                } for p in output["parameters"]
            ])
            st.dataframe(dfp, use_container_width=True)

            if output["issues"]["parse"] or output["issues"]["standardization"]:
                st.subheader("Issues / warnings")
                st.json(output["issues"])

            if output.get("llm_repair"):
                st.subheader("LLM repair (if enabled and needed)")
                st.json(output["llm_repair"])

        with tab2:
            st.subheader("Model 1: Parameter Interpretation")
            df1 = pd.DataFrame(output["model1"])
            st.dataframe(df1, use_container_width=True)

        with tab3:
            st.subheader("Model 2: Pattern Recognition & Risk (screening-style)")
            st.write("Derived features")
            st.json(output["model2"]["features"])
            st.write("Flags")
            st.json(output["model2"]["flags"])
            st.write("Narrative")
            st.info(output["model2"]["narrative"])

        with tab4:
            st.subheader("Synthesis")
            st.json(output["synthesis"])
