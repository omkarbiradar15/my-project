"""
Plotly interactive visualization generator for Data Quality Assistant.
"""
from typing import Dict, List, Any, Optional
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from src.profiler import DatasetProfile
from src.quality_score import QualityScoreReport
from src.issue_detector import DetectedIssue


DARK_THEME_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter, sans-serif", color="#E2E8F0"),
    margin=dict(l=20, r=20, t=40, b=20),
)


def plot_quality_gauge(score: float, title: str = "Data Quality Score") -> go.Figure:
    """Create a premium semi-circular gauge chart for Quality Score."""
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': f"<b>{title}</b>", 'font': {'size': 18, 'color': '#F8FAFC'}},
        number={'suffix': "/100", 'font': {'size': 32, 'color': '#60A5FA', 'family': "Inter"}},
        gauge={
            'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "#475569"},
            'bar': {'color': "#60A5FA", 'thickness': 0.25},
            'bgcolor': "rgba(30, 41, 59, 0.5)",
            'borderwidth': 0,
            'steps': [
                {'range': [0, 50], 'color': 'rgba(239, 68, 68, 0.25)'},
                {'range': [50, 75], 'color': 'rgba(234, 179, 8, 0.25)'},
                {'range': [75, 90], 'color': 'rgba(59, 130, 246, 0.25)'},
                {'range': [90, 100], 'color': 'rgba(34, 197, 94, 0.25)'}
            ],
            'threshold': {
                'line': {'color': "#34D399", 'width': 3},
                'thickness': 0.8,
                'value': 90
            }
        }
    ))
    fig.update_layout(**DARK_THEME_LAYOUT, height=240)
    return fig


def plot_missing_values_bar(profile: DatasetProfile) -> Optional[go.Figure]:
    """Create bar chart showing missing value percentage per column."""
    col_names = []
    missing_pcts = []
    missing_counts = []

    for name, col in profile.columns.items():
        if col.missing_count > 0:
            col_names.append(name)
            missing_pcts.append(col.missing_percentage)
            missing_counts.append(col.missing_count)

    if not col_names:
        return None

    # Sort descending
    sorted_data = sorted(zip(col_names, missing_pcts, missing_counts), key=lambda x: x[1], reverse=True)
    cols, pcts, counts = zip(*sorted_data)

    colors = ['#EF4444' if p > 30 else '#F97316' if p > 10 else '#FBBF24' for p in pcts]

    fig = go.Figure(data=[
        go.Bar(
            x=cols,
            y=pcts,
            text=[f"{p:.1f}% ({c})" for p, c in zip(pcts, counts)],
            textposition="auto",
            marker=dict(color=colors, line=dict(color='rgba(255,255,255,0.1)', width=1)),
            hoverinfo="x+y+text"
        )
    ])
    fig.update_layout(
        **DARK_THEME_LAYOUT,
        title="<b>Missing Values per Column (%)</b>",
        xaxis_title="Column",
        yaxis_title="Missing Percentage (%)",
        yaxis=dict(range=[0, max(max(pcts) * 1.2, 10)], gridcolor="rgba(255,255,255,0.06)"),
        xaxis=dict(gridcolor="rgba(255,255,255,0.06)"),
        height=300
    )
    return fig


def plot_quality_dimensions_radar(
    before_report: QualityScoreReport,
    after_report: Optional[QualityScoreReport] = None
) -> go.Figure:
    """Create a radar chart comparing quality dimensions before and after cleaning."""
    categories = list(before_report.dimensions.keys())
    before_vals = [d.score for d in before_report.dimensions.values()]

    fig = go.Figure()

    fig.add_trace(go.Scatterpolar(
        r=before_vals + [before_vals[0]],
        theta=categories + [categories[0]],
        fill='toself',
        fillcolor='rgba(239, 68, 68, 0.2)',
        line=dict(color='#F87171', width=2),
        name='Before Cleaning'
    ))

    if after_report:
        after_vals = [d.score for d in after_report.dimensions.values()]
        fig.add_trace(go.Scatterpolar(
            r=after_vals + [after_vals[0]],
            theta=categories + [categories[0]],
            fill='toself',
            fillcolor='rgba(52, 211, 153, 0.25)',
            line=dict(color='#34D399', width=2),
            name='After Cleaning'
        ))

    fig.update_layout(
        **DARK_THEME_LAYOUT,
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 100], gridcolor="rgba(255,255,255,0.1)", linecolor="rgba(255,255,255,0.1)"),
            angularaxis=dict(gridcolor="rgba(255,255,255,0.1)", linecolor="rgba(255,255,255,0.1)"),
            bgcolor="rgba(30, 41, 59, 0.3)"
        ),
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5),
        title="<b>Quality Dimensions Radar (0–100%)</b>",
        height=340
    )
    return fig


