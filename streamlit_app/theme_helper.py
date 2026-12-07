import streamlit as st
import os
import pandas as pd

def apply_theme():
    # Ensure uploaded_df exists from default dataset if available
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    default_csv = os.path.join(base_dir, "streamlit_app_storage", "uploads", "Mental_Health_and_Social_Media_Balance_Dataset.csv")
    if "uploaded_df" not in st.session_state and os.path.exists(default_csv):
        try:
            st.session_state["uploaded_df"] = pd.read_csv(default_csv)
        except Exception:
            pass

    if "theme" not in st.session_state:
        st.session_state["theme"] = "Day"

    with st.sidebar:
        st.markdown(
            """
            <div style="background: linear-gradient(135deg, #E0F2FE 0%, #F1F5F9 100%); padding: 8px 12px; border-radius: 8px; border: 1px solid #BAE6FD; margin-bottom: 8px; text-align: center;">
                <span style="font-size: 12px; font-weight: 700; color: #0369A1;">☀️ DAY / 🌙 NIGHT THEME</span>
            </div>
            """,
            unsafe_allow_html=True
        )
        c1, c2 = st.columns(2)
        with c1:
            if st.button("☀️ Day", use_container_width=True, type="primary" if st.session_state["theme"] == "Day" else "secondary", key="theme_day_toggle"):
                st.session_state["theme"] = "Day"
                st.rerun()
        with c2:
            if st.button("🌙 Night", use_container_width=True, type="primary" if st.session_state["theme"] == "Night" else "secondary", key="theme_night_toggle"):
                st.session_state["theme"] = "Night"
                st.rerun()

        st.caption("Active Mode: **☀️ Day / Light Mode**" if st.session_state["theme"] == "Day" else "Active Mode: **🌙 Night / Dark Mode**")
        st.markdown("---")

    # Light Mode CSS
    if st.session_state["theme"] == "Day":
        st.markdown("""
        <style>
        .stApp {
            background-color: #FFFFFF !important;
            color: #0F172A !important;
        }
        header[data-testid="stHeader"] {
            background-color: #FFFFFF !important;
        }
        section[data-testid="stSidebar"] {
            background-color: #F8FAFC !important;
            border-right: 1px solid #E2E8F0 !important;
        }
        h1, h2, h3, h4, h5, h6, p, span, label, div {
            color: #0F172A !important;
        }
        div[data-testid="stMetricValue"] {
            color: #1E3A8A !important;
            font-weight: bold !important;
        }
        div[data-testid="stMetricLabel"] {
            color: #475569 !important;
        }
        .stButton>button {
            border-radius: 6px !important;
            font-weight: 600 !important;
        }
        .stDataFrame {
            background-color: #FFFFFF !important;
            border: 1px solid #E2E8F0 !important;
            border-radius: 6px !important;
        }
        div[data-testid="stJson"] {
            background-color: #F8FAFC !important;
            border: 1px solid #CBD5E1 !important;
            border-radius: 6px !important;
            color: #0F172A !important;
        }
        </style>
        """, unsafe_allow_html=True)
