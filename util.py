import pandas as pd
import os
def read_file(filepath):
    
    if filepath.endswith('.csv'):
        df = pd.read_csv(filepath)
    elif filepath.endswith('.xlsx') or filepath.endswith('.xls'):
        df = pd.read_excel(filepath)
    else:
        raise ValueError("Unsupported file format. Only .csv and .xlsx/.xls are supported.")
    return df