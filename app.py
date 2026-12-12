import hashlib
import io
import json

import pandas as pd
import streamlit as st
from agent import process_claims


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------
st.set_page_config(
    page_title="Warranty Fraud Detector",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# --------------------------------------------------
# DARK THEME STYLES
# --------------------------------------------------
st.markdown(
    """
    <style>
    :root {
        --page: #0b1220;
        --surface: #111c2e;
        --surface-soft: #152238;
        --surface-raised: #1a2a40;
        --ink: #f4f7fb;
        --muted: #c5d1df;
        --line: #34465d;
        --teal: #087f8c;
        --teal-hover: #066875;
        --focus: #ffd166;
    }

    /* Page and default text */
    html,
    body,
    .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"] {
        background-color: var(--page) !important;
        color: var(--ink) !important;
        color-scheme: dark;
    }

    .stApp {
        font-family: Inter, "Segoe UI", Roboto, Arial, sans-serif;
        font-size: 16px;
    }

    [data-testid="stAppViewBlockContainer"],
    .block-container {
        width: 100% !important;
        max-width: 1600px !important;
        margin: 0 auto !important;
        padding: 1.4rem clamp(1rem, 2.5vw, 2.5rem) 3rem !important;
        box-sizing: border-box !important;
    }

    .stApp p,
    .stApp li,
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] li {
        color: var(--ink);
        line-height: 1.65;
    }

    .stApp h1,
    .stApp h2,
    .stApp h3,
    .stApp h4 {
        color: var(--ink) !important;
        line-height: 1.3;
    }

    [data-testid="stWidgetLabel"],
    [data-testid="stWidgetLabel"] * {
        color: var(--ink) !important;
        font-weight: 700 !important;
    }

    [data-testid="stCaptionContainer"],
    [data-testid="stCaptionContainer"] * {
        color: var(--muted) !important;
        font-size: 14px !important;
        opacity: 1 !important;
    }

    .stApp small {
        color: var(--muted) !important;
        font-size: 14px !important;
        opacity: 1 !important;
    }

    .stApp a,
    .stApp a:visited {
        color: #7dd3fc !important;
    }

    .stApp a:hover,
    .stApp a:focus {
        color: #bae6fd !important;
    }

    /* Keep Streamlit header, toolbar, and icons visible */
    [data-testid="stHeader"],
    [data-testid="stToolbar"] {
        visibility: visible !important;
        height: auto !important;
        opacity: 1 !important;
        background: var(--page) !important;
    }

    [data-testid="stHeader"] button,
    [data-testid="stToolbar"] button {
        color: var(--ink) !important;
        opacity: 1 !important;
    }

    [data-testid="stHeader"] button:hover,
    [data-testid="stToolbar"] button:hover {
        background: var(--surface-raised) !important;
    }

    /* Visible keyboard focus */
    .stApp :focus-visible {
        outline: 3px solid var(--focus) !important;
        outline-offset: 3px !important;
    }

    /* Hero header */
    .hero {
        display: flex;
        align-items: center;
        gap: clamp(18px, 2.5vw, 32px);
        width: 100%;
        box-sizing: border-box;
        padding: clamp(22px, 3vw, 38px);
        margin: 0 0 26px;
        border: 1px solid #344a64;
        border-radius: 22px;
        background:
            radial-gradient(
                circle at 92% 8%,
                rgba(45, 212, 191, 0.13),
                transparent 28%
            ),
            linear-gradient(115deg, #142136 0%, #121e30 58%, #142a38 100%);
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.25);
    }

    .hero-icon {
        display: flex;
        align-items: center;
        justify-content: center;
        flex: 0 0 88px;
        width: 88px;
        height: 88px;
        border-radius: 22px;
        background: linear-gradient(145deg, #12365d, #087f8c);
        box-shadow: 0 10px 22px rgba(0, 0, 0, 0.3);
        font-size: 46px;
    }

    .hero-copy {
        min-width: 0;
        flex: 1;
    }

    .hero-eyebrow {
        margin-bottom: 7px;
        color: #5eead4 !important;
        font-size: 13px;
        font-weight: 850;
        letter-spacing: 1.4px;
        text-transform: uppercase;
    }

    .hero-title {
        margin: 0;
        color: #f7fbff !important;
        font-size: clamp(30px, 3.6vw, 46px);
        font-weight: 850;
        letter-spacing: -1px;
        line-height: 1.12;
        overflow-wrap: anywhere;
    }

    .hero-subtitle {
        max-width: 900px;
        margin: 12px 0 0;
        color: #d1dce8 !important;
        font-size: 16px;
        line-height: 1.65;
    }

    .hero-chips {
        display: flex;
        flex-wrap: wrap;
        gap: 9px;
        margin-top: 17px;
    }

    .hero-chip {
        display: inline-flex;
        align-items: center;
        gap: 7px;
        padding: 7px 11px;
        border: 1px solid #3c536d;
        border-radius: 999px;
        background: #20334a;
        color: #eff7ff !important;
        font-size: 13px;
        font-weight: 750;
        line-height: 1.5;
    }

    /* Panels and section headings */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        padding: 15px !important;
        border: 1px solid var(--line) !important;
        border-radius: 18px !important;
        background: var(--surface) !important;
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.18);
    }

    .section-heading {
        display: flex;
        align-items: flex-start;
        gap: 12px;
        margin-bottom: 16px;
    }

    .step-badge {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        flex: 0 0 42px;
        width: 42px;
        height: 42px;
        border-radius: 13px;
        background: linear-gradient(145deg, #087f8c, #0b6685);
        color: #ffffff !important;
        font-size: 20px;
        font-weight: 850;
    }

    .section-heading-copy {
        min-width: 0;
    }

    .section-title {
        color: #f4f7fb !important;
        font-size: clamp(19px, 1.8vw, 24px);
        font-weight: 820;
        line-height: 1.35;
        overflow-wrap: anywhere;
    }

    .section-help {
        margin-top: 4px;
        color: var(--muted) !important;
        font-size: 14px;
        line-height: 1.6;
    }

    /* CSV uploader */
    div[data-testid="stFileUploader"],
    div[data-testid="stFileUploader"] section {
        border-radius: 14px !important;
        background: var(--surface-soft) !important;
    }

    div[data-testid="stFileUploader"] {
        padding: 12px !important;
        border: 1.5px dashed #7188a2 !important;
    }

    div[data-testid="stFileUploader"] label,
    div[data-testid="stFileUploader"] small,
    div[data-testid="stFileUploader"] [data-testid="stMarkdownContainer"],
    div[data-testid="stFileUploader"] [data-testid="stMarkdownContainer"] * {
        color: var(--ink) !important;
        opacity: 1 !important;
    }

    div[data-testid="stFileUploader"] small {
        font-size: 14px !important;
    }

    div[data-testid="stFileUploader"] button {
        border: 1px solid #536c87 !important;
        border-radius: 9px !important;
        background: #263b54 !important;
        color: #ffffff !important;
        font-weight: 750 !important;
    }

    div[data-testid="stFileUploader"] button:hover,
    div[data-testid="stFileUploader"] button:focus {
        background: #34516f !important;
        color: #ffffff !important;
    }

    /* Uploaded filename and remove-file control */
    div[data-testid="stFileUploader"] [data-testid="stFileUploaderFile"] {
        border: 1px solid #49617c !important;
        border-radius: 10px !important;
        background: #20334a !important;
        opacity: 1 !important;
    }

    div[data-testid="stFileUploader"] [data-testid="stFileUploaderFile"] *,
    div[data-testid="stFileUploader"] [data-testid="stFileUploaderFileName"] {
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        opacity: 1 !important;
    }

    div[data-testid="stFileUploader"] [data-testid="stFileUploaderFileSize"] {
        color: #d1dce8 !important;
        -webkit-text-fill-color: #d1dce8 !important;
    }

    div[data-testid="stFileUploader"]
    [data-testid="stFileUploaderFile"] button {
        border: 1px solid #7188a2 !important;
        background: #263b54 !important;
        color: #ffffff !important;
    }

    div[data-testid="stFileUploader"]
    [data-testid="stFileUploaderFile"] button svg {
        color: currentColor !important;
    }

    /* Buttons */
    .stButton > button,
    .stDownloadButton > button {
        min-height: 50px;
        border-radius: 11px !important;
        font-size: 15px !important;
        font-weight: 800 !important;
        line-height: 1.4 !important;
        white-space: normal !important;
    }

    .stButton > button {
        border: 1px solid var(--teal) !important;
        background: var(--teal) !important;
        color: #ffffff !important;
        box-shadow: 0 5px 13px rgba(0, 0, 0, 0.2);
    }

    .stButton > button *,
    .stDownloadButton > button * {
        color: inherit !important;
    }

    .stButton > button:hover,
    .stButton > button:focus {
        border-color: var(--teal-hover) !important;
        background: var(--teal-hover) !important;
        color: #ffffff !important;
    }

    .stButton > button:disabled {
        border-color: #53677e !important;
        background: #53677e !important;
        color: #ffffff !important;
        opacity: 1 !important;
        cursor: not-allowed !important;
    }

    .stDownloadButton > button {
        border: 1px solid #627891 !important;
        background: #1b2b40 !important;
        color: #f4f7fb !important;
    }

    .stDownloadButton > button:hover,
    .stDownloadButton > button:focus {
        border-color: #93aac2 !important;
        background: #263c56 !important;
    }

    /* Text inputs and dropdowns */
    .stTextInput input,
    .stNumberInput input,
    .stTextArea textarea,
    input,
    textarea,
    [data-baseweb="select"] > div {
        border-color: #53677e !important;
        background: #111c2e !important;
        color: #f4f7fb !important;
        color-scheme: dark;
    }

    input::placeholder,
    textarea::placeholder {
        color: #bdc9d7 !important;
        opacity: 1 !important;
    }

    [data-baseweb="popover"],
    [data-baseweb="menu"],
    [role="listbox"],
    [role="option"] {
        border-color: #465c75 !important;
        background: #16243a !important;
        color: #f4f7fb !important;
    }

    [role="option"]:hover,
    [role="option"][aria-selected="true"] {
        background: #29415c !important;
        color: #ffffff !important;
    }

    /* Alerts and status banner */
    div[data-testid="stAlert"] {
        border: 1px solid #435a74 !important;
        border-radius: 12px !important;
        background: #17283d !important;
    }

    div[data-testid="stAlert"] * {
        color: #f4f7fb !important;
        opacity: 1 !important;
    }

    .status-banner {
        display: flex;
        align-items: flex-start;
        gap: 13px;
        width: 100%;
        box-sizing: border-box;
        margin: 20px 0;
        padding: 18px 21px;
        border: 1px solid #435a74;
        border-radius: 15px;
        background: #172b44;
        color: #ffffff !important;
        font-size: 15px;
        font-weight: 650;
        line-height: 1.65;
    }

    .status-banner > span:last-child {
        color: #ffffff !important;
    }

    .status-icon {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        flex: 0 0 30px;
        width: 30px;
        height: 30px;
        border: 1.5px solid #ffffff;
        border-radius: 50%;
        background: #ffffff;
        color: #102b4e !important;
        font-size: 17px;
        font-weight: 850;
    }

    /* Summary cards */
    .kpi-card {
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        min-height: 126px;
        height: 100%;
        box-sizing: border-box;
        padding: 19px;
        border: 1px solid #34465d;
        border-radius: 15px;
        background: #111c2e;
    }

    .kpi-label {
        color: #c5d1df !important;
        font-size: 13px;
        font-weight: 850;
        letter-spacing: 0.4px;
        line-height: 1.5;
        overflow-wrap: anywhere;
    }

    .kpi-value {
        margin-top: 12px;
        color: #f4f7fb;
        font-size: clamp(28px, 2.5vw, 36px);
        font-weight: 850;
        line-height: 1.15;
    }

    .kpi-total {
        color: #93c5fd !important;
    }

    .kpi-approved {
        color: #6ee7b7 !important;
    }

    .kpi-rejected {
        color: #fca5a5 !important;
    }

    .kpi-escalated {
        color: #fcd34d !important;
    }

    /* Expanders and agent trace */
    div[data-testid="stExpander"] {
        border: 1px solid #34465d !important;
        border-radius: 12px !important;
        background: #111c2e !important;
    }

    div[data-testid="stExpander"] summary,
    div[data-testid="stExpander"] summary * {
        color: #f4f7fb !important;
        font-weight: 750 !important;
    }

    div[data-testid="stExpander"] summary:hover {
        background: #1b2b40 !important;
    }

    [data-testid="stCode"] {
        max-width: 100% !important;
        border: 1px solid #34465d !important;
        border-radius: 10px !important;
        background: #0e1828 !important;
    }

    [data-testid="stCode"] pre,
    [data-testid="stCode"] code {
        color: #f4f7fb !important;
        font-size: 14px !important;
        white-space: pre-wrap !important;
        overflow-wrap: anywhere !important;
        word-break: break-word !important;
    }

    [data-testid="stCode"] button {
        color: #f4f7fb !important;
    }

    /* Dataframes */
    [data-testid="stDataFrame"],
    [data-testid="stTable"] {
        width: 100% !important;
        border: 1px solid #34465d !important;
        border-radius: 11px !important;
        background: #111c2e !important;
        color: #f4f7fb !important;
    }

    [data-testid="stDataFrame"]
    [data-testid="stElementToolbar"] button,
    [data-testid="stDataFrame"]
    [data-testid="stElementToolbarButton"] {
        border: 1px solid #53677e !important;
        border-radius: 7px !important;
        background: #1b2b40 !important;
        color: #f4f7fb !important;
        opacity: 1 !important;
    }

    [data-testid="stDataFrame"]
    [data-testid="stElementToolbar"] button:hover,
    [data-testid="stDataFrame"]
    [data-testid="stElementToolbarButton"]:hover {
        background: #087f8c !important;
        color: #ffffff !important;
    }

    [data-testid="stDataFrame"]
    [data-testid="stElementToolbar"] button svg {
        color: currentColor !important;
    }

    /* Progress bar */
    [data-testid="stProgressBar"] {
        background: #25364c !important;
    }

    /* Footer and separators */
    .app-footer {
        padding: 20px 12px 8px;
        text-align: center;
    }

    .app-footer-title {
        color: #f4f7fb !important;
        font-size: 16px;
        font-weight: 850;
    }

    .app-footer-copy {
        margin-top: 6px;
        color: #c5d1df !important;
        font-size: 14px;
        line-height: 1.6;
    }

    hr {
        margin: 1.6rem 0 !important;
        border-color: #34465d !important;
    }

    .stMarkdown,
    [data-testid="stMarkdownContainer"],
    [data-testid="stWidgetLabel"] {
        min-width: 0;
        overflow-wrap: anywhere;
    }

    @media (max-width: 560px) {
        [data-testid="stAppViewBlockContainer"],
        .block-container {
            padding: 0.8rem 0.7rem 1.5rem !important;
        }

        .hero {
            align-items: flex-start;
            flex-direction: column;
            gap: 14px;
            padding: 18px;
        }

        .hero-icon {
            flex-basis: 58px;
            width: 58px;
            height: 58px;
            font-size: 31px;
        }

        .hero-title {
            font-size: 29px;
        }

        .hero-subtitle {
            font-size: 14px;
        }

        .kpi-card {
            min-height: 108px;
            padding: 15px;
        }
    }

    @media (prefers-reduced-motion: reduce) {
        *,
        *::before,
        *::after {
            scroll-behavior: auto !important;
            transition-duration: 0.01ms !important;
            animation-duration: 0.01ms !important;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------
def render_section_heading(step: int, title: str, help_text: str) -> None:
    """Render a numbered heading for a workflow panel."""
    st.markdown(
        f"""
        <div class="section-heading">
            <span class="step-badge" aria-hidden="true">{step}</span>
            <div class="section-heading-copy">
                <div class="section-title">{title}</div>
                <div class="section-help">{help_text}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def make_table_styler(frame: pd.DataFrame):
    """Set readable dark colors for dataframe cells and headers."""
    return (
        frame.style.set_properties(
            **{
                "color": "#f4f7fb",
                "background-color": "#111c2e",
                "font-size": "14px",
                "border-color": "#34465d",
            }
        ).set_table_styles(
            [
                {
                    "selector": "th",
                    "props": [
                        ("background-color", "#203149"),
                        ("color", "#f4f7fb"),
                        ("font-weight", "700"),
                        ("border-color", "#465c75"),
                        ("font-size", "14px"),
                    ],
                },
                {
                    "selector": "td",
                    "props": [
                        ("color", "#f4f7fb"),
                        ("border-color", "#34465d"),
                        ("font-size", "14px"),
                    ],
                },
            ],
            overwrite=False,
        )
    )


def style_decision(value) -> str:
    """Apply high-contrast colors to final claim decisions."""
    decision = str(value).strip().casefold()

    if decision == "approve claim":
        return (
            "background-color: #064e3b; "
            "color: #d1fae5; font-weight: 700;"
        )

    if decision == "reject claim":
        return (
            "background-color: #7f1d1d; "
            "color: #fee2e2; font-weight: 700;"
        )

    if decision == "escalate to hitl":
        return (
            "background-color: #78350f; "
            "color: #fef3c7; font-weight: 700;"
        )

    return ""


def normalize_trace(value) -> list:
    """Accept agent traces stored as lists, dicts, tuples, or JSON strings."""
    if isinstance(value, str):
        try:
            value = json.loads(value)
        except (json.JSONDecodeError, TypeError):
            return []

    if isinstance(value, dict):
        return [value]

    if isinstance(value, (list, tuple)):
        return list(value)

    if hasattr(value, "tolist"):
        converted = value.tolist()
        if isinstance(converted, list):
            return converted
        if isinstance(converted, dict):
            return [converted]

    return []


def claim_label(results: pd.DataFrame, index: int) -> str:
    """Create a readable selectbox label for a claim."""
    row = results.iloc[index]
    claim_id = str(row.get("claim_id", results.index[index])).strip()

    if claim_id.casefold() in {"", "nan", "<na>", "none"}:
        claim_id = str(results.index[index])

    return f"Claim {index + 1} — {claim_id}"


# --------------------------------------------------
# PAGE HEADER
# --------------------------------------------------
st.markdown(
    """
    <div class="hero">
        <div class="hero-icon" aria-hidden="true">🛡️</div>
        <div class="hero-copy">
            <div class="hero-eyebrow">AI-powered claim intelligence</div>
            <h1 class="hero-title">ChebbiTech Warranty Fraud Detector</h1>
            <p class="hero-subtitle">
                Upload warranty claim data to validate claims, identify potential
                fraud, and review the reasoning behind each decision.
            </p>
            <div class="hero-chips">
                <span class="hero-chip">⚡ Fast claim analysis</span>
                <span class="hero-chip">✓ Multi-agent AI</span>
                <span class="hero-chip">▥ Fraud prevention</span>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# UPLOAD AND RUN ANALYSIS
# --------------------------------------------------
upload_col, action_col = st.columns([1.25, 1], gap="large")

with upload_col:
    with st.container(border=True):
        render_section_heading(
            1,
            "Upload Warranty Claims",
            "Choose a CSV file containing one warranty claim per row.",
        )

        uploaded_file = st.file_uploader(
            "Choose a warranty claims CSV file",
            type=["csv"],
            help="Each row in the CSV should represent one warranty claim.",
            label_visibility="visible",
        )

with action_col:
    with st.container(border=True):
        render_section_heading(
            2,
            "Run Analysis",
            "Start the multi-agent review of the uploaded claims.",
        )

        st.caption("Select a CSV file to enable the analysis button.")

        generate_button = st.button(
            "▶  Start Analysis",
            type="primary",
            use_container_width=True,
            disabled=uploaded_file is None,
        )


# --------------------------------------------------
# READ AND PROCESS CSV
# --------------------------------------------------
if uploaded_file is not None:
    file_bytes = uploaded_file.getvalue()
    current_file_hash = hashlib.sha256(file_bytes).hexdigest()

    # Clear results when a different file is uploaded.
    if st.session_state.get("active_upload_hash") != current_file_hash:
        st.session_state["results_df"] = None
        st.session_state["active_upload_hash"] = current_file_hash

    try:
        uploaded_df = pd.read_csv(io.BytesIO(file_bytes))
    except Exception as exc:
        uploaded_df = None
        st.error(f"Unable to read the uploaded CSV file: {exc}")
    else:
        if uploaded_df.empty:
            st.warning("This CSV has column headers but contains no claim rows.")
        else:
            st.markdown("---")
            st.markdown("### Uploaded Claims Preview")
            st.caption("Review the first 10 rows before starting the analysis.")

            st.dataframe(
                make_table_styler(uploaded_df.head(10)),
                use_container_width=True,
                hide_index=True,
                height=360,
            )

        if generate_button:
            if uploaded_df is None:
                st.error("The uploaded CSV could not be read.")
            elif uploaded_df.empty:
                st.warning(
                    "Add at least one claim row to the CSV before analyzing it."
                )
            else:
                progress_bar = st.progress(0)
                status_text = st.empty()

                def progress_callback(current, total):
                    try:
                        current_number = max(int(current), 0)
                    except (TypeError, ValueError):
                        current_number = 0

                    try:
                        total_number = max(int(total), 0)
                    except (TypeError, ValueError):
                        total_number = 0

                    if total_number:
                        percentage = int(
                            current_number / total_number * 100
                        )
                    else:
                        percentage = 0

                    percentage = min(max(percentage, 0), 100)
                    progress_bar.progress(percentage)
                    status_text.info(
                        f"Analyzing claim {current_number} of {total_number}..."
                    )

                try:
                    with st.spinner("Analyzing warranty claims..."):
                        processed_df = process_claims(
                            uploaded_df,
                            progress_callback=progress_callback,
                        )

                    if processed_df is None:
                        raise ValueError("The analysis returned no results.")

                    if not isinstance(processed_df, pd.DataFrame):
                        processed_df = pd.DataFrame(processed_df)

                    st.session_state["results_df"] = processed_df
                    progress_bar.progress(100)
                    status_text.success(
                        "All claims have been analyzed successfully."
                    )

                except Exception as exc:
                    status_text.error(f"Analysis failed: {exc}")


# --------------------------------------------------
# LOAD RESULTS
# --------------------------------------------------
results_df = st.session_state.get("results_df")

if results_df is not None and not isinstance(results_df, pd.DataFrame):
    st.error("The saved analysis results are not in a readable table format.")
    results_df = None


# --------------------------------------------------
# EMPTY STATE
# --------------------------------------------------
if uploaded_file is None and results_df is None:
    st.markdown(
        """
        <div class="status-banner">
            <span class="status-icon" aria-hidden="true">i</span>
            <span>
                Upload a CSV file to begin. Your claim preview, analysis summary,
                detailed results, and download will appear here.
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )


# --------------------------------------------------
# RESULTS DASHBOARD
# --------------------------------------------------
if results_df is not None:
    st.markdown("---")
    st.markdown("## 3. Analysis Summary")

    total_claims = len(results_df)

    if "decision" in results_df.columns:
        decisions = (
            results_df["decision"]
            .fillna("")
            .astype(str)
            .str.strip()
            .str.casefold()
        )
    else:
        decisions = pd.Series("", index=results_df.index, dtype="string")

        if total_claims:
            st.warning(
                "The results do not contain a 'decision' column. "
                "Decision totals are shown as zero."
            )

    approved_claims = int(decisions.eq("approve claim").sum())
    rejected_claims = int(decisions.eq("reject claim").sum())
    escalated_claims = int(decisions.eq("escalate to hitl").sum())

    def render_kpi(label: str, value: int, value_class: str) -> None:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">{label}</div>
                <div class="kpi-value {value_class}">{value}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    k1, k2, k3, k4 = st.columns(4, gap="medium")

    with k1:
        render_kpi("TOTAL CLAIMS", total_claims, "kpi-total")

    with k2:
        render_kpi("APPROVED CLAIMS", approved_claims, "kpi-approved")

    with k3:
        render_kpi("REJECTED CLAIMS", rejected_claims, "kpi-rejected")

    with k4:
        render_kpi(
            "CLAIMS REQUIRING HUMAN REVIEW",
            escalated_claims,
            "kpi-escalated",
        )

    # --------------------------------------------------
    # DETAILED RESULTS
    # --------------------------------------------------
    st.markdown("---")
    st.markdown("## 4. Detailed Claim Results")
    st.caption(
        "Review policy validation, fraud scores, evidence, and final decisions."
    )

    if results_df.empty:
        st.info("The analysis returned no claim rows.")
    else:
        styled_results = make_table_styler(results_df)

        if "decision" in results_df.columns:
            map_method = getattr(styled_results, "map", None)

            if callable(map_method):
                styled_results = map_method(
                    style_decision,
                    subset=["decision"],
                )
            else:
                # Compatibility with older pandas versions.
                styled_results = styled_results.applymap(
                    style_decision,
                    subset=["decision"],
                )

        st.caption("Scroll horizontally in the table to view additional columns.")

        st.dataframe(
            styled_results,
            use_container_width=True,
            hide_index=True,
            height=520,
        )

    # --------------------------------------------------
    # EXPORT RESULTS
    # --------------------------------------------------
    st.markdown("---")
    st.markdown("## 5. Export Analysis Results")
    st.caption("Download the processed claims and their analysis.")

    csv_bytes = results_df.to_csv(index=False).encode("utf-8-sig")

    st.download_button(
        "Download Results as CSV",
        data=csv_bytes,
        file_name="processed_claims.csv",
        mime="text/csv",
        use_container_width=True,
    )

    # --------------------------------------------------
    # AGENT EXECUTION TRACE
    # --------------------------------------------------
    st.markdown("---")
    st.markdown("## 6. AI Agent Execution History")
    st.caption(
        "Inspect the prompts and responses generated while analyzing each claim."
    )

    if results_df.empty:
        st.info("There are no claims to inspect.")
    else:
        selected_index = st.selectbox(
            "Choose a claim to inspect:",
            options=list(range(len(results_df))),
            format_func=lambda index: claim_label(results_df, index),
        )

        trace_value = results_df.iloc[selected_index].get("agent_trace", [])
        trace = normalize_trace(trace_value)

        if not trace:
            st.info("No agent execution history is available for this claim.")
        else:
            st.write(f"**Total execution steps:** {len(trace)}")

            for step_number, step in enumerate(trace, start=1):
                if not isinstance(step, dict):
                    with st.expander(f"Step {step_number}: Trace entry"):
                        st.code(str(step), language=None)
                    continue

                agent_name = str(step.get("agent") or "Unknown Agent")
                agent_name = agent_name.replace("\n", " ").strip()

                prompt = step.get("prompt", "")
                response = step.get("response", "")

                with st.expander(f"Step {step_number}: {agent_name}"):
                    st.markdown("**Agent Prompt**")
                    st.code(str(prompt), language=None)

                    st.markdown("**Agent Response**")
                    st.code(str(response), language=None)


# --------------------------------------------------
# FOOTER
# --------------------------------------------------
st.markdown("---")
st.markdown(
    """
    <div class="app-footer">
        <div class="app-footer-title">Warranty Fraud Detector</div>
        <div class="app-footer-copy">
            Developed by Chebbi · Powered by Multi-Agent AI
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)