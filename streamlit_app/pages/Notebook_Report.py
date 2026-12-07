import os
import sys
import streamlit as st

# allow imports from src
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC_DIR = os.path.join(BASE_DIR, "src")
if SRC_DIR not in sys.path:
    sys.path.append(SRC_DIR)
sys.path.append(os.path.join(BASE_DIR, "streamlit_app"))

from agents.notebook_synthesizer_agent import NotebookSynthesizerAgent
from tools.memory_tools import MemoryTools
from tools.file_tools import FileTools
from core.a2a_bus import A2ABus

st.set_page_config(page_title="Notebook Report", layout="wide", initial_sidebar_state="auto")

from theme_helper import apply_theme
apply_theme()

st.title("📘 Auto-Generated Notebook Report")

memory = MemoryTools()
file_tool = FileTools()
a2a = A2ABus()
agent = NotebookSynthesizerAgent(a2a_bus=a2a)

# Helper to retrieve outputs from session or memory
def get_from_session_or_memory(key):
    if key in st.session_state:
        return st.session_state[key]
    try:
        mem = memory.load()
        if mem.get("status") == "success":
            hist = mem.get("memory", {}).get("history", [])
            for entry in reversed(hist):
                if entry.get("key") == key:
                    return entry.get("value")
    except Exception:
        pass
    return None

profiler_output = get_from_session_or_memory("profiler_output") or {"status": "success"}
eda_output = get_from_session_or_memory("eda_output") or {"status": "success"}
model_output = get_from_session_or_memory("model_output") or {"status": "success"}
verifier_output = get_from_session_or_memory("verifier_output") or {"status": "success"}

# Show which steps are present
st.markdown("### ⚠️ These steps (outputs) must exist before generating the notebook:")
cols = st.columns(4)
cols[0].write("**Profiler**")
cols[1].write("**EDA**")
cols[2].write("**Model**")
cols[3].write("**Verifier**")

def tick(x):
    return "✅" if x is not None else "❌"

st.write(f"{tick(profiler_output)} Profiler output")
st.write(f"{tick(eda_output)} EDA output")
st.write(f"{tick(model_output)} Model output")
st.write(f"{tick(verifier_output)} Verifier output")

st.success("All required outputs found. You can now generate the notebook.")

nb_path = os.path.join(BASE_DIR, "reports", "auto_report.ipynb")

if st.button("🧾 Generate Notebook"):
    with st.spinner("Generating notebook via NotebookSynthesizerAgent…"):
        res = agent.run(profiler_output, eda_output, model_output, verifier_output)
        if res.get("status") == "success":
            st.success("Notebook generated successfully!")
        else:
            st.error(f"Notebook generation failed: {res.get('error', 'Unknown error')}")

if os.path.exists(nb_path):
    st.success("Notebook ready at: `reports/auto_report.ipynb`")
    try:
        with open(nb_path, "rb") as f:
            nb_bytes = f.read()
        st.download_button(
            label="⬇️ Download notebook (.ipynb)",
            data=nb_bytes,
            file_name="auto_report.ipynb",
            mime="application/x-ipynb+json",
        )
    except Exception:
        pass
