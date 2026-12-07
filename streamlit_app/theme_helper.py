import base64
import os
import pandas as pd
import streamlit as st


def _load_svg_data_uri(svg_path: str) -> str | None:
    """Read an SVG file and encode it as a base64 data URI."""
    if not os.path.exists(svg_path):
        return None
    with open(svg_path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode("ascii")
    return f"data:image/svg+xml;base64,{encoded}"


def render_brand_logo(max_width_px: int = 440) -> None:
    """Render a responsive, theme-aware SVG brand logo."""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    is_night = st.session_state.get("theme", "Day") == "Night"
    svg_name = "logo-dark.svg" if is_night else "logo.svg"
    svg_path = os.path.join(base_dir, "streamlit_app", "assets", svg_name)
    data_uri = _load_svg_data_uri(svg_path)

    if data_uri:
        st.markdown(
            f"""
            <div class="brand-logo-wrap">
              <img
                src="{data_uri}"
                alt="Autonomous Multi-Agent AutoML Data Analyst"
                class="brand-logo-img"
                style="width: min({max_width_px}px, 100%);"
              />
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.title("Autonomous Multi-Agent AutoML Data Analyst")


def apply_theme() -> None:
    """Initialize dataset fallback, circular Day/Night toggle, and theme CSS."""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    default_csv = os.path.join(
        base_dir,
        "streamlit_app_storage",
        "uploads",
        "Mental_Health_and_Social_Media_Balance_Dataset.csv",
    )
    if "uploaded_df" not in st.session_state and os.path.exists(default_csv):
        try:
            st.session_state["uploaded_df"] = pd.read_csv(default_csv)
            st.session_state.setdefault(
                "uploaded_filename",
                "Mental_Health_and_Social_Media_Balance_Dataset.csv",
            )
        except Exception:
            pass

    if "theme" not in st.session_state:
        st.session_state["theme"] = "Day"

    is_night = st.session_state["theme"] == "Night"

    with st.sidebar:
        col_btn, col_lbl = st.columns([1, 3], vertical_alignment="center")
        with col_btn:
            icon = "☀️" if is_night else "🌙"
            tooltip = (
                "Switch to Light / Day Mode"
                if is_night
                else "Switch to Dark / Night Mode"
            )
            if st.button(icon, key="theme_circle_toggle", help=tooltip):
                st.session_state["theme"] = "Day" if is_night else "Night"
                st.rerun()
        with col_lbl:
            mode_title = "Night Mode" if is_night else "Day Mode"
            mode_sub = "Dark theme active" if is_night else "Light theme active"
            st.markdown(
                f"""
                <div class="theme-status-copy">
                  <strong>{mode_title}</strong><br/>
                  <span>{mode_sub}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
        st.markdown("---")

    scheme = "dark" if is_night else "light"

    # High-contrast semantic tokens meeting WCAG AA (>=4.5:1 text, >=3:1 boundaries)
    if is_night:
        tokens = {
            "--bg-app": "#0B1120",
            "--bg-sidebar": "#111827",
            "--bg-surface": "#1E293B",
            "--bg-elevated": "#273549",
            "--bg-nav-active": "#1E3A8A",
            "--text-primary": "#F8FAFC",
            "--text-secondary": "#CBD5E1",
            "--text-muted": "#94A3B8",
            "--border-subtle": "#334155",
            "--border-strong": "#475569",
            "--accent-primary": "#3B82F6",
            "--accent-primary-hover": "#2563EB",
            "--accent-on-primary": "#FFFFFF",
            "--accent-focus": "#38BDF8",
            "--metric-value": "#60A5FA",
            "--toggle-bg": "#1E293B",
            "--toggle-border": "#60A5FA",
            "--toggle-hover": "#334155",
            "--scrollbar-track": "#0F172A",
            "--scrollbar-thumb": "#475569",
        }
    else:
        tokens = {
            "--bg-app": "#FFFFFF",
            "--bg-sidebar": "#F8FAFC",
            "--bg-surface": "#F8FAFC",
            "--bg-elevated": "#FFFFFF",
            "--bg-nav-active": "#DBEAFE",
            "--text-primary": "#0F172A",
            "--text-secondary": "#334155",
            "--text-muted": "#475569",
            "--border-subtle": "#E2E8F0",
            "--border-strong": "#94A3B8",
            "--accent-primary": "#2563EB",
            "--accent-primary-hover": "#1D4ED8",
            "--accent-on-primary": "#FFFFFF",
            "--accent-focus": "#1D4ED8",
            "--metric-value": "#1E3A8A",
            "--toggle-bg": "#FFFFFF",
            "--toggle-border": "#94A3B8",
            "--toggle-hover": "#EFF6FF",
            "--scrollbar-track": "#F1F5F9",
            "--scrollbar-thumb": "#94A3B8",
        }

    token_css = "\n".join(f"  {k}: {v};" for k, v in tokens.items())

    st.markdown(
        f"""
        <style>
        :root {{
          color-scheme: {scheme};
          accent-color: var(--accent-primary);
          scrollbar-color: var(--scrollbar-thumb) var(--scrollbar-track);
        {token_css}
        }}

        html, body, .stApp {{
          color-scheme: {scheme};
          background-color: var(--bg-app) !important;
          color: var(--text-primary) !important;
          line-height: 1.5;
          overflow-wrap: break-word;
        }}

        header[data-testid="stHeader"] {{
          background-color: var(--bg-app) !important;
          color: var(--text-primary) !important;
          border-bottom: 1px solid var(--border-subtle);
        }}

        header[data-testid="stHeader"] button,
        header[data-testid="stHeader"] a,
        header[data-testid="stHeader"] svg {{
          color: var(--text-primary) !important;
          fill: currentColor;
        }}

        section[data-testid="stSidebar"] {{
          background-color: var(--bg-sidebar) !important;
          border-right: 1px solid var(--border-subtle) !important;
          color: var(--text-primary) !important;
        }}

        [data-testid="stSidebarNav"] a {{
          border-radius: 8px;
          color: var(--text-primary) !important;
        }}

        [data-testid="stSidebarNav"] a[aria-current="page"] {{
          background-color: var(--bg-nav-active) !important;
          font-weight: 600;
        }}

        [data-testid="stSidebarNav"] span,
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] small {{
          color: var(--text-primary) !important;
        }}

        /* Responsive brand logo */
        .brand-logo-wrap {{
          padding-block: 0.25rem 0.75rem;
          max-inline-size: 100%;
        }}
        .brand-logo-img {{
          display: block;
          height: auto;
          aspect-ratio: 4 / 1;
          max-inline-size: 100%;
          object-fit: contain;
        }}

        /* Typography & readable line lengths */
        .stApp h1 {{
          font-size: clamp(1.5rem, 1.2rem + 1.4vw, 2.25rem);
          line-height: 1.2;
          text-wrap: balance;
          color: var(--text-primary) !important;
        }}
        .stApp h2, .stApp h3, .stApp h4 {{
          text-wrap: balance;
          line-height: 1.3;
          color: var(--text-primary) !important;
        }}
        .stMarkdown p, .stMarkdown li {{
          color: var(--text-primary);
          text-wrap: pretty;
          max-inline-size: 75ch;
          line-height: 1.6;
        }}
        .stCaption, [data-testid="stCaptionContainer"] {{
          color: var(--text-muted) !important;
        }}

        /* Circular Day/Night toggle button */
        .st-key-theme_circle_toggle {{
          display: flex;
          justify-content: flex-start;
        }}
        .st-key-theme_circle_toggle button {{
          inline-size: 44px !important;
          block-size: 44px !important;
          min-inline-size: 44px !important;
          min-block-size: 44px !important;
          border-radius: 9999px !important;
          padding: 0 !important;
          display: inline-flex !important;
          align-items: center !important;
          justify-content: center !important;
          font-size: 1.25rem !important;
          line-height: 1 !important;
          background-color: var(--toggle-bg) !important;
          color: var(--text-primary) !important;
          border: 1.5px solid var(--toggle-border) !important;
          box-shadow: 0 2px 6px rgba(15, 23, 42, 0.14) !important;
        }}
        .st-key-theme_circle_toggle button:hover {{
          background-color: var(--toggle-hover) !important;
          border-color: var(--accent-primary) !important;
        }}
        @media (prefers-reduced-motion: no-preference) {{
          .st-key-theme_circle_toggle button {{
            transition: transform 0.15s ease, background-color 0.2s ease, border-color 0.2s ease;
          }}
          .st-key-theme_circle_toggle button:hover {{
            transform: scale(1.06);
          }}
        }}

        .theme-status-copy {{
          line-height: 1.25;
        }}
        .theme-status-copy strong {{
          font-size: 0.9rem;
          color: var(--text-primary);
        }}
        .theme-status-copy span {{
          font-size: 0.78rem;
          color: var(--text-muted);
        }}

        /* Standard buttons & download buttons */
        .stButton > button,
        .stDownloadButton > button,
        section[data-testid="stFileUploaderDropzone"] button,
        [data-testid="stFileUploaderDropzone"] button,
        button[data-testid="stBaseButton-secondary"] {{
          border-radius: 8px !important;
          font-weight: 600 !important;
          min-block-size: 40px;
          border: 1px solid var(--border-strong) !important;
          background-color: var(--bg-elevated) !important;
          color: var(--text-primary) !important;
        }}
        .stButton > button *,
        .stDownloadButton > button *,
        section[data-testid="stFileUploaderDropzone"] button *,
        [data-testid="stFileUploaderDropzone"] button *,
        button[data-testid="stBaseButton-secondary"] * {{
          color: var(--text-primary) !important;
        }}
        .stButton > button:hover,
        .stDownloadButton > button:hover,
        [data-testid="stFileUploaderDropzone"] button:hover {{
          border-color: var(--accent-primary) !important;
          color: var(--accent-primary) !important;
        }}
        .stButton > button[kind="primary"],
        .stButton > button[kind="primary"] * {{
          background-color: var(--accent-primary) !important;
          color: var(--accent-on-primary) !important;
          border-color: var(--accent-primary) !important;
        }}
        .stButton > button[kind="primary"]:hover {{
          background-color: var(--accent-primary-hover) !important;
          color: var(--accent-on-primary) !important;
        }}

        /* Keep circular Day/Night toggle perfectly round after base button rules */
        .st-key-theme_circle_toggle button,
        .st-key-theme_circle_toggle button[data-testid="stBaseButton-secondary"] {{
          inline-size: 44px !important;
          block-size: 44px !important;
          min-inline-size: 44px !important;
          min-block-size: 44px !important;
          border-radius: 9999px !important;
          padding: 0 !important;
          background-color: var(--toggle-bg) !important;
          border: 1.5px solid var(--toggle-border) !important;
        }}

        /* Accessible focus ring */
        :where(button, a, input, select, textarea, [tabindex]):focus-visible {{
          outline: 3px solid var(--accent-focus) !important;
          outline-offset: 2px !important;
        }}

        /* Metrics */
        div[data-testid="stMetricValue"] {{
          color: var(--metric-value) !important;
          font-weight: 700 !important;
        }}
        div[data-testid="stMetricLabel"] {{
          color: var(--text-muted) !important;
        }}

        /* Form controls, file uploader, inputs, select dropdown popovers */
        [data-testid="stWidgetLabel"] p,
        [data-testid="stWidgetLabel"] label {{
          color: var(--text-primary) !important;
        }}
        input, textarea,
        [data-baseweb="input"] > div,
        [data-baseweb="textarea"] > div,
        [data-baseweb="select"] > div {{
          background-color: var(--bg-surface) !important;
          color: var(--text-primary) !important;
          border-color: var(--border-strong) !important;
        }}
        [data-baseweb="popover"],
        [data-baseweb="menu"],
        ul[role="listbox"] {{
          background-color: var(--bg-surface) !important;
          color: var(--text-primary) !important;
          border: 1px solid var(--border-strong) !important;
        }}
        li[role="option"] {{
          background-color: var(--bg-surface) !important;
          color: var(--text-primary) !important;
        }}
        li[role="option"]:hover,
        li[role="option"][aria-selected="true"] {{
          background-color: var(--bg-nav-active) !important;
          color: var(--text-primary) !important;
        }}
        [data-testid="stFileUploaderDropzone"] {{
          background-color: var(--bg-surface) !important;
          color: var(--text-primary) !important;
          border: 1px dashed var(--border-strong) !important;
          border-radius: 10px !important;
        }}
        [data-testid="stFileUploaderDropzone"] small,
        [data-testid="stFileUploaderDropzone"] span {{
          color: var(--text-secondary) !important;
        }}

        /* Alerts (ensure readable contrast in both Light and Dark mode) */
        div[data-testid="stAlert"] {{
          background-color: var(--bg-surface) !important;
          color: var(--text-primary) !important;
          border: 1px solid var(--border-strong) !important;
          border-radius: 8px !important;
        }}
        div[data-testid="stAlert"] p,
        div[data-testid="stAlert"] span {{
          color: var(--text-primary) !important;
        }}

        /* Tables, DataFrames, JSON, Code */
        .stDataFrame {{
          border: 1px solid var(--border-subtle) !important;
          border-radius: 8px !important;
          max-inline-size: 100%;
          {"filter: invert(0.91) hue-rotate(180deg);" if is_night else ""}
        }}
        div[data-testid="stTable"] {{
          background-color: var(--bg-elevated) !important;
          color: var(--text-primary) !important;
          border: 1px solid var(--border-subtle) !important;
          border-radius: 8px !important;
          max-inline-size: 100%;
          overflow-x: auto;
        }}
        div[data-testid="stTable"] th,
        div[data-testid="stTable"] td {{
          color: var(--text-primary) !important;
          border-color: var(--border-subtle) !important;
        }}
        div[data-testid="stJson"] {{
          background-color: {"#FFFFFF" if is_night else "var(--bg-surface)"} !important;
          border: 1px solid {"#CBD5E1" if is_night else "var(--border-subtle)"} !important;
          border-radius: 8px !important;
          padding: 0.5rem;
          {"filter: invert(0.91) hue-rotate(180deg);" if is_night else "color: var(--text-primary) !important;"}
        }}
        pre, code {{
          background-color: var(--bg-surface) !important;
          color: var(--text-primary) !important;
          border-color: var(--border-subtle) !important;
        }}
        hr {{
          border-color: var(--border-subtle) !important;
        }}

        /* Responsive adjustments for mobile viewports */
        @media (max-width: 768px) {{
          .block-container {{
            padding-inline: 1rem !important;
            padding-block-start: 2.5rem !important;
          }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
