import streamlit as st
import os
import sys
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(BASE_DIR, "src")
sys.path.append(SRC_DIR)
sys.path.append(os.path.join(BASE_DIR, "streamlit_app"))

favicon_path = os.path.join(BASE_DIR, "streamlit_app", "assets", "favicon.png")
st.set_page_config(
    page_title="Multi-Agent AutoML Data Analyst",
    page_icon=favicon_path if os.path.exists(favicon_path) else "🤖",
    layout="wide",
    initial_sidebar_state="auto",
)

import importlib
import theme_helper
importlib.reload(theme_helper)
from theme_helper import apply_theme
apply_theme()

from tools.file_tools import FileTools
from tools.dataset_tools import DatasetTools
from tools.memory_tools import MemoryTools

is_night = st.session_state.get("theme", "Day") == "Night"
logo_file = "logo-white.png" if is_night and os.path.exists(os.path.join(BASE_DIR, "streamlit_app", "assets", "logo-white.png")) else "logo.png"
logo_path = os.path.join(BASE_DIR, "streamlit_app", "assets", logo_file)
if os.path.exists(logo_path):
    st.image(logo_path, width=480)
else:
    st.title("🤖 Multi-Agent Data Analyst")


# --------------------------------------------------------
# FILE UPLOADER
# --------------------------------------------------------
st.header("📤 Upload Dataset")

uploaded = st.file_uploader("Upload CSV file", type=["csv"])

if uploaded:
    df = pd.read_csv(uploaded)
    st.session_state["uploaded_df"] = df
    st.session_state["uploaded_filename"] = uploaded.name
    st.success(f"File uploaded successfully! ({uploaded.name})")
    st.dataframe(df.head(10), use_container_width=True, hide_index=True)

    # Save to memory using MCP
    MemoryTools().save("file_uploaded", {"rows": len(df), "cols": list(df.columns)})
elif "uploaded_df" in st.session_state:
    df = st.session_state["uploaded_df"]
    fname = st.session_state.get("uploaded_filename", "Sample Dataset")
    st.info(f"Active dataset: **{fname}** ({df.shape[0]} rows × {df.shape[1]} columns)")
    st.dataframe(df.head(10), use_container_width=True, hide_index=True)



# --------------------------------------------------------
# MCP TOOL BUTTONS
# --------------------------------------------------------
st.header("🛠 MCP Tools Panel")

col1, col2, col3 = st.columns(3)

# ------------------- FILE TOOLS -------------------
with col1:
    st.subheader("📁 FileTools")

    if st.button("List files in current folder"):
        ft = FileTools()
        st.write(ft.list("."))

    if st.button("Write test.txt"):
        ft = FileTools()
        st.write(ft.write("test.txt", "Hello from MCP!"))

    if st.button("Read test.txt"):
        ft = FileTools()
        st.write(ft.read("test.txt"))


# ------------------- DATASET TOOLS -------------------
with col2:
    st.subheader("📊 DatasetTools")

    dt = DatasetTools()

    if st.button("Show dataset shape"):
        df = st.session_state.get("uploaded_df")
        if df is not None:
            st.write(dt.get_shape(df))

    if st.button("Show dataset columns"):
        df = st.session_state.get("uploaded_df")
        if df is not None:
            st.json(dt.get_columns(df))


# ------------------- MEMORY TOOLS -------------------
with col3:
    st.subheader("🧠 MemoryTools")

    mem = MemoryTools()

    if st.button("Show stored memory"):
        st.json(mem.load_all())
