# Column Mapping and Standard Schema Definitions

COLUMN_MAPPING = {
    # Original Export Column -> Standardized Column Name
    'original': {
        'case_id': 'case_id',
        'office_location': 'district_office',
        'date_opened': 'date_opened',
        'date_closed': 'date_closed',
        'case_status': 'case_status',
        'category_type': 'case_category',
        'priority_level': 'priority',
        'closure_days': 'closure_days_recorded'
    },
    # Supplementary Export Column -> Standardized Column Name
    'supplementary': {
        'ticket_ref': 'case_id',
        'district_branch': 'district_office',
        'open_timestamp': 'date_opened',
        'completion_date': 'date_closed',
        'ticket_state': 'case_status',
        'issue_class': 'case_category',
        'severity_tier': 'priority',
        'processing_time_hrs': 'processing_time_hrs'
    }
}

DATA_DICTIONARY = [
    {
        'original_column': 'case_id',
        'supplementary_column': 'ticket_ref',
        'standardized_column': 'case_id',
        'confidence': 'High (1.0)',
        'reasoning': 'Exact alphanumeric matching identifier format (e.g. CASE-10001).'
    },
    {
        'original_column': 'office_location',
        'supplementary_column': 'district_branch',
        'standardized_column': 'district_office',
        'confidence': 'High (1.0)',
        'reasoning': 'Represents administrative district office responsible for case.'
    },
    {
        'original_column': 'date_opened',
        'supplementary_column': 'open_timestamp',
        'standardized_column': 'date_opened',
        'confidence': 'High (1.0)',
        'reasoning': 'Timestamp when case was initiated.'
    },
    {
        'original_column': 'date_closed',
        'supplementary_column': 'completion_date',
        'standardized_column': 'date_closed',
        'confidence': 'High (1.0)',
        'reasoning': 'Timestamp when case reached resolution.'
    },
    {
        'original_column': 'case_status',
        'supplementary_column': 'ticket_state',
        'standardized_column': 'case_status',
        'confidence': 'High (1.0)',
        'reasoning': 'Lifecycle status (Closed/Resolved vs Open/In_Progress).'
    },
    {
        'original_column': 'category_type',
        'supplementary_column': 'issue_class',
        'standardized_column': 'case_category',
        'confidence': 'High (1.0)',
        'reasoning': 'Functional category classification of customer issue.'
    },
    {
        'original_column': 'priority_level',
        'supplementary_column': 'severity_tier',
        'standardized_column': 'priority',
        'confidence': 'High (1.0)',
        'reasoning': 'Urgency level (Low, Medium, High, Critical).'
    },
    {
        'original_column': 'closure_days',
        'supplementary_column': 'processing_time_hrs',
        'standardized_column': 'recorded_duration_days',
        'confidence': 'Medium (0.85)',
        'reasoning': 'Legacy recorded duration in days vs supplementary duration in hours (converted by / 24).'
    }
]

DISTRICT_STANDARDIZATION = {
    'DISTRICT NORTH': 'District North',
    'NORTH DIST': 'District North',
    'DISTRICT SOUTH': 'District South',
    'SOUTH DIST': 'District South',
    'DISTRICT EAST': 'District East',
    'EAST DIST': 'District East',
    'DISTRICT WEST': 'District West',
    'WEST DIST': 'District West'
}

STATUS_STANDARDIZATION = {
    'CLOSED': 'Closed',
    'RESOLVED': 'Closed',
    'OPEN': 'Open',
    'IN_PROGRESS': 'Open'
}

def standardize_schema(df, source_type):
    """Renames columns to standardized schema based on source dataset type."""
    mapping = COLUMN_MAPPING[source_type]
    df_std = df.rename(columns=mapping).copy()
    
    # Standardize District Office Names
    if 'district_office' in df_std.columns:
        df_std['district_office'] = df_std['district_office'].astype(str).str.strip().str.upper()
        df_std['district_office'] = df_std['district_office'].map(
            lambda x: DISTRICT_STANDARDIZATION.get(x, x.title() if x != 'NAN' else np.nan)
        )
        
    # Standardize Case Status
    if 'case_status' in df_std.columns:
        df_std['case_status'] = df_std['case_status'].astype(str).str.strip().str.upper()
        df_std['case_status'] = df_std['case_status'].map(
            lambda x: STATUS_STANDARDIZATION.get(x, x.title() if x != 'NAN' else np.nan)
        )
        
    df_std['data_source'] = source_type
    return df_std