def plot_column_types_donut(profile: DatasetProfile) -> go.Figure:
    """Donut chart showing distribution of inferred data types."""
    type_counts: Dict[str, int] = {}
    for col in profile.columns.values():
        t = col.inferred_type.capitalize()
        type_counts[t] = type_counts.get(t, 0) + 1

    labels = list(type_counts.keys())
    values = list(type_counts.values())

    palette = ['#60A5FA', '#34D399', '#A78BFA', '#FBBF24', '#F472B6', '#38BDF8']

    fig = go.Figure(data=[
        go.Pie(
            labels=labels,
            values=values,
            hole=0.55,
            marker=dict(colors=palette[:len(labels)], line=dict(color='rgba(15,23,42,0.8)', width=2)),
            textinfo="label+percent"
        )
    ])
    fig.update_layout(
        **DARK_THEME_LAYOUT,
        title="<b>Column Semantic Types</b>",
        showlegend=False,
        height=260
    )
    return fig


def plot_issue_severity_distribution(issues: List[DetectedIssue]) -> go.Figure:
    """Horizontal bar chart of detected issues by severity."""
    sev_counts = {"Critical": 0, "High": 0, "Medium": 0, "Low": 0}
    for i in issues:
        s = i.severity.capitalize()
        if s in sev_counts:
            sev_counts[s] += 1

    severities = list(sev_counts.keys())
    counts = list(sev_counts.values())
    colors = ['#EF4444', '#F97316', '#EAB308', '#3B82F6']

    fig = go.Figure(data=[
        go.Bar(
            x=counts,
            y=severities,
            orientation='h',
            marker=dict(color=colors, line=dict(color='rgba(255,255,255,0.1)', width=1)),
            text=counts,
            textposition="auto"
        )
    ])
    fig.update_layout(
        **DARK_THEME_LAYOUT,
        title="<b>Issues by Severity Level</b>",
        xaxis_title="Issue Count",
        yaxis=dict(autorange="reversed", gridcolor="rgba(255,255,255,0.06)"),
        xaxis=dict(gridcolor="rgba(255,255,255,0.06)"),
        height=260
    )
    return fig


def plot_outlier_box(df: pd.DataFrame, col_name: str) -> Optional[go.Figure]:
    """Box plot for outlier inspection in a specific numerical column."""
    if col_name not in df.columns:
        return None

    clean_num = pd.to_numeric(
        df[col_name].astype(str).str.replace(r"[\$,%]", "", regex=True).str.strip(),
        errors="coerce"
    ).dropna()

    if clean_num.empty:
        return None

    fig = go.Figure()
    fig.add_trace(go.Box(
        y=clean_num,
        name=col_name,
        boxpoints='outliers',
        jitter=0.3,
        pointpos=-1.8,
        marker=dict(color='#F87171', size=6, line=dict(color='rgba(255,255,255,0.2)', width=1)),
        line=dict(color='#60A5FA', width=2),
        fillcolor='rgba(59, 130, 246, 0.2)'
    ))
    fig.update_layout(
        **DARK_THEME_LAYOUT,
        title=f"<b>Outlier Box Plot: {col_name}</b>",
        yaxis_title=col_name,
        yaxis=dict(gridcolor="rgba(255,255,255,0.06)"),
        height=320
    )
    return fig
