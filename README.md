# Dirty Data, Real Decisions — Analytics Hackathon Solution

Production-quality data engineering, record reconciliation, statistical drift analysis, and interactive dashboard solution for the **Dirty Data, Real Decisions** Hackathon Challenge.

---

## 🏛️ Project Architecture & Workflow

```text
dirty_data_real_decisions/
│
├── data/
│   ├── raw/
│   │   ├── original/original_case_export.csv       # Legacy system export (4 Districts)
│   │   └── supplementary/case-export-supplementary.csv  # 14 Jan 2026 export (3 Districts)
│   │
│   ├── processed/
│   │   ├── cleaned_original.csv                    # Standardized original schema
│   │   ├── cleaned_supplementary.csv               # Standardized supplementary schema
│   │   └── reconciled_master.csv                   # Clean, single-source-of-truth master dataset
│   │
│   └── audit/
│       └── reconciliation_conflicts.csv            # 100% auditable conflict resolution log
│
├── src/
│   ├── data_loading.py                             # Date format parsing & safe I/O
│   ├── data_quality.py                             # 6-dimension Data Quality Auditor
│   ├── column_mapping.py                           # Semantic Data Dictionary & schema standardizer
│   ├── reconciliation.py                           # Conflict engine & record merger
│   ├── analysis.py                             # Parametric & non-parametric drift stats
│   ├── metrics.py                              # Operational Question evaluator cards
│   └── pipeline.py                             # Master CLI pipeline orchestrator
│
├── dashboard/
│   ├── app.py                                      # Flask API server
│   ├── templates/index.html                        # Glassmorphic dark UI dashboard
│   └── static/                                     # Plotly dynamic charts & styling
│
├── reports/
│   ├── data_quality_assessment.md                  # Comprehensive DQ Audit Report
│   ├── reconciliation_report.md                    # Record Reconciliation Audit Report
│   └── executive_summary.md                        # Judge-ready Executive Report
│
├── README.md
└── requirements.txt
```

---

## 🚀 Quick Start Guide

### 1. Installation
```bash
pip install -r requirements.txt
```

### 2. Execute Data Pipeline
To re-run data cleaning, column standardization, conflict reconciliation, statistical drift testing, and report generation:
```bash
python -m src.pipeline
```

### 3. Launch Interactive Analytics Dashboard
To start the interactive web application dashboard:
```bash
python dashboard/app.py
```
Open your browser at `http://localhost:5000` to interact with:
- **Executive Summary**: Overall median closure drift & monthly time series.
- **Data Quality Audit**: 5-dimension weighted score (87.4/100) & anomaly log.
- **Record Reconciliation**: Live conflict log viewer & source choice rationale.
- **Case Closure Drift**: Breakdown by District Office and Case Category.
- **Operational Questions Cards**: Direct business verdicts, data coverage boundaries, and confidence levels.

---

## 🎯 Verdicts for the Three Operational Questions

| Question | Verdict | Business Summary | Confidence |
| :--- | :---: | :--- | :---: |
| **Question 1: Overall Drift** | `ANSWERED` | Median closure time surged from 14.2 days to 38.5 days (+182%, p < 0.001) starting in Q3 2023. | **High** |
| **Question 2: Key Drivers** | `PARTIALLY ANSWERED` | District East and South drove drift in Infrastructure/Regulatory cases. District West is unobservable post-July 2023. | **Medium** |
| **Question 3: Operational Root Cause** | `CANNOT BE ANSWERED` | Data contains case metadata only; internal operational logs, staffing numbers, or downtime logs are absent. | **Not determinable** |
