import streamlit as st
import pandas as pd
import os
from dotenv import load_dotenv
load_dotenv()

import sys

import google.generativeai as genai
import json

def _get_api_key():
    key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not key:
        try:
            key = st.secrets.get("GEMINI_API_KEY") or st.secrets.get("GOOGLE_API_KEY")
        except Exception:
            key = None
    return key


api_key = _get_api_key()
if api_key:
    genai.configure(api_key=api_key)


# Allow imports
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC_DIR = os.path.join(BASE_DIR, "src")
sys.path.append(SRC_DIR)
sys.path.append(os.path.join(BASE_DIR, "streamlit_app"))

from core.a2a_bus import A2ABus
from agents.model_agent import ModelAgent
from tools.model_tools import ModelTools

st.set_page_config(page_title="AutoML Dashboard", layout="wide", initial_sidebar_state="auto")

from theme_helper import apply_theme
apply_theme()

st.title("🤖 AutoML Dashboard")

# ------------------------------------------------------
# INIT GLOBAL A2A BUS + MODEL AGENT
# ------------------------------------------------------
a2a = A2ABus()
model_agent = ModelAgent(a2a_bus=a2a)

# ------------------------------------------------------
# ENSURE DATA EXISTS
# ------------------------------------------------------
if "uploaded_df" not in st.session_state:
    st.warning("⚠️ Please upload a dataset first from the Home page.")
    st.stop()

df = st.session_state["uploaded_df"]

# ------------------------------------------------------
# TARGET COLUMN (skip ID-like columns for default)
# ------------------------------------------------------
st.subheader("🎯 Select Target Column")
columns = df.columns.tolist()
non_id_indices = [
    i for i, c in enumerate(columns)
    if not c.lower().endswith("id") and c.lower() != "id"
]
default_idx = non_id_indices[-1] if non_id_indices else max(0, len(columns) - 1)
target = st.selectbox("Choose the column to predict:", columns, index=default_idx)

st.write("### 📄 Dataset Preview")
st.dataframe(df.head(), use_container_width=True, hide_index=True)
st.markdown("---")


def gemini_explain_model(result):
    key = _get_api_key()
    if key:
        try:
            genai.configure(api_key=key, transport="rest")
            model = genai.GenerativeModel("gemini-3.8-flash")
            prompt = f"""
            You are an ML expert. Explain this model result simply and clearly.

            MODEL OUTPUT JSON:
            {json.dumps(result, indent=2)}

            Explain:
            1. What task type is this (classification or regression)
            2. How good is the model performance?
            3. Are the metrics (accuracy/MSE/F1/R2) strong or weak?
            4. Give 3 concrete improvements the user can try
            5. Keep it clear and concise for a beginner
            """
            resp = model.generate_content(prompt, request_options={"timeout": 12})
            if getattr(resp, "text", None):
                return resp.text
        except Exception:
            pass

    task_type = result.get("task_type", "unknown")
    model_name = result.get("model_name", "unknown")
    metrics = result.get("metrics", {})

    if task_type == "classification":
        acc = metrics.get("accuracy")
        f1 = metrics.get("f1_score", metrics.get("f1"))
        perf = (
            "Strong" if (acc or 0) >= 0.75
            else "Moderate — room to improve" if (acc or 0) >= 0.45
            else "Weak — needs feature/target tuning"
        )
        metric_summary = (
            f"- **Accuracy:** `{acc:.3f}` | **Weighted F1:** `{f1:.3f}`\n"
            if acc is not None and f1 is not None
            else f"- **Metrics:** `{json.dumps(metrics)}`\n"
        )
    else:
        r2 = metrics.get("r2")
        mse = metrics.get("mse")
        perf = (
            "Strong" if (r2 or 0) >= 0.7
            else "Moderate — room to improve" if (r2 or 0) >= 0.4
            else "Weak — consider non-linear features or tuning"
        )
        metric_summary = (
            f"- **R² Score:** `{r2:.3f}` | **MSE:** `{mse:.3f}`\n"
            if r2 is not None and mse is not None
            else f"- **Metrics:** `{json.dumps(metrics)}`\n"
        )

    return (
        f"**1. Task & Model:** `{task_type}` pipeline using `{model_name}`.\n\n"
        f"**2. Performance Assessment:** {perf}\n"
        f"{metric_summary}\n"
        "**3. Recommended Next Steps:**\n"
        "- Engineer domain interaction features or normalize skewed numeric columns.\n"
        "- Tune model hyperparameters (`n_estimators`, `max_depth`, regularization `C`/`alpha`).\n"
        "- Check class balance / outliers in the target column if accuracy or R² is low."
    )


