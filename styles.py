"""
Custom CSS design system and theme styles for AI-Powered Data Cleaning Assistant.
"""

CUSTOM_CSS = """
<style>
/* -------------------------------------------------------------
   Typography and Base Styling
   ------------------------------------------------------------- */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;600&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}

code, pre {
    font-family: 'JetBrains+Mono', monospace !important;
}

/* -------------------------------------------------------------
   Hero Header & Banner
   ------------------------------------------------------------- */
.hero-header {
    background: linear-gradient(135deg, rgba(30, 41, 59, 0.95) 0%, rgba(15, 23, 42, 0.98) 100%);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 16px;
    padding: 24px 28px;
    margin-bottom: 24px;
    box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.3), 0 8px 10px -6px rgba(0, 0, 0, 0.3);
    backdrop-filter: blur(12px);
}

.hero-title {
    font-size: 2.1rem;
    font-weight: 800;
    background: linear-gradient(135deg, #60A5FA 0%, #A78BFA 50%, #F472B6 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 6px;
    letter-spacing: -0.02em;
}

.hero-subtitle {
    color: #94A3B8;
    font-size: 1.0rem;
    margin-bottom: 0;
    line-height: 1.5;
}

/* -------------------------------------------------------------
   Modern Metric Cards
   ------------------------------------------------------------- */
.metric-card {
    background: rgba(30, 41, 59, 0.7);
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 14px;
    padding: 18px 20px;
    transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
    backdrop-filter: blur(8px);
}

.metric-card:hover {
    transform: translateY(-2px);
    border-color: rgba(96, 165, 250, 0.4);
    box-shadow: 0 12px 20px -8px rgba(0, 0, 0, 0.4);
}

.metric-label {
    font-size: 0.82rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: #94A3B8;
    margin-bottom: 6px;
}

.metric-value {
    font-size: 1.85rem;
    font-weight: 700;
    color: #F8FAFC;
    line-height: 1.2;
}

.metric-delta-positive {
    font-size: 0.85rem;
    font-weight: 600;
    color: #34D399;
    margin-top: 4px;
}

.metric-delta-negative {
    font-size: 0.85rem;
    font-weight: 600;
    color: #F87171;
    margin-top: 4px;
}

/* -------------------------------------------------------------
   Severity Badges & Tags
   ------------------------------------------------------------- */
.badge-critical {
    background: rgba(239, 68, 68, 0.15);
    color: #FCA5A5;
    border: 1px solid rgba(239, 68, 68, 0.35);
    padding: 3px 10px;
    border-radius: 9999px;
    font-size: 0.75rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    display: inline-block;
}

.badge-high {
    background: rgba(249, 115, 22, 0.15);
    color: #FDBA74;
    border: 1px solid rgba(249, 115, 22, 0.35);
    padding: 3px 10px;
    border-radius: 9999px;
    font-size: 0.75rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    display: inline-block;
}

.badge-medium {
    background: rgba(234, 179, 8, 0.15);
    color: #FDE047;
    border: 1px solid rgba(234, 179, 8, 0.35);
    padding: 3px 10px;
    border-radius: 9999px;
    font-size: 0.75rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    display: inline-block;
}

.badge-low {
    background: rgba(59, 130, 246, 0.15);
    color: #93C5FD;
    border: 1px solid rgba(59, 130, 246, 0.35);
    padding: 3px 10px;
    border-radius: 9999px;
    font-size: 0.75rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    display: inline-block;
}

.badge-clean {
    background: rgba(34, 197, 94, 0.15);
    color: #86EFAC;
    border: 1px solid rgba(34, 197, 94, 0.35);
    padding: 3px 10px;
    border-radius: 9999px;
    font-size: 0.75rem;
    font-weight: 700;
    display: inline-block;
}

/* -------------------------------------------------------------
   Recommendation Cards
   ------------------------------------------------------------- */
.rec-card {
    background: rgba(15, 23, 42, 0.75);
    border: 1px solid rgba(255, 255, 255, 0.09);
    border-radius: 12px;
    padding: 18px 22px;
    margin-bottom: 16px;
    transition: all 0.2s ease;
}

.rec-card:hover {
    border-color: rgba(96, 165, 250, 0.3);
    background: rgba(15, 23, 42, 0.9);
}

.rec-title {
    font-size: 1.05rem;
    font-weight: 700;
    color: #F8FAFC;
    margin-bottom: 6px;
}

.rec-desc {
    color: #CBD5E1;
    font-size: 0.92rem;
    line-height: 1.5;
    margin-bottom: 10px;
}

.rec-action-box {
    background: rgba(30, 41, 59, 0.6);
    border-left: 3px solid #60A5FA;
    padding: 10px 14px;
    border-radius: 4px 8px 8px 4px;
    margin: 8px 0;
    font-size: 0.88rem;
    color: #E2E8F0;
}

.rec-reason {
    color: #94A3B8;
    font-size: 0.85rem;
    margin-top: 6px;
    font-style: italic;
}

/* -------------------------------------------------------------
   Tab Navigation & Buttons
   ------------------------------------------------------------- */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background-color: rgba(15, 23, 42, 0.5);
    padding: 6px;
    border-radius: 12px;
    border: 1px solid rgba(255, 255, 255, 0.06);
}

.stTabs [data-baseweb="tab"] {
    border-radius: 8px;
    padding: 8px 16px;
    color: #94A3B8;
    font-weight: 600;
}

.stTabs [aria-selected="true"] {
    background: rgba(59, 130, 246, 0.2) !important;
    color: #60A5FA !important;
    border-bottom: 2px solid #60A5FA !important;
}

/* -------------------------------------------------------------
   Glassmorphic Containers & Callouts
   ------------------------------------------------------------- */
.glass-panel {
    background: rgba(30, 41, 59, 0.5);
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 14px;
    padding: 20px;
    backdrop-filter: blur(10px);
    margin-bottom: 20px;
}
</style>
"""


def apply_custom_css(st_module) -> None:
    """Inject custom styling into the Streamlit app."""
    st_module.markdown(CUSTOM_CSS, unsafe_allow_html=True)
