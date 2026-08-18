"""
Page 3: Data Quality Analysis Deep Dive.
Categorizes and displays detected issues with severity indicators, sample affected rows, and statistical plots.
"""
from typing import Dict, List, Any
import streamlit as st
import pandas as pd
from src.issue_detector import DetectedIssue
from src.anomaly_detector import ColumnAnomalyReport
from ui.components import get_severity_badge_html
from ui.visualizer import plot_outlier_box


def render_analysis(
    df: pd.DataFrame,
    issues: List[DetectedIssue],
    anomaly_reports: List[ColumnAnomalyReport]
) -> None:
    """Render the Data Quality Analysis page."""
    st.subheader("📊 Data Quality Problem Breakdown")
    st.markdown("Detailed diagnostic report of all detected inconsistencies, anomalies, and structural defects.")

    if not issues:
        st.success("🎉 No data quality issues detected! The dataset appears pristine.")
        return

    # Categorize issues by type
    cat_issues: Dict[str, List[DetectedIssue]] = {
        "Missing Values": [i for i in issues if i.issue_type == "missing_values"],
        "Duplicates & Keys": [i for i in issues if i.issue_type == "duplicates"],
        "Type Inconsistencies": [i for i in issues if i.issue_type == "type_inconsistency"],
        "Formatting & Casing": [i for i in issues if i.issue_type == "string_formatting"],
        "Statistical Outliers": [i for i in issues if i.issue_type == "outlier"],
        "Impossible Values": [i for i in issues if i.issue_type == "impossible_values"],
        "Date Issues": [i for i in issues if i.issue_type == "date_inconsistency"],
    }

    # Tab navigation for issue categories
    tabs = st.tabs([f"{cat} ({len(items)})" for cat, items in cat_issues.items()])

    for idx, (cat_name, cat_list) in enumerate(cat_issues.items()):
        with tabs[idx]:
            if not cat_list:
                st.info(f"✅ No issues detected under **{cat_name}**.")
                continue

            for issue in cat_list:
                badge_html = get_severity_badge_html(issue.severity)
                col_badge = f"<span style='background:rgba(255,255,255,0.08); padding:2px 8px; border-radius:6px; font-size:0.8rem; margin-right:8px;'>Column: <b>{issue.column or 'Entire Dataset'}</b></span>"
                
                with st.expander(f"{issue.title} — {issue.affected_count} affected records", expanded=(issue.severity in ["critical", "high"])):
                    st.markdown(
                        f"""
                        <div style="display: flex; gap: 8px; align-items: center; margin-bottom: 10px;">
                            {col_badge}
                            {badge_html}
                            <span style="color: #94A3B8; font-size: 0.85rem;">Confidence: {int(issue.confidence*100)}%</span>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                    st.write(issue.description)
                    st.markdown(f"**Impact / Reason:** *{issue.reason}*")
                    st.markdown(f"**Suggested Treatment:** `{issue.recommended_action}` (Parameters: `{issue.action_parameters}`)")

                    # Show sample affected data points if available
                    if issue.affected_rows and len(df) > 0:
                        st.markdown("**Sample Affected Rows from Dataset:**")
                        valid_rows = [r for r in issue.affected_rows if r in df.index]
                        if valid_rows:
                            st.dataframe(df.loc[valid_rows].head(5), use_container_width=True)

                    # For outlier issues, render interactive box plot
                    if issue.issue_type == "outlier" and issue.column and issue.column in df.columns:
                        box_fig = plot_outlier_box(df, issue.column)
                        if box_fig:
                            st.plotly_chart(box_fig, use_container_width=True)