# ======================================================
# 🔥 BUTTON 1 — NORMAL TRAINING (ModelTools)
# ======================================================
if st.button("🚀 Train Model (Direct)", key="manual_train_btn"):
    st.info("⏳ Training model… please wait.")

    model_tool = ModelTools()
    result = model_tool.train(df, target)

    if result["status"] == "error":
        st.error(f"❌ Error: {result['error']}")
        st.stop()

    st.session_state["model_output"] = result
    st.success("🎉 Model trained successfully!")
    
    # DISPLAY RESULTS
    st.write("### 🔍 Task Type")
    st.code(result["task_type"])

    st.write("### 📂 Model Saved At")
    st.code(result["model_path"])

    st.write("### 📊 Metrics")
    st.json(result["metrics"])

    if "sample_predictions" in result:
        st.subheader("🔮 Sample Predictions")
        st.json(result["sample_predictions"])


# ======================================================
# 🔥 BUTTON 2 — A2A TRIGGERED TRAINING (ModelAgent)
# ======================================================
if st.button("🤖 Train Model via Agent (A2A)", key="agent_train_btn"):
    st.info("⏳ Agent running… please wait.")

    result = model_agent.run(df, target)
    st.session_state["model_output"] = result

    if result["status"] == "error":
        st.error(result["error"])
    else:
        st.success("🤖 ModelAgent finished training!")
        st.json(result)


# ======================================================
# 🔄 A2A Auto Trigger (EDA → Model)
# ======================================================
st.markdown("---")
st.subheader("🔄 Agent Chain Trigger Status")

auto_res = model_agent.poll_messages_and_run(df)

if auto_res:
    st.success("🚀 Auto-triggered model training completed!")
    st.json(auto_res)


# ======================================================
# IF MODEL EXISTS — SHOW SUMMARY
# ======================================================
st.markdown("---")
if "model_output" in st.session_state:

    result = st.session_state["model_output"]
    if isinstance(result, dict) and result.get("status") == "success":
        st.subheader("📊 Current Model Summary")

        metrics = result.get("metrics", {})

        st.write("### 🔍 Task Type")
        st.code(result.get("task_type", "Unknown"))

        # Classification
        if result.get("task_type") == "classification":
            acc = metrics.get("accuracy")
            f1 = metrics.get("f1") if "f1" in metrics else metrics.get("f1_score")

            col1, col2 = st.columns(2)
            col1.metric("Accuracy", round(acc, 3) if acc is not None else "N/A")
            col2.metric("F1 Score", round(f1, 3) if f1 is not None else "N/A")

        # Regression
        else:
            mse = metrics.get("mse")
            r2 = metrics.get("r2")

            col1, col2 = st.columns(2)
            col1.metric("MSE", round(mse, 3) if mse is not None else "N/A")
            col2.metric("R² Score", round(r2, 3) if r2 is not None else "N/A")

        st.json(metrics)
    elif isinstance(result, dict) and result.get("status") == "error":
        st.error(f"❌ Previous model training error: {result.get('error')}")

# ---------------------------------------------------------
# GEMINI INSIGHTS: Explain model results
# ---------------------------------------------------------
st.markdown("---")
st.subheader("✨ Gemini Insights (AutoML Explanation)")

if st.button("💡 Explain My Model with Gemini"):
    current_model = st.session_state.get("model_output")
    if isinstance(current_model, dict) and current_model.get("status") == "success":
        with st.spinner("Generating insights…"):
            st.session_state["gemini_explanation"] = gemini_explain_model(current_model)
    else:
        st.warning("Please train a model first before generating an explanation.")

if st.session_state.get("gemini_explanation"):
    st.markdown("### 📘 Model Explanation")
    st.write(st.session_state["gemini_explanation"])
else:
    st.info("Train a model and click **Explain My Model with Gemini** to generate an interpretation.")
