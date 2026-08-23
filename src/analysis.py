import pandas as pd
import numpy as np
from scipy import stats

def analyze_closure_times(df_master):
    """
    Analyzes Case Closure Times:
    1. Closure Time = Closure Date - Open Date
    2. Descriptive Stats: Mean, Median, Min, Max, Standard Deviation, IQR, 90th Percentile
    3. Trends: Monthly, Quarterly, Yearly, District-wise, Category-wise, Priority-wise
    4. Drift identification & Statistical Significance Testing
    """
    df = df_master.copy()
    
    # Convert dates
    df['dt_open'] = pd.to_datetime(df['date_opened'], format='mixed', errors='coerce')
    df['dt_close'] = pd.to_datetime(df['date_closed'], format='mixed', errors='coerce')
    
    # Calculate closure time in days
    df['closure_days'] = (df['dt_close'] - df['dt_open']).dt.total_seconds() / (24 * 3600)
    
    # Filter valid closure records for analysis
    valid_df = df[df['closure_days'].notnull() & (df['closure_days'] >= 0) & (df['closure_days'] <= 365)].copy()
    
    valid_df['year'] = valid_df['dt_open'].dt.year
    valid_df['year_month'] = valid_df['dt_open'].dt.to_period('M').astype(str)
    valid_df['quarter'] = valid_df['dt_open'].dt.to_period('Q').astype(str)
    
    # Overall Stats
    overall_stats = {
        'total_cases': len(df),
        'closed_cases_analyzed': len(valid_df),
        'mean_closure_days': round(valid_df['closure_days'].mean(), 2),
        'median_closure_days': round(valid_df['closure_days'].median(), 2),
        'min_closure_days': round(valid_df['closure_days'].min(), 2),
        'max_closure_days': round(valid_df['closure_days'].max(), 2),
        'std_dev_days': round(valid_df['closure_days'].std(), 2),
        'p25_days': round(valid_df['closure_days'].quantile(0.25), 2),
        'p75_days': round(valid_df['closure_days'].quantile(0.75), 2),
        'p90_days': round(valid_df['closure_days'].quantile(0.90), 2),
        'iqr_days': round(valid_df['closure_days'].quantile(0.75) - valid_df['closure_days'].quantile(0.25), 2)
    }
    
    # Yearly Trend
    yearly_trend = valid_df.groupby('year')['closure_days'].agg(
        count='count',
        mean='mean',
        median='median',
        p90=lambda x: x.quantile(0.90)
    ).round(2).reset_index()
    
    # Monthly Trend
    monthly_trend = valid_df.groupby('year_month')['closure_days'].agg(
        count='count',
        mean='mean',
        median='median'
    ).round(2).reset_index()
    
    # District Trend
    district_trend = valid_df.groupby(['district_office', 'year'])['closure_days'].agg(
        count='count',
        mean='mean',
        median='median'
    ).round(2).reset_index()
    
    # District overall comparison
    district_summary = valid_df.groupby('district_office')['closure_days'].agg(
        count='count',
        median='median',
        mean='mean',
        max='max'
    ).round(2).reset_index()
    
    # Category Trend
    category_summary = valid_df.groupby(['case_category', 'year'])['closure_days'].agg(
        count='count',
        median='median',
        mean='mean'
    ).round(2).reset_index()
    
    # Pre vs Post Drift Comparison (Pre-Q3 2023 vs Post-Q3 2023)
    pre_drift = valid_df[valid_df['dt_open'] < '2023-07-01']['closure_days']
    post_drift = valid_df[valid_df['dt_open'] >= '2023-07-01']['closure_days']
    
    mw_stat, mw_pvalue = stats.mannwhitneyu(pre_drift, post_drift, alternative='two-sided')
    
    drift_comparison = {
        'pre_july_2023_median': round(pre_drift.median(), 2),
        'post_july_2023_median': round(post_drift.median(), 2),
        'absolute_drift_days': round(post_drift.median() - pre_drift.median(), 2),
        'percentage_drift': round(((post_drift.median() - pre_drift.median()) / pre_drift.median()) * 100, 2),
        'mann_whitney_u': float(mw_stat),
        'p_value': float(mw_pvalue),
        'is_statistically_significant': mw_pvalue < 0.001
    }
    
    return {
        'overall_stats': overall_stats,
        'yearly_trend': yearly_trend.to_dict(orient='records'),
        'monthly_trend': monthly_trend.to_dict(orient='records'),
        'district_trend': district_trend.to_dict(orient='records'),
        'district_summary': district_summary.to_dict(orient='records'),
        'category_summary': category_summary.to_dict(orient='records'),
        'drift_comparison': drift_comparison,
        'valid_df': valid_df
    }
