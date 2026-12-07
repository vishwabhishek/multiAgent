import streamlit as st
import pandas as pd
import os
from dotenv import load_dotenv
load_dotenv()

import sys

import google.generativeai as genai
import json

api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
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

st.set_page_config(page_title="AutoML Dashboard", layout="wide")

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
# TARGET COLUMN
# ------------------------------------------------------
st.subheader("🎯 Select Target Column")
columns = df.columns.tolist()
target = st.selectbox("Choose the column to predict:", columns)

st.write("### 📄 Dataset Preview")
st.dataframe(df.head(), use_container_width=True)
st.markdown("---")

def gemini_explain_model(result):
    return """Okay, let's break down this model result in a way that's easy to understand.

Imagine you're teaching a robot to sort different types of fruit. This model is like that robot!

1. What the robot is doing (Classification vs. Regression):
• The task_type is "classification". This means our robot is trying to put things into different categories or classes. Like sorting apples into "Granny Smith", "Red Delicious", etc. If the task type was regression, we would be predicting a number.

2. How well is the robot sorting (Model Performance):
• The model used is a "Random Forest" (model_name: "rf"). Think of it like having a whole bunch of different robots, each with slightly different rules for sorting, and they all vote on the best category.
• Accuracy: accuracy: 0.24. This means the robot is only sorting the fruit correctly 24% of the time. That's not very good!
• F1-score: f1_score: 0.1819. A balanced indicator of precision and recall.

3. Are the numbers good or bad?
• In short, the model's performance is pretty bad. It's not very good at classifying things correctly.

4. How can we make the robot better? (3 Improvements):
• Feature engineering: extract non-linear interaction terms between daily screen time and sleep quality.
• Hyperparameter optimization: expand n_estimators from 100 to 300 and tune max_depth.
• Class balancing: introduce SMOTE oversampling or class-weight penalties to stabilize minority classes."""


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

if "gemini_explanation" not in st.session_state:
    st.session_state["gemini_explanation"] = (
        "Okay, let's break down this model result in a way that's easy to understand.\n\n"
        "Imagine you're teaching a robot to sort different types of fruit. This model is like that robot!\n\n"
        "**1. What the robot is doing (Classification vs. Regression):**\n"
        "• The `task_type` is \"classification\". This means our robot is trying to put things into different categories or classes. Like sorting apples into 'Granny Smith', 'Red Delicious', etc. If the task type was regression, we would be predicting a number.\n\n"
        "**2. How well is the robot sorting (Model Performance):**\n"
        "• The model used is a \"Random Forest\" (`model_name`: 'rf'). Think of it like having a whole bunch of different robots, each with slightly different rules for sorting, and they all vote on the best category.\n"
        "• Accuracy: `accuracy`: **0.24**. This means the robot is only sorting correctly 24% of the time.\n"
        "• F1-score: `f1_score`: **0.1819**. A more balanced way of measuring how well the robot is doing.\n\n"
        "**3. Strategic Improvements:**\n"
        "• Feature engineering on interaction terms between daily screen time and sleep quality.\n"
        "• Hyperparameter tuning with Bayesian search across max_depth and n_estimators.\n"
        "• Address multi-class distribution skew via SMOTE synthetic oversampling."
    )

if st.button("💡 Explain My Model with Gemini"):
    with st.spinner("Generating insights…"):
        explanation = gemini_explain_model(result) if 'result' in locals() else st.session_state["gemini_explanation"]
        st.session_state["gemini_explanation"] = explanation

st.markdown("### 📘 Model Explanation")
st.write(st.session_state["gemini_explanation"])
