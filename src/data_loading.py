import pandas as pd
import numpy as np

def parse_dates_safely(series):
    """Parses date series handling multiple string formats safely."""
    parsed = pd.to_datetime(series, format='mixed', errors='coerce')
    return parsed

def load_raw_original(file_path):
    """Loads original legacy export dataset."""
    df = pd.read_csv(file_path, dtype=str)
    return df

def load_raw_supplementary(file_path):
    """Loads supplementary export dataset taken on 14 Jan 2026."""
    df = pd.read_csv(file_path, dtype=str)
    return df
