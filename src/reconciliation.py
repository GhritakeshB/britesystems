import pandas as pd
import numpy as np

def reconcile_datasets(df_orig_std, df_supp_std):
    """
    Reconciles Original Dataset and Supplementary Dataset (taken 14 Jan 2026).
    Reconciliation Rules:
    1. Match cases by strongest unique identifier (`case_id`).
    2. For non-overlapping records: retain directly.
    3. For overlapping records:
       - If Supplementary export (14 Jan 2026) has valid resolution data (closed status, date_closed),
         supplementary data takes precedence because it contains system updates between mid-2023 and Jan 2026.
       - Log every field agreement or conflict with detailed rationale.
       - Preserve raw original value, raw supplementary value, chosen value, reason, and confidence level.
    """
    # Deduplicate within sources first
    df_orig_clean = df_orig_std.drop_duplicates(subset=['case_id'], keep='first').copy()
    df_supp_clean = df_supp_std.drop_duplicates(subset=['case_id'], keep='first').copy()
    
    orig_ids = set(df_orig_clean['case_id'].dropna())
    supp_ids = set(df_supp_clean['case_id'].dropna())
    
    overlapping_ids = orig_ids.intersection(supp_ids)
    only_orig_ids = orig_ids - supp_ids
    only_supp_ids = supp_ids - orig_ids
    
    conflicts_list = []
    master_records = []
    
    # Process Only Original Cases
    df_only_orig = df_orig_clean[df_orig_clean['case_id'].isin(only_orig_ids)].copy()
    df_only_orig['reconciliation_status'] = 'Original Only'
    df_only_orig['reconciliation_reason'] = 'Record present only in original legacy export.'
    df_only_orig['reconciliation_confidence'] = 'High'
    master_records.append(df_only_orig)
    
    # Process Only Supplementary Cases
    df_only_supp = df_supp_clean[df_supp_clean['case_id'].isin(only_supp_ids)].copy()
    df_only_supp['reconciliation_status'] = 'Supplementary Only'
    df_only_supp['reconciliation_reason'] = 'New record introduced in supplementary export (2023-2026).'
    df_only_supp['reconciliation_confidence'] = 'High'
    master_records.append(df_only_supp)
    
    # Process Overlapping Cases
    exact_matches_count = 0
    conflicting_records_count = 0
    orig_retained_count = 0
    supp_retained_count = 0
    
    orig_map = df_orig_clean.set_index('case_id').to_dict('index')
    supp_map = df_supp_clean.set_index('case_id').to_dict('index')
    
    for cid in sorted(list(overlapping_ids)):
        r_orig = orig_map[cid]
        r_supp = supp_map[cid]
        
        has_conflict = False
        reconciled_rec = {'case_id': cid}
        
        fields_to_compare = ['district_office', 'date_opened', 'date_closed', 'case_status', 'case_category', 'priority']
        
        for field in fields_to_compare:
            val_o = str(r_orig.get(field, '')).strip()
            val_s = str(r_supp.get(field, '')).strip()
            
            if val_o == 'nan' or val_o == 'None': val_o = ''
            if val_s == 'nan' or val_s == 'None': val_s = ''
            
            if val_o == val_s:
                reconciled_rec[field] = val_o
            else:
                has_conflict = True
                # Resolution logic:
                # If date_closed or case_status differs, prefer supplementary as of 14 Jan 2026 export if valid
                if field in ['date_closed', 'case_status']:
                    if val_s and val_s != '9999':
                        chosen_val = val_s
                        reason = f'Updated resolution status in 14 Jan 2026 supplementary export ({field}).'
                        supp_retained_count += 1
                    else:
                        chosen_val = val_o
                        reason = f'Original value retained as supplementary is empty ({field}).'
                        orig_retained_count += 1
                else:
                    # District office / category / priority: prefer cleaner non-empty value
                    if val_s and not val_o:
                        chosen_val = val_s
                        reason = f'Supplementary value chosen because original was empty ({field}).'
                        supp_retained_count += 1
                    elif val_o and not val_s:
                        chosen_val = val_o
                        reason = f'Original value chosen because supplementary was empty ({field}).'
                        orig_retained_count += 1
                    else:
                        chosen_val = val_s # Supplementary standard
                        reason = f'Supplementary standard value prioritized ({field}).'
                        supp_retained_count += 1

                reconciled_rec[field] = chosen_val
                
                conflicts_list.append({
                    'case_id': cid,
                    'field_name': field,
                    'original_value': val_o,
                    'supplementary_value': val_s,
                    'chosen_value': chosen_val,
                    'reason': reason,
                    'confidence_level': 'High (14 Jan 2026 System Update)' if '14 Jan 2026' in reason else 'Medium'
                })

        if has_conflict:
            conflicting_records_count += 1
            reconciled_rec['reconciliation_status'] = 'Reconciled (Conflict Resolved)'
            reconciled_rec['reconciliation_reason'] = 'Conflicts resolved using 14 Jan 2026 export precedence and logical validity.'
        else:
            exact_matches_count += 1
            reconciled_rec['reconciliation_status'] = 'Reconciled (Exact Match)'
            reconciled_rec['reconciliation_reason'] = 'Values identical across both exports.'
            
        reconciled_rec['reconciliation_confidence'] = 'High'
        reconciled_rec['data_source'] = 'Reconciled Master'
        master_records.append(pd.DataFrame([reconciled_rec]))

    df_master = pd.concat(master_records, ignore_index=True)
    df_conflicts = pd.DataFrame(conflicts_list)
    
    reconciliation_summary = {
        'records_original_raw': len(df_orig_std),
        'records_supplementary_raw': len(df_supp_std),
        'records_original_dedup': len(df_orig_clean),
        'records_supplementary_dedup': len(df_supp_clean),
        'unique_records_reconciled': len(df_master),
        'overlapping_records': len(overlapping_ids),
        'exact_matches': exact_matches_count,
        'conflicting_records': conflicting_records_count,
        'original_values_retained': orig_retained_count,
        'supplementary_values_retained': supp_retained_count,
        'records_requiring_manual_review': len(df_conflicts[df_conflicts['confidence_level'].str.contains('Medium')])
    }
    
    return df_master, df_conflicts, reconciliation_summary
