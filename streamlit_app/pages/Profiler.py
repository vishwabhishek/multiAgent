import streamlit as st
import pandas as pd
import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC_DIR = os.path.join(BASE_DIR, "src")
sys.path.append(SRC_DIR)
sys.path.append(os.path.join(BASE_DIR, "streamlit_app"))

from agents.profiler_agent import ProfilerAgent
from core.a2a_bus import A2ABus

st.set_page_config(page_title="Profiler Agent", layout="wide", initial_sidebar_state="auto")

from theme_helper import apply_theme
apply_theme()

st.title("🧪 Profiler Agent")

# Load dataset
if "uploaded_df" not in st.session_state:
    st.warning("Upload a dataset first.")
    st.stop()

df = st.session_state["uploaded_df"]

# Load global bus
a2a = A2ABus()

btn_clicked = st.button("Run Profiler")
if btn_clicked or "profiler_output" not in st.session_state:
    profiler = ProfilerAgent(a2a_bus=a2a)
    result = profiler.run(df)
    st.session_state["profiler_output"] = result

result = st.session_state.get("profiler_output")
if result:
    if result.get("status") == "error":
        st.error(result.get("error"))
    else:
        st.success("Profile completed!")
        st.json(result)
