"""
Page 6: Results, Before/After Comparison & Export Reports View.
"""
from typing import Dict, List, Any
import streamlit as st
import pandas as pd
from src.profiler import DatasetProfile, DataProfiler
from src.quality_score import QualityScoreReport, QualityScoreCalculator
from src.issue_detector import IssueDetector
from src.anomaly_detector import AnomalyDetector
from src.audit_logger import AuditLogger
from utils.helpers import convert_df_to_csv_bytes
from ui.visualizer import plot_quality_gauge, plot_quality_dimensions_radar


def render_results(
    dataset_name: str,
    original_df: pd.DataFrame,
    cleaned_df: pd.DataFrame,
    before_score: QualityScoreReport,
    audit_logger: AuditLogger
) -> None:
    """Render the Results and Comparison tab."""
    st.subheader("📈 Cleaning Results & Quality Improvement")

    if cleaned_df is None or cleaned_df.empty:
        st.info("No cleaning transformations have been applied yet. Please apply approved fixes in the **Cleaning Execution** tab first.")
        return

    # Profile the cleaned dataset & compute post-cleaning score
    profiler = DataProfiler()
    issue_detector = IssueDetector(profiler)
    anomaly_detector = AnomalyDetector()
    score_calc = QualityScoreCalculator()

    after_profile = profiler.profile(cleaned_df)
    after_issues = issue_detector.detect_all_issues(cleaned_df, after_profile)
    _, after_anomalies = anomaly_detector.detect_all_anomalies(cleaned_df)
    after_score = score_calc.calculate_score(cleaned_df, after_profile, after_issues + after_anomalies)

    score_delta = after_score.overall_score - before_score.overall_score
    delta_str = f"+{score_delta:.1f}" if score_delta >= 0 else f"{score_delta:.1f}"

    # Score comparison gauges
    c_score_before, c_score_after, c_radar = st.columns([1, 1, 1.4])
    with c_score_before:
        st.plotly_chart(plot_quality_gauge(before_score.overall_score, title="Original Quality Score"), use_container_width=True)
    with c_score_after:
        st.plotly_chart(plot_quality_gauge(after_score.overall_score, title=f"Cleaned Score ({delta_str} pts)"), use_container_width=True)
    with c_radar:
        st.plotly_chart(plot_quality_dimensions_radar(before_score, after_score), use_container_width=True)

    # Before vs After Comparison Table
    st.markdown("---")
    st.markdown("### 📊 Before vs. After Quality Metrics Comparison")

    before_missing = int(original_df.isna().sum().sum())
    after_missing = int(cleaned_df.isna().sum().sum())
    before_dups = int(original_df.duplicated().sum())
    after_dups = int(cleaned_df.duplicated().sum())

    comparison_data = [
        {"Metric": "Overall Quality Score", "Before": f"{before_score.overall_score:.1f} / 100", "After": f"{after_score.overall_score:.1f} / 100", "Improvement": f"{delta_str} pts"},
        {"Metric": "Total Rows", "Before": f"{len(original_df):,}", "After": f"{len(cleaned_df):,}", "Improvement": f"{len(cleaned_df) - len(original_df):+d} rows"},
        {"Metric": "Total Columns", "Before": f"{len(original_df.columns)}", "After": f"{len(cleaned_df.columns)}", "Improvement": f"{len(cleaned_df.columns) - len(original_df.columns):+d} cols"},
        {"Metric": "Missing / Null Cells", "Before": f"{before_missing:,}", "After": f"{after_missing:,}", "Improvement": f"{after_missing - before_missing:+d} cells"},
        {"Metric": "Duplicate Rows", "Before": f"{before_dups:,}", "After": f"{after_dups:,}", "Improvement": f"{after_dups - before_dups:+d} rows"},
        {"Metric": "Quality Grade & Rating", "Before": f"{before_score.grade} ({before_score.rating})", "After": f"{after_score.grade} ({after_score.rating})", "Improvement": "Improved"}
    ]
    st.dataframe(pd.DataFrame(comparison_data), use_container_width=True)

    # Cleaned dataset preview
    st.markdown("---")
    st.markdown("### 🔍 Cleaned Dataset Preview")
    st.dataframe(cleaned_df.head(15), use_container_width=True)

    # Audit Trail Table
    st.markdown("---")
    st.markdown(f"### 📋 Audit Trail Log ({len(audit_logger.entries)} Transformations)")
    if audit_logger.entries:
        audit_rows = []
        for e in audit_logger.entries:
            audit_rows.append({
                "Step": e.step_id,
                "Action": e.action_taken,
                "Column": e.column or "Dataset",
                "Rows Affected": e.rows_affected,
                "Status": e.status,
                "Details": e.details
            })
        st.dataframe(pd.DataFrame(audit_rows), use_container_width=True)
    else:
        st.info("No audit logs recorded.")

    # Export & Download Center
    st.markdown("---")
    st.markdown("### 📥 Export & Download Center")
    d1, d2, d3 = st.columns(3)

    with d1:
        csv_bytes = convert_df_to_csv_bytes(cleaned_df)
        st.download_button(
            label="💾 Download Cleaned CSV",
            data=csv_bytes,
            file_name=f"cleaned_{dataset_name}",
            mime="text/csv",
            type="primary",
            use_container_width=True
        )

    with d2:
        md_report = audit_logger.generate_markdown_report(
            dataset_name=dataset_name,
            before_score=before_score,
            after_score=after_score,
            before_df=original_df,
            after_df=cleaned_df
        )
        st.download_button(
            label="📄 Download Audit Report (MD)",
            data=md_report.encode("utf-8"),
            file_name=f"cleaning_audit_report_{dataset_name}.md",
            mime="text/markdown",
            use_container_width=True
        )

    with d3:
        json_log = audit_logger.to_json()
        st.download_button(
            label="📋 Download Audit Log (JSON)",
            data=json_log.encode("utf-8"),
            file_name=f"cleaning_audit_log_{dataset_name}.json",
            mime="application/json",
            use_container_width=True
        )
