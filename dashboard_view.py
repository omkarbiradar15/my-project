"""
Page 1: Executive Dashboard View.
Provides high-level dataset health metrics, quality score gauge, and problem summaries.
"""
from typing import Dict, List, Any
import streamlit as st
from src.profiler import DatasetProfile
from src.quality_score import QualityScoreReport
from src.issue_detector import DetectedIssue
from ui.components import render_hero_banner, render_metric_card
from ui.visualizer import plot_quality_gauge, plot_missing_values_bar, plot_column_types_donut, plot_issue_severity_distribution


def render_dashboard(
    dataset_name: str,
    profile: DatasetProfile,
    score_report: QualityScoreReport,
    issues: List[DetectedIssue]
) -> None:
    """Render the dashboard overview page."""
    render_hero_banner(
        title="AI-Powered Data Cleaning Assistant",
        subtitle=f"Automated quality inspection, statistical anomaly detection, and explainable AI cleaning for <b>{dataset_name}</b>",
        badge=f"Grade {score_report.grade}"
    )

    # Top Metric Cards (Row 1)
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        render_metric_card("Total Records", f"{profile.row_count:,}", f"{profile.column_count} columns")
    with col2:
        missing_count = profile.total_missing_cells
        missing_pct = profile.total_missing_percentage
        render_metric_card("Missing Cells", f"{missing_count:,}", f"{missing_pct:.1f}% total cells", is_positive=(missing_count == 0))
    with col3:
        dup_count = profile.duplicate_rows_count
        render_metric_card("Duplicate Rows", f"{dup_count:,}", f"{profile.duplicate_rows_percentage:.1f}% duplicated", is_positive=(dup_count == 0))
    with col4:
        actionable_issues = len(issues)
        crit_count = sum(1 for i in issues if i.severity == "critical")
        render_metric_card("Actionable Issues", f"{actionable_issues}", f"{crit_count} critical", is_positive=(crit_count == 0))

    st.markdown("<div style='margin-top: 24px;'></div>", unsafe_allow_html=True)

    # Middle Charts (Row 2: Quality Gauge + Types Donut + Issues by Severity)
    c_gauge, c_types, c_sev = st.columns([1.2, 1, 1])
    with c_gauge:
        st.plotly_chart(plot_quality_gauge(score_report.overall_score), use_container_width=True)
        st.caption(f"ℹ️ {score_report.formula_explanation}")

    with c_types:
        st.plotly_chart(plot_column_types_donut(profile), use_container_width=True)

    with c_sev:
        st.plotly_chart(plot_issue_severity_distribution(issues), use_container_width=True)

    # Missing values distribution bar chart (if any missing values)
    missing_bar = plot_missing_values_bar(profile)
    if missing_bar:
        st.markdown("<div style='margin-top: 16px;'></div>", unsafe_allow_html=True)
        st.plotly_chart(missing_bar, use_container_width=True)
