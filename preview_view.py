"""
Page 2: Dataset Preview and Schema Inspector.
Allows exploring raw dataset records, column schemas, data types, and distributions.
"""
from typing import Dict, Any
import streamlit as st
import pandas as pd
from src.profiler import DatasetProfile


def render_preview(df: pd.DataFrame, profile: DatasetProfile) -> None:
    """Render the Dataset Preview tab."""
    st.subheader("🔍 Dataset Inspection & Schema Preview")
    st.markdown("Inspect raw data records, column data types, unique distributions, and sample values.")

    # Control bar: Preview mode selector & row limiter
    c_mode, c_rows = st.columns([2, 1])
    with c_mode:
        preview_mode = st.radio(
            "Preview Mode",
            ["Head (First Rows)", "Tail (Last Rows)", "Entire Dataset", "Column Schema Table"],
            horizontal=True
        )
    with c_rows:
        num_rows = st.slider("Display Rows", min_value=5, max_value=min(100, max(5, len(df))), value=10)

    if preview_mode == "Head (First Rows)":
        st.dataframe(df.head(num_rows), use_container_width=True)
    elif preview_mode == "Tail (Last Rows)":
        st.dataframe(df.tail(num_rows), use_container_width=True)
    elif preview_mode == "Entire Dataset":
        st.dataframe(df, use_container_width=True)
    else:
        # Schema table
        schema_rows = []
        for col_name, col_prof in profile.columns.items():
            schema_rows.append({
                "Column Name": col_name,
                "Inferred Type": col_prof.inferred_type.capitalize(),
                "Raw Dtype": col_prof.raw_dtype,
                "Missing Values": f"{col_prof.missing_count} ({col_prof.missing_percentage:.1f}%)",
                "Unique Values": f"{col_prof.unique_count} ({col_prof.unique_ratio * 100:.1f}%)",
                "Is Unique ID": "✅ Yes" if col_prof.is_unique_identifier else "No",
                "Sample Values": ", ".join(str(v) for v in col_prof.sample_values[:3])
            })
        st.dataframe(pd.DataFrame(schema_rows), use_container_width=True)

    # Detailed Column Inspector Drilldown
    st.markdown("---")
    st.subheader("🔬 Detailed Column Drilldown")
    selected_col = st.selectbox("Select a column to inspect in detail:", list(df.columns))

    if selected_col and selected_col in profile.columns:
        col_prof = profile.columns[selected_col]
        d1, d2, d3, d4 = st.columns(4)
        d1.metric("Semantic Type", col_prof.inferred_type.capitalize())
        d2.metric("Missing Count", f"{col_prof.missing_count} ({col_prof.missing_percentage:.1f}%)")
        d3.metric("Distinct Values", f"{col_prof.unique_count}")
        d4.metric("Memory Usage", f"{df[selected_col].memory_usage(deep=True)/1024:.1f} KB")

        if col_prof.inferred_type == "numeric":
            st.markdown("#### Numerical Distribution Summary")
            stat_df = pd.DataFrame([{
                "Min": col_prof.min_value,
                "Q25 (25%)": col_prof.q25,
                "Median (50%)": col_prof.median_value,
                "Mean": col_prof.mean_value,
                "Q75 (75%)": col_prof.q75,
                "Max": col_prof.max_value,
                "Std Dev": col_prof.std_value
            }])
            st.dataframe(stat_df, use_container_width=True)

        elif col_prof.top_values:
            st.markdown("#### Top Categorical Frequencies")
            freq_df = pd.DataFrame(col_prof.top_values)
            st.dataframe(freq_df, use_container_width=True)
