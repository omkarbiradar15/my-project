# 🧹 AI-Powered Data Cleaning Assistant

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Pandas](https://img.shields.io/badge/Pandas-2.0+-150458?style=for-the-badge&logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-1.3+-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white)](https://scikit-learn.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.30+-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Plotly](https://img.shields.io/badge/Plotly-5.18+-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)](https://plotly.com/)
[![Tests](https://img.shields.io/badge/Tests-20%20Passed-brightgreen?style=for-the-badge&logo=pytest&logoColor=white)](https://docs.pytest.org/)

An intelligent, explainable, and production-grade data cleaning system combining **rule-based inspection**, **statistical anomaly detection (IQR, Z-Score, Isolation Forest)**, **Large Language Model (LLM) reasoning**, and **deterministic Pandas transformations** with full audit logging and interactive Streamlit UI.

---

## 📌 1. Project Overview & Motivation

In modern data science and machine learning workflows, **data preparation and cleaning consume up to 80% of an engineer's time**. Real-world datasets routinely suffer from missing values, mixed data types (e.g., `$50,000` inside numeric columns), invalid dates, duplicate rows, whitespace pollution, inconsistent categories (`Male`, `male`, `M`), and extreme outliers.

### Core Philosophy: Safe AI Architecture
> **Critical Design Principle:** The LLM does **NOT** rewrite raw datasets directly.
>
> Instead, the application follows a strict safety architecture:
> $$\text{Dataset} \longrightarrow \text{Pandas Profiling} \longrightarrow \text{Anomaly Detection} \longrightarrow \text{LLM Reasoning} \longrightarrow \text{User Review/Approval} \longrightarrow \text{Deterministic Pandas Execution}$$
>
> This guarantees **reproducibility, safety, zero hallucination of data points, and transparent explainability**.

---

## 🚀 2. System Architecture

```text
                                  ┌────────────────────────┐
                                  │      CSV Dataset       │
                                  └───────────┬────────────┘
                                              │
                                              ▼
                        ┌──────────────────────────────────────────┐
                        │      Data Profiler (src/profiler.py)     │
                        │ - Semantic Types, Nulls, Skew, Statistics│
                        └─────────────────────┬────────────────────┘
                                              │
                     ┌────────────────────────┴────────────────────────┐
                     ▼                                                 ▼
   ┌───────────────────────────────────┐             ┌───────────────────────────────────┐
   │ Issue Detector (issue_detector.py)│             │ Anomaly Detector (anomaly_det.py) │
   │ - Missing, Dups, Mixed Types,     │             │ - IQR Bounds & Extreme Bounds     │
   │   Dates, Impossible Ranges        │             │ - Z-Score (|Z| > 3.0)             │
   └─────────────────┬─────────────────┘             │ - Scikit-Learn Isolation Forest   │
                     │                               └─────────────────┬─────────────────┘
                     └────────────────────────┬────────────────────────┘
                                              ▼
                        ┌──────────────────────────────────────────┐
                        │ Quality Score Engine (quality_score.py)  │
                        │ - Transparent 0–100 Score & 5 Dimensions │
                        └─────────────────────┬────────────────────┘
                                              │
                                              ▼
                        ┌──────────────────────────────────────────┐
                        │  AI Recommendation Engine (src/llm/)     │
                        │ - OpenAI / Google Gemini / Heuristic     │
                        │ - Generates Explainable Structured JSON  │
                        └─────────────────────┬────────────────────┘
                                              │
                                              ▼
                        ┌──────────────────────────────────────────┐
                        │    Streamlit UI Approval & Customization │
                        │ - Granular Approve/Reject & Parameters   │
                        └─────────────────────┬────────────────────┘
                                              │
                                              ▼
                        ┌──────────────────────────────────────────┐
                        │ Cleaning Engine (src/cleaning_engine.py) │
                        │ - Deterministic Vectorized Pandas Code   │
                        │ - Snapshot Rollback & Undo Support       │
                        └─────────────────────┬────────────────────┘
                                              │
                                              ▼
                        ┌──────────────────────────────────────────┐
                        │  Audit Logger & Report (audit_logger.py) │
                        │ - Before vs After Diff & Score Delta     │
                        │ - Cleaned CSV, Markdown & JSON Exporters │
                        └──────────────────────────────────────────┘
```

---

## ✨ 3. Key Features

### 🔍 A. Comprehensive Anomaly Checkpoints
1. **Missing Values**: Detects `NaN`, `None`, empty strings, whitespace, and placeholder strings (`N/A`, `null`, `?`, `-`). Recommends distribution-aware imputation (median for skewed/outlier data, mean for normal distributions, mode/constant for categoricals).
2. **Duplicate Detection**: Identifies exact duplicate rows and duplicate primary key collisions.
3. **Data-Type Inconsistencies**: Detects numeric columns polluted with currency symbols (`$`, `€`, `¥`), commas, or mixed string tokens.
4. **String & Whitespace Standardization**: Trims leading/trailing whitespace, collapses internal multiple spaces, and clusters inconsistent casing (e.g., `"Male"`, `"male"`, `"MALE"`, `"M"` $\rightarrow$ `"Male"`).
5. **Statistical Outlier Detection**:
   - **IQR Method**: $Q_1 - 1.5 \times \text{IQR}$ to $Q_3 + 1.5 \times \text{IQR}$.
   - **Z-Score**: Identifies entries where $|Z| > 3.0$.
   - **Isolation Forest**: Multi-dimensional unsupervised machine learning anomaly detection via Scikit-Learn.
   - Severity classification: *Potential Outlier*, *Strong Outlier*, and *Possible Data-Entry Error*.
6. **Impossible / Suspicious Domain Values**: Flags negative ages, age > 120, negative salaries, impossible percentages, and ratings exceeding standard scales.
7. **Date Normalization**: Standardizes mixed formats (`YYYY-MM-DD`, `DD/MM/YYYY`, timestamps) into standard ISO-8601 while handling unparseable or future dates.

### 💯 B. Transparent Data Quality Score (0–100)
Calculated dynamically across 5 weighted dimensions:
* **Completeness (25%)**: Penalized by missing cells.
* **Uniqueness (20%)**: Penalized by duplicate rows and primary key collisions.
* **Validity (20%)**: Penalized by unparseable types, bad dates, and impossible domain bounds.
* **Consistency (15%)**: Penalized by casing variations, whitespace, and symbol pollution.
* **Accuracy & Integrity (20%)**: Penalized by extreme outliers and data-entry errors.

$$\text{Data Quality Score} = 100 - (\text{Penalties}_{\text{missing}} + \text{Penalties}_{\text{duplicates}} + \text{Penalties}_{\text{validity}} + \text{Penalties}_{\text{consistency}} + \text{Penalties}_{\text{accuracy}})$$

### 🤖 C. Multi-Provider LLM Integration + Zero-Config Heuristic Engine
* **Rule-Based Heuristic Engine (Default)**: Works 100% offline with **zero API keys or setup required**.
* **OpenAI Integration**: Supports `gpt-4o-mini`, `gpt-4o`.
* **Google Gemini Integration**: Supports `gemini-2.5-flash`.
* **Graceful Degradation**: If an API call fails or times out, the system automatically falls back to deterministic intelligence without crashing.

### 📋 D. Full Audit Trail & Export Center
* Exports cleaned dataset as **CSV**.
* Generates downloadable executive **Markdown Data Quality & Audit Report**.
* Exports machine-readable **JSON Audit Trail**.

---

## 📁 4. Project Directory Structure

```text
ai-data-cleaning-assistant/
├── app.py                          # Streamlit application UI & Tab Router
├── requirements.txt                # Production dependencies
├── README.md                       # Complete documentation & Viva guide
├── .env.example                    # Environment template for API keys
├── .gitignore                      # Git ignore rules
│
├── config/
│   ├── __init__.py
│   └── settings.py                 # Configuration settings & thresholds
│
├── data/
│   ├── sample/
│   │   └── dirty_customers_dataset.csv  # 12+ anomaly demonstration dataset
│   ├── uploads/                    # Temporary upload cache
│   └── cleaned/                    # Cleaned export directory
│
├── src/
│   ├── __init__.py
│   ├── profiler.py                 # Column metadata, distributions & types
│   ├── issue_detector.py           # 7 deterministic issue detection modules
│   ├── anomaly_detector.py         # IQR, Z-Score, Scikit-Learn IsolationForest
│   ├── quality_score.py            # Transparent 0-100 scoring engine
│   ├── cleaning_engine.py          # Deterministic Pandas transformations
│   ├── audit_logger.py             # Audit trail tracking & report generator
│   └── llm/
│       ├── __init__.py
│       ├── client.py               # OpenAI, Gemini & Heuristic client
│       ├── prompts.py              # Structured prompt templates
│       └── parser.py               # JSON parser, sanitizer & validator
│
├── ui/
│   ├── __init__.py
│   ├── styles.py                   # Modern CSS design system & dark theme
│   ├── components.py               # Reusable metric cards, badges & cards
│   ├── visualizer.py               # Plotly charts (Gauges, Radar, Box, Donut)
│   ├── dashboard_view.py           # Tab 1: Executive Dashboard
│   ├── preview_view.py             # Tab 2: Dataset Preview & Schema Inspector
│   ├── analysis_view.py            # Tab 3: Detailed Diagnostic Quality Analysis
│   ├── recommendations_view.py     # Tab 4: AI Recommendations & Approvals
│   ├── cleaning_view.py            # Tab 5: Cleaning Engine Execution & Progress
│   └── results_view.py             # Tab 6: Results, Comparisons & Exports
│
├── utils/
│   ├── __init__.py
│   ├── validators.py               # File security & CSV safety checks
│   └── helpers.py                  # Formatting & export helpers
│
└── tests/
    ├── __init__.py
    ├── test_profiler.py            # Profiler unit tests
    ├── test_issue_detector.py      # Issue detector unit tests
    ├── test_anomaly_detector.py    # Statistical outlier unit tests
    ├── test_quality_score.py       # Quality scoring unit tests
    ├── test_cleaning_engine.py     # Pandas cleaning transformations unit tests
    └── test_llm_parser.py          # LLM JSON parser unit tests
```

---

## 🛠️ 5. Installation & Setup

### Prerequisites
* Python 3.11 or higher
* `pip` package manager

### Step 1: Clone or Navigate to Project Directory
```bash
cd "ai-data-cleaning-assistant"
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: (Optional) Configure Environment Variables
If you want to use OpenAI or Gemini API keys, copy `.env.example` to `.env`:
```bash
cp .env.example .env
```
Edit `.env` with your API keys:
```ini
LLM_PROVIDER=heuristic  # 'heuristic', 'openai', or 'gemini'
OPENAI_API_KEY=your_openai_key_here
GEMINI_API_KEY=your_gemini_key_here
```
> *Note: If no `.env` file is present, the app automatically runs in zero-key heuristic mode.*

---

## 🖥️ 6. How to Run the Application

Start the Streamlit web dashboard:
```bash
streamlit run app.py
```

The web application will launch in your browser at:
`http://localhost:8501`

---

## 🧪 7. Running Automated Tests

Run the full unit test suite with `pytest`:
```bash
python3 -m pytest tests/ -v
```

All 20 test cases will execute:
```text
tests/test_anomaly_detector.py::test_iqr_outlier_detection PASSED
tests/test_anomaly_detector.py::test_no_outlier_clean_data PASSED
tests/test_cleaning_engine.py::test_missing_imputation_median PASSED
tests/test_cleaning_engine.py::test_remove_duplicates PASSED
tests/test_cleaning_engine.py::test_standardize_strings PASSED
tests/test_cleaning_engine.py::test_currency_conversion PASSED
tests/test_cleaning_engine.py::test_category_mapping PASSED
tests/test_cleaning_engine.py::test_outlier_winsorization PASSED
tests/test_issue_detector.py::test_detect_duplicates PASSED
tests/test_issue_detector.py::test_detect_impossible_values PASSED
tests/test_issue_detector.py::test_detect_string_and_casing_issues PASSED
tests/test_issue_detector.py::test_detect_date_issues PASSED
tests/test_llm_parser.py::test_extract_json_from_markdown PASSED
tests/test_llm_parser.py::test_malformed_json_fallback PASSED
tests/test_profiler.py::test_profiler_basic_dimensions PASSED
tests/test_profiler.py::test_missing_value_inference PASSED
tests/test_profiler.py::test_semantic_type_inference PASSED
tests/test_profiler.py::test_empty_dataframe PASSED
tests/test_quality_score.py::test_perfect_quality_score PASSED
tests/test_quality_score.py::test_penalties_on_dirty_data PASSED
============================== 20 passed in 1.51s ==============================
```

---

## 🎓 8. Viva & Demonstration Q&A Guide

**Q1: Why not allow the LLM to directly write the cleaned CSV?**  
> *Answer:* Sending entire datasets directly to an LLM introduces severe risks: hallucinated values, non-reproducible outputs, high token costs, and data privacy leaks. Our architecture uses LLMs purely for **high-level diagnosis and recommendation generation**, while **deterministic, vectorized Pandas algorithms** perform the exact transformations under strict user supervision.

**Q2: How does the system decide between mean vs median imputation?**  
> *Answer:* The system evaluates skewness, variance, and the presence of outliers. If extreme values or skewness are detected, **median imputation** is selected because the median is resistant to extreme values ($50^{\text{th}}$ percentile). If the distribution is symmetrical, **mean imputation** is selected.

**Q3: How does the statistical outlier detector distinguish between data-entry errors and normal variance?**  
> *Answer:* We use IQR bounds ($Q_1 - 1.5 \times \text{IQR}$ to $Q_3 + 1.5 \times \text{IQR}$) and Z-Scores ($|Z| > 3.0$). Values exceeding extreme thresholds (e.g. $> 3 \times \text{IQR}$, $|Z| > 4$, or 20x the median like Age=999 or Salary=10,000,000) are classified as *Data-Entry Errors*, whereas values near the fence are tagged as *Potential Outliers* and handled via Winsorization.

**Q4: How does the 0–100 Data Quality Score work?**  
> *Answer:* It starts at 100 and applies weighted penalties based on mathematical ratios across 5 dimensions: Completeness (25%), Uniqueness (20%), Validity (20%), Consistency (15%), and Accuracy (20%). This provides a quantifiable before/after delta (e.g., $58.4 \rightarrow 94.2$ / 100).

---

## 📜 9. License
MIT License. Free for academic, educational, and commercial development.
