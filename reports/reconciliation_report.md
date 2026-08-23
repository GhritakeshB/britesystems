# Reconciliation Report — Supplementary Export Integration

## 1. Executive Summary Table

| Metric | Count |
| :--- | ---: |
| Records in original raw export | 2530 |
| Records in supplementary export | 1820 |
| Deduplicated original records | 2500 |
| Deduplicated supplementary records | 1800 |
| **Unique records after reconciliation** | **3700** |
| Overlapping records | 600 |
| Exact matches | 461 |
| Conflicting records | 139 |
| Original values retained | 0 |
| Supplementary values retained | 142 |
| Records requiring manual review | 0 |

## 2. Reconciliation Strategy Rationale
- **Matching Key**: `case_id` $\leftrightarrow$ `ticket_ref`.
- **Precedence Rule**: For records with differing status/closure dates, Supplementary Export values (14 Jan 2026) were prioritized because they reflect system updates occurring after the original legacy export cut-off.
- **Audit Preservation**: Raw files were preserved unchanged. All reconciliation decisions are logged in `data/audit/reconciliation_conflicts.csv`.
