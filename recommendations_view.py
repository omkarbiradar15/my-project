"""
Page 4: AI Recommendations & Approval Center.
Presents structured AI recommendations with granular Approve/Reject controls.
"""
from typing import Dict, List, Any
import streamlit as st
from ui.components import get_severity_badge_html


def render_recommendations(
    recommendations: List[Dict[str, Any]],
    llm_summary: str,
    quality_assessment: str
) -> List[Dict[str, Any]]:
    """
    Render AI recommendations page and manage approval state in session.
    Returns the list of currently approved recommendation dictionaries.
    """
    st.subheader("🤖 AI Data Cleaning Recommendations")
    st.markdown("Review explainable AI/heuristic recommendations, customize transformation parameters, and approve fixes.")

    # High-level assessment card
    st.markdown(
        f"""
        <div class="glass-panel">
            <div style="font-weight: 700; font-size: 1.1rem; color: #60A5FA; margin-bottom: 6px;">
                AI Dataset Health Summary — Assessment: <b>{quality_assessment}</b>
            </div>
            <div style="color: #CBD5E1; font-size: 0.95rem; line-height: 1.5;">
                {llm_summary}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    if not recommendations:
        st.info("No recommendations needed. The dataset is already clean!")
        return []

    # Batch Action Buttons
    c_btn1, c_btn2, c_btn3, c_space = st.columns([1, 1, 1.2, 2])
    with c_btn1:
        if st.button("✅ Approve All", use_container_width=True):
            for rec in recommendations:
                st.session_state[f"appr_{rec['issue_id']}"] = True
            st.rerun()

    with c_btn2:
        if st.button("❌ Reject All", use_container_width=True):
            for rec in recommendations:
                st.session_state[f"appr_{rec['issue_id']}"] = False
            st.rerun()

    with c_btn3:
        if st.button("⚡ Approve Critical Only", use_container_width=True):
            for rec in recommendations:
                is_crit = rec.get("severity", "").lower() in ["critical", "high"]
                st.session_state[f"appr_{rec['issue_id']}"] = is_crit
            st.rerun()

    st.markdown("<div style='margin-top: 16px;'></div>", unsafe_allow_html=True)

    approved_list: List[Dict[str, Any]] = []

    for idx, rec in enumerate(recommendations):
        issue_id = rec.get("issue_id", f"rec_{idx}")
        key_name = f"appr_{issue_id}"
        
        # Initialize default approval in session state if not set
        if key_name not in st.session_state:
            st.session_state[key_name] = rec.get("approved_by_default", True)

        sev_badge = get_severity_badge_html(rec.get("severity", "medium"))
        conf_pct = int(float(rec.get("confidence", 0.9)) * 100)
        col_name = rec.get("column") or "Entire Dataset"

        with st.container():
            c_check, c_body = st.columns([0.08, 0.92])
            with c_check:
                is_approved = st.checkbox(
                    "Approve",
                    key=key_name,
                    label_visibility="collapsed"
                )

            with c_body:
                st.markdown(
                    f"""
                    <div class="rec-card" style="border-left: 4px solid {'#34D399' if is_approved else '#64748B'};">
                        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px;">
                            <div class="rec-title">{rec.get('title', 'Transformation')}</div>
                            <div>{sev_badge}</div>
                        </div>
                        <div style="color: #94A3B8; font-size: 0.85rem; margin-bottom: 8px;">
                            <b>Column:</b> <code>{col_name}</code> | <b>Issue Type:</b> <code>{rec.get('issue_type', 'quality')}</code> | <b>Confidence:</b> {conf_pct}%
                        </div>
                        <div class="rec-desc">{rec.get('description', '')}</div>
                        <div class="rec-action-box">
                            <b>Proposed Transformation:</b> <code>{rec.get('recommended_action', '')}</code>
                            {f" | Parameters: <code>{rec.get('action_parameters')}</code>" if rec.get('action_parameters') else ""}
                        </div>
                        <div class="rec-reason">💡 <b>Reasoning:</b> {rec.get('reason', '')}</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            if is_approved:
                approved_list.append(rec)

    # Summary footer
    st.markdown("---")
    st.info(f"📋 **{len(approved_list)} of {len(recommendations)}** cleaning operations currently approved for execution.")

    return approved_list
