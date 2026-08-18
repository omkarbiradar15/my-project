"""
Page 5: Cleaning Engine Execution View.
Executes approved deterministic Pandas transformations and provides step-by-step progress feedback.
"""
from typing import Dict, List, Any, Optional
import streamlit as st
import pandas as pd
from src.cleaning_engine import CleaningEngine, CleaningStepResult
from src.audit_logger import AuditLogger


def render_cleaning(
    df: pd.DataFrame,
    approved_actions: List[Dict[str, Any]],
    cleaning_engine: CleaningEngine,
    audit_logger: AuditLogger
) -> Optional[pd.DataFrame]:
    """
    Render cleaning execution panel.
    Returns cleaned DataFrame if transformations were successfully applied.
    """
    st.subheader("🧹 Cleaning Engine Execution")
    st.markdown("Review the queued deterministic transformations and execute them on the dataset.")

    if not approved_actions:
        st.warning("⚠️ No cleaning operations are currently approved. Please visit the **AI Recommendations** tab to approve fixes.")
        return None

    # Operations queued summary table
    st.markdown(f"#### Queued Operations ({len(approved_actions)})")
    queue_data = []
    for idx, act in enumerate(approved_actions, 1):
        queue_data.append({
            "#": idx,
            "Target Column": act.get("column") or "Whole Dataset",
            "Action": act.get("recommended_action", ""),
            "Severity": act.get("severity", "").upper(),
            "Title": act.get("title", "")
        })
    st.dataframe(pd.DataFrame(queue_data), use_container_width=True)

    st.markdown("---")

    # Execution controls
    c_exec, c_undo, c_space = st.columns([1.5, 1, 2])
    
    with c_exec:
        apply_btn = st.button("🚀 Apply Selected Fixes", type="primary", use_container_width=True)

    with c_undo:
        undo_btn = st.button("↩️ Rollback to Previous", use_container_width=True)

    if undo_btn:
        prev_df = cleaning_engine.rollback()
        if prev_df is not None:
            st.session_state["cleaned_df"] = prev_df
            st.session_state["cleaning_executed"] = True
            st.success("✅ Successfully rolled back to previous dataset state.")
            st.rerun()
        else:
            st.info("No prior snapshots available in rollback history.")

    if apply_btn:
        progress_bar = st.progress(0, text="Initializing deterministic cleaning engine...")
        status_box = st.empty()

        with st.spinner("Applying deterministic Pandas transformations..."):
            audit_logger.clear()
            cleaned_df, step_results = cleaning_engine.execute_pipeline(df, approved_actions)

            # Record audit logs for each result
            for i, (act, res) in enumerate(zip(approved_actions, step_results)):
                audit_logger.log_step(
                    issue_type=act.get("issue_type", "cleaning"),
                    column=act.get("column"),
                    action=act.get("recommended_action", ""),
                    step_result=res,
                    reason=act.get("reason", "")
                )
                progress_bar.progress((i + 1) / len(approved_actions), text=f"Completed {res.action_name} on {res.column or 'dataset'}")

        progress_bar.empty()
        status_box.success(f"🎉 Successfully applied {len(step_results)} cleaning transformations!")

        # Persist cleaned dataset and flag in session state
        st.session_state["cleaned_df"] = cleaned_df
        st.session_state["cleaning_executed"] = True

        # Display execution log
        st.markdown("#### Execution Summary Log")
        for res in step_results:
            icon = "✅" if res.success else "❌"
            col_str = f"on `[{res.column}]`" if res.column else ""
            st.markdown(f"- {icon} **`{res.action_name}`** {col_str}: {res.details}")

        st.info("👉 Head to the **Results & Reports** tab to inspect before/after score improvements and download the cleaned CSV.")
        return cleaned_df

    if st.session_state.get("cleaning_executed", False) and "cleaned_df" in st.session_state:
        return st.session_state["cleaned_df"]

    return None
