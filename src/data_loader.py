"""
Data Loader Module
Handles loading and cleaning portfolio data from Excel files.
"""

import pandas as pd
import re
from typing import Optional, List


def clean_column_name(col: str) -> str:
    """
    Clean a single column name:
    - Strip whitespace
    - Convert to lowercase
    - Replace spaces with underscores
    - Remove periods and other special characters
    """
    col = str(col).strip().lower()
    # Remove periods
    col = col.replace('.', '')
    # Replace spaces with underscores
    col = re.sub(r'\s+', '_', col)
    return col


def clean_numeric_value(value):
    """
    Clean numeric values by removing currency symbols and commas.
    Returns float or NaN.
    """
    if pd.isna(value):
        return value
    if isinstance(value, (int, float)):
        return float(value)
    # Handle string values with $ or , symbols
    if isinstance(value, str):
        cleaned = value.strip()
        cleaned = cleaned.replace('$', '').replace(',', '')
        # Handle percentage values
        if cleaned.endswith('%'):
            cleaned = cleaned.rstrip('%')
            try:
                return float(cleaned) / 100
            except ValueError:
                return pd.NA
        try:
            return float(cleaned)
        except ValueError:
            return pd.NA
    return value


def find_header_row(df: pd.DataFrame, expected_columns: list) -> int:
    """
    Find the row index that contains the header columns.
    Searches for rows containing expected column names like 'Ticker', 'Company', etc.
    """
    expected_lower = [col.lower() for col in expected_columns]
    
    for idx in range(min(20, len(df))):  # Search first 20 rows
        row_values = df.iloc[idx].astype(str).str.lower().str.strip().tolist()
        # Check if any expected column names are in this row
        matches = sum(1 for val in row_values if any(exp in val for exp in expected_lower))
        if matches >= 3:  # Found at least 3 matching column names
            return idx
    return 0  # Default to first row if not found


def load_portfolio(
    filepath: str, 
    ticker_column: Optional[str] = None,
    sheet_name: Optional[str] = None
) -> pd.DataFrame:
    """
    Load and clean portfolio data from an Excel file.
    
    Parameters:
    -----------
    filepath : str
        Path to the Excel file containing portfolio data.
        Expected columns: Ticker, Company, Total Cost, Quantity, 
                         Avg Cost Per Share, Current Price, Sector
    ticker_column : str, optional
        Name of the column containing ticker symbols. If None, will look for 'ticker'.
    sheet_name : str, optional
        Name of the Excel sheet to read. If None, reads the first sheet.
    
    Returns:
    --------
    pd.DataFrame
        Cleaned portfolio DataFrame with:
        - Lowercase, underscore-separated column names
        - Uppercase ticker symbols (if ticker column exists)
        - Numeric columns as floats
    """
    # First, read without header to find the actual header row
    # Use sheet_name=0 to get first sheet as DataFrame (not dict)
    sheet = sheet_name if sheet_name is not None else 0
    
    df_raw = pd.read_excel(filepath, header=None, sheet_name=sheet)
    
    # Expected column names to look for
    expected_columns = ['ticker', 'company', 'total cost', 'quantity', 'sector', 'market value']
    
    # Find the header row
    header_row = find_header_row(df_raw, expected_columns)
    
    # Re-read with the correct header row
    df = pd.read_excel(filepath, header=header_row, sheet_name=sheet)
    
    # Store original column names before cleaning
    original_columns = df.columns.tolist()
    
    # Clean column names
    df.columns = [clean_column_name(col) for col in df.columns]
    
    # Drop columns that are entirely NaN
    df = df.dropna(axis=1, how='all')
    
    # Drop columns starting with 'unnamed' that have all NaN or empty values
    cols_to_keep = []
    for col in df.columns:
        if col.startswith('unnamed'):
            # Check if this column has any non-null values
            if df[col].notna().any() and df[col].astype(str).str.strip().ne('').any():
                cols_to_keep.append(col)
        else:
            cols_to_keep.append(col)
    df = df[cols_to_keep]
    
    # Drop rows that are entirely NaN
    df = df.dropna(how='all')
    
    # Look for ticker column (try various names)
    ticker_col_name = ticker_column
    if ticker_col_name is None:
        for possible_name in ['ticker', 'tickers', 'symbol', 'symbols', 'stock', 'stock_ticker']:
            if possible_name in df.columns:
                ticker_col_name = possible_name
                break
    
    # Ensure ticker column exists and is uppercase string
    if ticker_col_name and ticker_col_name in df.columns:
        # Drop rows where ticker is NaN or empty
        df = df[df[ticker_col_name].notna()]
        df = df[df[ticker_col_name].astype(str).str.strip() != '']
        df = df[df[ticker_col_name].astype(str).str.lower() != 'nan']
        df[ticker_col_name] = df[ticker_col_name].astype(str).str.upper().str.strip()
        
        # Rename to 'ticker' if different
        if ticker_col_name != 'ticker':
            df = df.rename(columns={ticker_col_name: 'ticker'})
    
    # Define expected numeric columns (cleaned names)
    numeric_columns = [
        'total_cost', 
        'quantity', 
        'avg_cost_per_share', 
        'current_price',
        'current_market_price',
        'total_return_(%)',
        'total_return_($)',
        'market_value',
        'portfolio_weightings',
        'portfolio_weight_(ex_cash)'
    ]
    
    # Clean and convert numeric columns
    for col in numeric_columns:
        if col in df.columns:
            df[col] = df[col].apply(clean_numeric_value)
            df[col] = pd.to_numeric(df[col], errors='coerce')
    
    # Ensure sector is string type if present
    if 'sector' in df.columns:
        df['sector'] = df['sector'].astype(str).str.strip()
    
    # Ensure company is string type if present
    if 'company' in df.columns:
        df['company'] = df['company'].astype(str).str.strip()
    
    # Reset index
    df = df.reset_index(drop=True)
    
    return df


def get_tickers(portfolio_df: pd.DataFrame) -> List[str]:
    """
    Extract ticker symbols from a portfolio DataFrame.
    
    Parameters:
    -----------
    portfolio_df : pd.DataFrame
        Portfolio DataFrame (output of load_portfolio)
    
    Returns:
    --------
    List[str]
        List of unique ticker symbols
    """
    if 'ticker' in portfolio_df.columns:
        return portfolio_df['ticker'].unique().tolist()
    else:
        raise ValueError(
            "Portfolio DataFrame does not have a 'ticker' column. "
            f"Available columns: {portfolio_df.columns.tolist()}"
        )


if __name__ == "__main__":
    # Quick test
    import sys
    if len(sys.argv) > 1:
        filepath = sys.argv[1]
        df = load_portfolio(filepath)
        print("Portfolio loaded successfully!")
        print(f"Shape: {df.shape}")
        print(f"Columns: {df.columns.tolist()}")
        print(df.head())
