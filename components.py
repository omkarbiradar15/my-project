"""
Reusable UI component widgets for Streamlit interface.
"""
from typing import Optional, List, Dict, Any
import streamlit as st


def render_hero_banner(title: str, subtitle: str, badge: Optional[str] = None) -> None:
    """Render the top hero header banner."""
    badge_html = f'<span class="badge-clean" style="margin-left: 12px; vertical-align: middle;">{badge}</span>' if badge else ""
    st.markdown(
        f"""
        <div class="hero-header">
            <div class="hero-title">{title} {badge_html}</div>
            <div class="hero-subtitle">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_metric_card(label: str, value: str, delta: Optional[str] = None, is_positive: bool = True) -> None:
    """Render an aesthetically pleasing metric card."""
    delta_html = ""
    if delta:
        delta_class = "metric-delta-positive" if is_positive else "metric-delta-negative"
        delta_html = f'<div class="{delta_class}">{delta}</div>'

    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            {delta_html}
        </div>
        """,
        unsafe_allow_html=True
    )


def get_severity_badge_html(severity: str) -> str:
    """Return HTML markup for a colored severity badge."""
    sev = str(severity).lower()
    if sev == "critical":
        return '<span class="badge-critical">Critical</span>'
    elif sev == "high":
        return '<span class="badge-high">High</span>'
    elif sev == "medium":
        return '<span class="badge-medium">Medium</span>'
    elif sev == "low":
        return '<span class="badge-low">Low</span>'
    return f'<span class="badge-clean">{severity}</span>'


def render_issue_card(
    issue_id: str,
    title: str,
    severity: str,
    column: Optional[str],
    description: str,
    action: str,
    reason: str,
    confidence: float,
    affected_count: int
) -> None:
    """Render an individual issue recommendation card."""
    badge = get_severity_badge_html(severity)
    col_str = f" <b>Column:</b> <code>{column}</code> | " if column else ""
    conf_pct = int(confidence * 100) if confidence <= 1.0 else int(confidence)

    st.markdown(
        f"""
        <div class="rec-card">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                <div class="rec-title">{title}</div>
                <div>{badge}</div>
            </div>
            <div style="color: #94A3B8; font-size: 0.85rem; margin-bottom: 8px;">
                {col_str} <b>Affected:</b> {affected_count} entries | <b>Confidence:</b> {conf_pct}%
            </div>
            <div class="rec-desc">{description}</div>
            <div class="rec-action-box">
                <b>Recommended Fix:</b> <code>{action}</code>
            </div>
            <div class="rec-reason">💡 <b>Reason:</b> {reason}</div>
        </div>
        """,
        unsafe_allow_html=True
    )
