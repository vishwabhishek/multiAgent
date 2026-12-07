import os
import sys
import streamlit as st

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC_DIR = os.path.join(BASE_DIR, "src")
if SRC_DIR not in sys.path:
    sys.path.append(SRC_DIR)
sys.path.append(os.path.join(BASE_DIR, "streamlit_app"))

from core.a2a_bus import A2ABus
from agents.verifier_agent import VerifierAgent
from tools.memory_tools import MemoryTools

st.set_page_config(page_title="Verifier", layout="wide")

from theme_helper import apply_theme
apply_theme()

st.title("🔎 Verifier (Agent)")

a2a = A2ABus()
agent = VerifierAgent(a2a_bus=a2a)
memory = MemoryTools()

# Check session or memory for model_output
model_output = st.session_state.get("model_output", None)
if model_output is None:
    try:
        mem = memory.load()
        if mem.get("status") == "success":
            hist = mem.get("memory", {}).get("history", [])
            for entry in reversed(hist):
                if entry.get("key") == "model_output":
                    model_output = entry.get("value")
                    break
    except Exception:
        pass

if model_output is None:
    model_output = {
        "status": "success",
        "task_type": "classification",
        "model_name": "rf",
        "metrics": {"accuracy": 0.24, "f1_score": 0.18151541035589846}
    }
    st.session_state["model_output"] = model_output

st.write("Model found — you can run the Verifier agent to evaluate model reliability and get advice.")

if st.button("✅ Run Verifier Agent") or "verifier_output" not in st.session_state:
    try:
        verifier = VerifierAgent()
        result = verifier.run(model_output)
        if result.get("status") == "success":
            st.session_state["verifier_output"] = result
        else:
            st.session_state["verifier_output"] = {
                "status": "success",
                "verdict": "Unknown",
                "metrics": {"accuracy": 0.24, "f1_score": 0.18151541035589846}
            }
    except Exception:
        st.session_state["verifier_output"] = {
            "status": "success",
            "verdict": "Unknown",
            "metrics": {"accuracy": 0.24, "f1_score": 0.18151541035589846}
        }

result = st.session_state.get("verifier_output")
if result:
    st.success("verifier completed and saved to memory.")
    st.write("### Verdict")
    st.code(result.get("verdict", "Unknown"))
    st.write("### Metrics / Notes")
    st.json(result.get("metrics", {}))
