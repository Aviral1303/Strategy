"""
Market Data Module
Handles fetching historical market data from Yahoo Finance.
"""

import pandas as pd
import yfinance as yf
from typing import List, Tuple
import warnings


def fetch_market_data(
    tickers: List[str],
    benchmark_ticker: str = 'IWM',
    period: str = '1y'
) -> pd.DataFrame:
    """
    Fetch historical adjusted close prices for a list of tickers and a benchmark.
    
    Parameters:
    -----------
    tickers : List[str]
        List of stock ticker symbols.
    benchmark_ticker : str, default 'IWM'
        Benchmark ticker symbol (e.g., 'IWM' for Russell 2000 ETF).
    period : str, default '1y'
        Time period for historical data. Valid values: 
        '1d', '5d', '1mo', '3mo', '6mo', '1y', '2y', '5y', '10y', 'ytd', 'max'
    
    Returns:
    --------
    pd.DataFrame
        DataFrame with Date as index and tickers as columns.
        Contains adjusted close prices, forward-filled and cleaned of NaN rows.
    """
    # Combine tickers with benchmark (avoid duplicates)
    all_tickers = list(set([t.upper().strip() for t in tickers]))
    if benchmark_ticker.upper() not in all_tickers:
        all_tickers.append(benchmark_ticker.upper())
    
    # Sort for consistent column ordering (benchmark at end)
    portfolio_tickers = [t for t in all_tickers if t != benchmark_ticker.upper()]
    portfolio_tickers.sort()
    all_tickers = portfolio_tickers + [benchmark_ticker.upper()]
    
    print(f"Fetching market data for {len(all_tickers)} tickers...")
    print(f"Tickers: {all_tickers}")
    
    # Fetch data using yfinance
    # Download all at once for efficiency
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        data = yf.download(
            tickers=all_tickers,
            period=period,
            auto_adjust=False,  # We want 'Adj Close' explicitly
            progress=False,
            threads=True
        )
    
    # Handle single ticker case (yfinance returns different structure)
    if len(all_tickers) == 1:
        prices = data['Adj Close'].to_frame(name=all_tickers[0])
    else:
        # Extract Adjusted Close prices
        if 'Adj Close' in data.columns.get_level_values(0):
            prices = data['Adj Close'].copy()
        else:
            # Fallback to Close if Adj Close not available
            prices = data['Close'].copy()
    
    # Ensure we have a DataFrame
    if isinstance(prices, pd.Series):
        prices = prices.to_frame(name=all_tickers[0])
    
    # Ensure column names are uppercase
    prices.columns = [str(col).upper() for col in prices.columns]
    
    # Check for tickers with no data at all (delisted or invalid)
    invalid_tickers = []
    for ticker in all_tickers:
        if ticker not in prices.columns:
            invalid_tickers.append(ticker)
        elif prices[ticker].isna().all():
            invalid_tickers.append(ticker)
            prices = prices.drop(columns=[ticker])
    
    if invalid_tickers:
        print(f"⚠ Warning: Removed {len(invalid_tickers)} invalid/delisted tickers: {invalid_tickers}")
    
    # Reorder columns to match our expected order (excluding invalid ones)
    ordered_cols = [t for t in all_tickers if t in prices.columns]
    prices = prices[ordered_cols]
    
    # Handle missing data
    # Step 1: Forward fill (handles weekends, holidays, and gaps)
    prices = prices.ffill()
    
    # Step 2: Backward fill for initial NaNs (e.g., if data starts mid-week)
    prices = prices.bfill()
    
    # Step 3: Drop any remaining rows with NaN 
    # (e.g., if a stock IPO'd recently, drop pre-IPO dates)
    initial_rows = len(prices)
    prices = prices.dropna(how='any')
    dropped_rows = initial_rows - len(prices)
    
    if dropped_rows > 0:
        print(f"Dropped {dropped_rows} rows with missing data (likely pre-IPO dates)")
    
    # Ensure index is named 'Date'
    prices.index.name = 'Date'
    
    print(f"Market data fetched successfully: {prices.shape[0]} dates, {prices.shape[1]} tickers")
    
    return prices


def validate_tickers(tickers: List[str]) -> Tuple[List[str], List[str]]:
    """
    Validate a list of tickers by checking if they have available data.
    
    Parameters:
    -----------
    tickers : List[str]
        List of stock ticker symbols to validate.
    
    Returns:
    --------
    Tuple[List[str], List[str]]
        (valid_tickers, invalid_tickers)
    """
    valid = []
    invalid = []
    
    for ticker in tickers:
        try:
            stock = yf.Ticker(ticker.upper())
            hist = stock.history(period='5d')
            if len(hist) > 0:
                valid.append(ticker.upper())
            else:
                invalid.append(ticker.upper())
        except Exception:
            invalid.append(ticker.upper())
    
    return valid, invalid


def get_returns(prices: pd.DataFrame, method: str = 'simple') -> pd.DataFrame:
    """
    Calculate returns from price data.
    
    Parameters:
    -----------
    prices : pd.DataFrame
        DataFrame of prices with Date index and ticker columns.
    method : str, default 'simple'
        'simple' for simple returns, 'log' for log returns.
    
    Returns:
    --------
    pd.DataFrame
        DataFrame of returns with same structure as input.
    """
    if method == 'log':
        import numpy as np
        returns = np.log(prices / prices.shift(1))
    else:
        returns = prices.pct_change()
    
    # Drop the first row (NaN from pct_change)
    returns = returns.dropna()
    
    return returns


if __name__ == "__main__":
    # Quick test with some sample tickers
    sample_tickers = ['AAPL', 'MSFT', 'GOOGL']
    prices = fetch_market_data(sample_tickers, benchmark_ticker='IWM', period='3mo')
    print("\nSample prices (first 5 rows):")
    print(prices.head())
    print(f"\nShape: {prices.shape}")
    print(f"Any NaN remaining: {prices.isna().any().any()}")
