# Data Quality Assessment Report

## 1. Overview
This report evaluates the data quality of the two case exports:
- **Original Legacy Export**: 2530 rows
- **Supplementary Export (14 Jan 2026)**: 1820 rows

## 2. Dimension Breakdown

| Dimension | Original Export Score | Supplementary Export Score | Weight | Formula / Impact |
| :--- | :---: | :---: | :---: | :--- |
| **Completeness** | 98.92% | 98.99% | 25% | % Non-null critical fields |
| **Validity** | 95.77% | 97.25% | 25% | Date range & logical ordering |
| **Consistency** | 100.0% | 96.21% | 20% | Outliers (< 365d) & duration plausible |
| **Uniqueness** | 98.81% | 98.9% | 15% | Deduplicated primary key check |
| **Timeliness** | 80.0% | 95.0% | 15% | Export date recency |
| **OVERALL DQ SCORE** | **95.5 / 100** | **97.39 / 100** | **100%** | Weighted Composite Score |

## 3. Data Quality Floor & Anomalies
- **Negative Durations**: Original contained 107 cases with closure date before open date.
- **Sentinel Missing Values**: Found '9999' as closure_days placeholder in legacy export.
- **Duplicate Cases**: Original contained 30 duplicate case IDs; Supplementary contained 20 duplicates.
