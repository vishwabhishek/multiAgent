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

st.set_page_config(
    page_title="Verifier",
    layout="wide",
    initial_sidebar_state="auto",
)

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
    st.warning("⚠️ No trained model found. Please train a model on the AutoML page first.")
    st.stop()

st.write("Model found — run the Verifier agent to evaluate model reliability and get quality feedback.")

if st.button("✅ Run Verifier Agent") or "verifier_output" not in st.session_state:
    try:
        result = agent.run(model_output)
        if isinstance(result, dict) and result.get("status") == "success":
            st.session_state["verifier_output"] = result
        else:
            st.error(f"Verifier failed: {result.get('error', 'Unknown error')}")
    except Exception as e:
        st.error(f"Verifier failed: {e}")

result = st.session_state.get("verifier_output")
if result and result.get("status") == "success":
    st.success("Verifier completed and saved to memory.")
    verdict = result.get("quality") or result.get("verdict") or "Unknown"
    verdict_badge = {
        "Good": "🟢 Good",
        "Acceptable": "🟡 Acceptable",
        "Weak": "🟠 Weak",
        "Unreliable": "🔴 Unreliable",
    }.get(verdict, f"⚪ {verdict}")

    st.write("### Verdict")
    st.markdown(f"**{verdict_badge}**")
    st.write("### Metrics & Notes")
    st.json({
        "metrics": result.get("metrics", {}),
        "notes": result.get("notes", []),
    })
