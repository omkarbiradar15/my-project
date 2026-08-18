"""
Main Application Entrypoint for AI-Powered Data Cleaning Assistant.
Streamlit UI orchestrator with tab navigation, caching, and state management.
"""
from typing import Optional, Dict, Any, List
from pathlib import Path
import streamlit as st
import pandas as pd

# Internal modules
from config.settings import config
from src.profiler import DataProfiler, DatasetProfile
from src.issue_detector import IssueDetector, DetectedIssue
from src.anomaly_detector import AnomalyDetector, ColumnAnomalyReport
from src.quality_score import QualityScoreCalculator, QualityScoreReport
from src.llm.client import LLMClient
from src.cleaning_engine import CleaningEngine
from src.audit_logger import AuditLogger
from utils.validators import DatasetValidator

# UI modules
from ui.styles import apply_custom_css
from ui.dashboard_view import render_dashboard
from ui.preview_view import render_preview
from ui.analysis_view import render_analysis
from ui.recommendations_view import render_recommendations
from ui.cleaning_view import render_cleaning
from ui.results_view import render_results


# Set Streamlit page configuration
st.set_page_config(
    page_title="AI-Powered Data Cleaning Assistant",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply custom CSS design system
apply_custom_css(st)


def init_session_state() -> None:
    """Initialize persistent Streamlit session state."""
    if "cleaning_engine" not in st.session_state:
        st.session_state["cleaning_engine"] = CleaningEngine()
    if "audit_logger" not in st.session_state:
        st.session_state["audit_logger"] = AuditLogger()
    if "current_df" not in st.session_state:
        st.session_state["current_df"] = None
    if "dataset_name" not in st.session_state:
        st.session_state["dataset_name"] = None
    if "profile" not in st.session_state:
        st.session_state["profile"] = None
    if "issues" not in st.session_state:
        st.session_state["issues"] = []
    if "anomalies" not in st.session_state:
        st.session_state["anomalies"] = []
    if "score_report" not in st.session_state:
        st.session_state["score_report"] = None
    if "ai_response" not in st.session_state:
        st.session_state["ai_response"] = None
    if "cleaned_df" not in st.session_state:
        st.session_state["cleaned_df"] = None
    if "cleaning_executed" not in st.session_state:
        st.session_state["cleaning_executed"] = False


def analyze_dataset(df: pd.DataFrame, dataset_name: str, llm_provider: str, api_key: Optional[str]) -> None:
    """Run full diagnostic profiling, issue detection, anomaly detection, and AI recommendations."""
    with st.spinner("Analyzing dataset health, statistical distributions, and anomalies..."):
        profiler = DataProfiler()
        issue_detector = IssueDetector(profiler)
        anomaly_detector = AnomalyDetector(
            iqr_multiplier=config.iqr_multiplier,
            zscore_threshold=config.zscore_threshold,
            contamination=config.isolation_forest_contamination
        )
        score_calc = QualityScoreCalculator()

        profile = profiler.profile(df)
        issues = issue_detector.detect_all_issues(df, profile)
        anomaly_reports, anomaly_issues = anomaly_detector.detect_all_anomalies(df)
        all_issues = issues + anomaly_issues

        score_report = score_calc.calculate_score(df, profile, all_issues)

        # Generate AI / Heuristic Recommendations
        llm_client = LLMClient(provider=llm_provider, api_key=api_key)
        ai_response = llm_client.generate_recommendations(profile, all_issues)

        # Store in session state
        st.session_state["current_df"] = df
        st.session_state["dataset_name"] = dataset_name
        st.session_state["profile"] = profile
        st.session_state["issues"] = all_issues
        st.session_state["anomalies"] = anomaly_reports
        st.session_state["score_report"] = score_report
        st.session_state["ai_response"] = ai_response
        st.session_state["cleaned_df"] = None
        st.session_state["cleaning_executed"] = False


def main():
    init_session_state()

    # -------------------------------------------------------------
    # Sidebar Configuration & Controls
    # -------------------------------------------------------------
    with st.sidebar:
        st.markdown("## ⚙️ Control Center")
        st.markdown("Configure your AI model and upload your dataset.")

        # LLM Provider Selection
        st.markdown("### 🧠 AI Engine Selection")
        llm_mode = st.selectbox(
            "Provider",
            ["Rule-Based Heuristic (Offline / Zero-Key)", "OpenAI (GPT-4o-mini)", "Google Gemini (Gemini 2.5)"],
            index=0
        )

        provider_map = {
            "Rule-Based Heuristic (Offline / Zero-Key)": "heuristic",
            "OpenAI (GPT-4o-mini)": "openai",
            "Google Gemini (Gemini 2.5)": "gemini"
        }
        selected_provider = provider_map[llm_mode]
        user_api_key = None

        if selected_provider == "openai":
            user_api_key = st.text_input("OpenAI API Key", type="password", value=config.openai_api_key or "")
            if not user_api_key:
                st.caption("ℹ️ No key? App automatically falls back to the Rule-Based engine.")
        elif selected_provider == "gemini":
            user_api_key = st.text_input("Gemini API Key", type="password", value=config.gemini_api_key or "")
            if not user_api_key:
                st.caption("ℹ️ No key? App automatically falls back to the Rule-Based engine.")

        st.markdown("---")

        # Dataset Input Options
        st.markdown("### 📁 Dataset Source")
        uploaded_file = st.file_uploader("Upload CSV Dataset", type=["csv"])

        # Quick 1-Click Sample Dataset Loader
        sample_path = config.sample_dir / "dirty_customers_dataset.csv"
        if sample_path.exists():
            if st.button("🧪 Load Sample Dirty Dataset (Demo)", use_container_width=True):
                sample_df, err = DatasetValidator.safe_read_csv(str(sample_path))
                if sample_df is not None:
                    analyze_dataset(sample_df, "dirty_customers_dataset.csv", selected_provider, user_api_key)
                    st.success("Loaded sample dirty dataset with 12+ anomaly types!")
                    st.rerun()

        # Process uploaded file if provided
        if uploaded_file is not None:
            # Check if file changed
            if st.session_state.get("uploaded_file_name") != uploaded_file.name:
                st.session_state["uploaded_file_name"] = uploaded_file.name
                df, err = DatasetValidator.safe_read_csv(uploaded_file)
                if df is not None:
                    analyze_dataset(df, uploaded_file.name, selected_provider, user_api_key)
                    st.rerun()
                else:
                    st.error(f"Error reading CSV: {err}")

        # Dataset stats in sidebar
        if st.session_state["current_df"] is not None and st.session_state["profile"] is not None:
            st.markdown("---")
            st.markdown("### 📊 Active Dataset")
            p = st.session_state["profile"]
            st.markdown(f"**File:** `{st.session_state['dataset_name']}`")
            st.markdown(f"**Rows:** `{p.row_count:,}` | **Columns:** `{p.column_count}`")
            st.markdown(f"**Quality Score:** `{st.session_state['score_report'].overall_score:.1f}/100`")

    # -------------------------------------------------------------
    # Main Window - Workflow Routing
    # -------------------------------------------------------------
    df = st.session_state["current_df"]
    profile = st.session_state["profile"]
    issues = st.session_state["issues"]
    score_report = st.session_state["score_report"]
    ai_response = st.session_state["ai_response"]
    anomalies = st.session_state["anomalies"]
    dataset_name = st.session_state["dataset_name"] or "Dataset"
    cleaning_engine = st.session_state["cleaning_engine"]
    audit_logger = st.session_state["audit_logger"]

    # If no dataset is loaded yet, show welcome landing guide
    if df is None or profile is None:
        st.markdown(
            """
            <div class="hero-header" style="text-align: center; padding: 48px 24px;">
                <div class="hero-title" style="font-size: 2.5rem; margin-bottom: 12px;">✨ AI-Powered Data Cleaning Assistant</div>
                <div class="hero-subtitle" style="font-size: 1.15rem; max-width: 720px; margin: 0 auto 24px auto;">
                    Automate and accelerate your data science workflow with statistical anomaly detection, explainable AI recommendations, and deterministic Pandas transformations.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        col_left, col_right = st.columns(2)
        with col_left:
            st.markdown(
                """
                <div class="glass-panel">
                    <h3>🚀 Quick Start</h3>
                    <p>To begin cleaning and profiling your data:</p>
                    <ol>
                        <li><b>Upload a CSV file</b> in the sidebar on the left.</li>
                        <li>Or click <b>"🧪 Load Sample Dirty Dataset (Demo)"</b> for an instant test run.</li>
                        <li>Review automatically detected issues and statistical anomalies.</li>
                        <li>Approve explainable AI fixes and click <b>Apply Fixes</b>.</li>
                        <li>Download the cleaned CSV and comprehensive Audit Report.</li>
                    </ol>
                </div>
                """,
                unsafe_allow_html=True
            )
            sample_btn = st.button("👉 Load Demo Dataset Now", type="primary", use_container_width=True)
            if sample_btn and sample_path.exists():
                sample_df, _ = DatasetValidator.safe_read_csv(str(sample_path))
                if sample_df is not None:
                    analyze_dataset(sample_df, "dirty_customers_dataset.csv", selected_provider, user_api_key)
                    st.rerun()

        with col_right:
            st.markdown(
                """
                <div class="glass-panel">
                    <h3>🛡️ Key Features & Architecture</h3>
                    <ul>
                        <li><b>Safe Architecture:</b> AI generates structured recommendations; Python/Pandas applies transformations deterministically.</li>
                        <li><b>7 Anomaly Checkpoints:</b> Missing values, duplicates, mixed types, dirty dates, casing/whitespace, impossible ranges, statistical outliers.</li>
                        <li><b>Transparent 0–100 Scoring:</b> Evaluates Completeness, Uniqueness, Validity, Consistency, and Accuracy.</li>
                        <li><b>Multi-Provider & Zero-Config:</b> Works out-of-the-box offline or with OpenAI & Google Gemini.</li>
                    </ul>
                </div>
                """,
                unsafe_allow_html=True
            )
        return

    # -------------------------------------------------------------
    # Navigation Tabs for Loaded Dataset
    # -------------------------------------------------------------
    tab_dash, tab_prev, tab_anal, tab_rec, tab_clean, tab_res = st.tabs([
        "📊 1. Dashboard",
        "🔍 2. Preview & Schema",
        f"⚠️ 3. Quality Analysis ({len(issues)})",
        "🤖 4. AI Recommendations",
        "🧹 5. Cleaning Execution",
        "📈 6. Results & Reports"
    ])

    with tab_dash:
        render_dashboard(dataset_name, profile, score_report, issues)

    with tab_prev:
        render_preview(df, profile)

    with tab_anal:
        render_analysis(df, issues, anomalies)

    with tab_rec:
        recs = ai_response.get("recommendations", []) if ai_response else []
        summary = ai_response.get("dataset_summary", "") if ai_response else ""
        assessment = ai_response.get("overall_quality_assessment", "Fair") if ai_response else "Fair"
        approved_actions = render_recommendations(recs, summary, assessment)
        st.session_state["approved_actions"] = approved_actions

    with tab_clean:
        approved_actions = st.session_state.get("approved_actions", [])
        cleaned = render_cleaning(df, approved_actions, cleaning_engine, audit_logger)

    with tab_res:
        cleaned_df = st.session_state.get("cleaned_df")
        render_results(dataset_name, df, cleaned_df, score_report, audit_logger)


if __name__ == "__main__":
    main()
