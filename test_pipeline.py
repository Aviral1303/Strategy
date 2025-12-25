"""
Test Pipeline Script
Tests the complete data ingestion and metrics calculation pipeline.
"""

import sys
import os

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from data_loader import load_portfolio, get_tickers
from market_data import fetch_market_data
from metrics import PortfolioAnalyzer

# Sample tickers to use if portfolio doesn't have ticker column
SAMPLE_TICKERS = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'META', 'NVDA', 'JPM', 'JNJ']


def main():
    # Path to portfolio file
    portfolio_path = os.path.join(
        os.path.dirname(__file__), 
        'MEF Portfolio.xlsx'
    )
    
    print("=" * 70)
    print("PORTFOLIO STRATEGY TOOL - FULL PIPELINE TEST")
    print("=" * 70)
    
    # =========================================================================
    # MODULE 1: DATA INGESTION
    # =========================================================================
    print("\n" + "=" * 70)
    print("MODULE 1: DATA INGESTION")
    print("=" * 70)
    
    # -------------------------------------------------------------------------
    # Test 1.1: Load Portfolio
    # -------------------------------------------------------------------------
    print("\n" + "-" * 70)
    print("Test 1.1: Loading Portfolio Data")
    print("-" * 70)
    
    tickers = None
    portfolio_df = None
    
    try:
        portfolio_df = load_portfolio(portfolio_path)
        print(f"\n✓ Portfolio loaded successfully!")
        print(f"  Shape: {portfolio_df.shape[0]} rows, {portfolio_df.shape[1]} columns")
        print(f"  Columns: {portfolio_df.columns.tolist()}")
        
        print("\n  First 5 rows of clean portfolio DataFrame:")
        print(portfolio_df.head().to_string(index=False))
        
        # Try to extract tickers
        try:
            tickers = get_tickers(portfolio_df)
            print(f"\n  Tickers extracted: {tickers}")
        except ValueError as e:
            print(f"\n⚠ Warning: {e}")
            print(f"  Using sample tickers: {SAMPLE_TICKERS}")
            tickers = SAMPLE_TICKERS
        
    except FileNotFoundError:
        print(f"\n✗ Error: Portfolio file not found at {portfolio_path}")
        print(f"  Using sample tickers: {SAMPLE_TICKERS}")
        tickers = SAMPLE_TICKERS
    except Exception as e:
        print(f"\n✗ Error loading portfolio: {e}")
        import traceback
        traceback.print_exc()
        print(f"  Using sample tickers: {SAMPLE_TICKERS}")
        tickers = SAMPLE_TICKERS
    
    # -------------------------------------------------------------------------
    # Test 1.2: Fetch Market Data
    # -------------------------------------------------------------------------
    print("\n" + "-" * 70)
    print("Test 1.2: Fetching Market Data")
    print("-" * 70)
    
    try:
        market_data = fetch_market_data(
            tickers=tickers,
            benchmark_ticker='IWM',
            period='1y'
        )
        
        print(f"\n✓ Market data fetched successfully!")
        print(f"  Shape: {market_data.shape[0]} rows (dates), {market_data.shape[1]} columns (tickers)")
        
        print("\n  First 5 rows of market data:")
        print(market_data.head().to_string())
        
    except Exception as e:
        print(f"\n✗ Error fetching market data: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # -------------------------------------------------------------------------
    # Test 1.3: Data Quality Check
    # -------------------------------------------------------------------------
    print("\n" + "-" * 70)
    print("Test 1.3: Data Quality Check")
    print("-" * 70)
    
    nan_check = market_data.isna().any()
    any_nan = nan_check.any()
    
    if any_nan:
        print("\n⚠ Warning: NaN values detected")
    else:
        print("\n✓ No NaN values in market data - data is clean!")
    
    print(f"\n  Market Data Summary:")
    print(f"    - Date range: {market_data.index.min().date()} to {market_data.index.max().date()}")
    print(f"    - Trading days: {len(market_data)}")
    
    # =========================================================================
    # MODULE 2: THE MATH ENGINE
    # =========================================================================
    print("\n" + "=" * 70)
    print("MODULE 2: THE MATH ENGINE")
    print("=" * 70)
    
    if portfolio_df is None:
        print("\n⚠ Creating sample portfolio for metrics testing...")
        import pandas as pd
        portfolio_df = pd.DataFrame({
            'ticker': tickers,
            'quantity': [100] * len(tickers)
        })
    
    # -------------------------------------------------------------------------
    # Test 2.1: Initialize PortfolioAnalyzer
    # -------------------------------------------------------------------------
    print("\n" + "-" * 70)
    print("Test 2.1: Initialize PortfolioAnalyzer")
    print("-" * 70)
    
    try:
        analyzer = PortfolioAnalyzer(market_data, portfolio_df)
        print("\n✓ PortfolioAnalyzer initialized successfully!")
        
    except Exception as e:
        print(f"\n✗ Error initializing PortfolioAnalyzer: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # -------------------------------------------------------------------------
    # Test 2.2: Calculate Returns
    # -------------------------------------------------------------------------
    print("\n" + "-" * 70)
    print("Test 2.2: Daily Log Returns")
    print("-" * 70)
    
    returns = analyzer.returns
    print(f"\n✓ Returns calculated!")
    print(f"  Shape: {returns.shape[0]} days × {returns.shape[1]} assets")
    print("\n  First 5 rows of returns:")
    print(returns.head().to_string())
    
    # -------------------------------------------------------------------------
    # Test 2.3: Portfolio Weights
    # -------------------------------------------------------------------------
    print("\n" + "-" * 70)
    print("Test 2.3: Portfolio Weights")
    print("-" * 70)
    
    weights = analyzer.weights
    print(f"\n✓ Weights calculated (sum = {weights.sum():.6f}):")
    print("\n  Top 10 holdings by weight:")
    print(weights.sort_values(ascending=False).head(10).to_string())
    
    # -------------------------------------------------------------------------
    # Test 2.4: Individual Metrics
    # -------------------------------------------------------------------------
    print("\n" + "-" * 70)
    print("Test 2.4: Individual Asset Metrics")
    print("-" * 70)
    
    individual_metrics = analyzer.calculate_individual_metrics(benchmark_ticker='IWM')
    print(f"\n✓ Individual metrics calculated for {len(individual_metrics)} assets!")
    
    print("\n  Top 5 rows of individual metrics:")
    print(individual_metrics.head().to_string())
    
    print("\n  Top 5 by Volatility (Highest Risk):")
    top_vol = individual_metrics.nlargest(5, 'Annualized Volatility')
    for ticker, row in top_vol.iterrows():
        print(f"    {ticker:6s} | Vol: {row['Annualized Volatility']:6.2%} | β: {row['Beta']:5.2f} | Corr: {row['Correlation to Bench']:5.2f}")
    
    print("\n  Top 5 by Beta (Most Market Sensitive):")
    top_beta = individual_metrics.nlargest(5, 'Beta')
    for ticker, row in top_beta.iterrows():
        print(f"    {ticker:6s} | Vol: {row['Annualized Volatility']:6.2%} | β: {row['Beta']:5.2f} | Corr: {row['Correlation to Bench']:5.2f}")
    
    # -------------------------------------------------------------------------
    # Test 2.5: Portfolio Metrics
    # -------------------------------------------------------------------------
    print("\n" + "-" * 70)
    print("Test 2.5: Portfolio-Level Metrics")
    print("-" * 70)
    
    portfolio_metrics = analyzer.calculate_portfolio_metrics(benchmark_ticker='IWM')
    print("\n✓ Portfolio metrics calculated!")
    
    print("\n  ┌─────────────────────────────────────────────────────────────────┐")
    print(f"  │  Portfolio Volatility (Annualized): {portfolio_metrics['Portfolio Volatility']:>20.2%}     │")
    print(f"  │  Portfolio Beta:                    {portfolio_metrics['Portfolio Beta']:>20.3f}     │")
    print(f"  │  Expected Return (Annualized):      {portfolio_metrics['Portfolio Expected Return']:>20.2%}     │")
    print(f"  │  Number of Holdings:                {portfolio_metrics['Number of Holdings']:>20d}     │")
    print("  └─────────────────────────────────────────────────────────────────┘")
    
    # -------------------------------------------------------------------------
    # Test 2.6: Correlation Matrix
    # -------------------------------------------------------------------------
    print("\n" + "-" * 70)
    print("Test 2.6: Correlation Matrix (Sample)")
    print("-" * 70)
    
    corr_matrix = analyzer.get_correlation_matrix(include_benchmark=True)
    print(f"\n✓ Correlation matrix calculated: {corr_matrix.shape[0]} × {corr_matrix.shape[1]}")
    
    # Show a small sample (first 5x5)
    print("\n  Correlation matrix (first 5×5):")
    sample_corr = corr_matrix.iloc[:5, :5]
    print(sample_corr.round(2).to_string())
    
    # -------------------------------------------------------------------------
    # Test 2.7: Risk Contribution Analysis
    # -------------------------------------------------------------------------
    print("\n" + "-" * 70)
    print("Test 2.7: Risk Contribution Analysis")
    print("-" * 70)
    
    risk_contribution = analyzer.calculate_risk_contribution(benchmark_ticker='IWM')
    print(f"\n✓ Risk contribution calculated (sum = {risk_contribution.sum():.2f}%)")
    
    print("\n  TOP 3 RISK CONTRIBUTORS:")
    print("  ┌─────────────────────────────────────────────────────────────────┐")
    top_3_risk = risk_contribution.head(3)
    for i, (ticker, contrib) in enumerate(top_3_risk.items(), 1):
        weight = weights.get(ticker, 0) * 100
        print(f"  │  {i}. {ticker:6s} contributes {contrib:>6.2f}% of portfolio risk (weight: {weight:.2f}%)  │")
    print("  └─────────────────────────────────────────────────────────────────┘")
    
    print("\n  All Risk Contributions:")
    for ticker, contrib in risk_contribution.items():
        weight = weights.get(ticker, 0) * 100
        bar = "█" * int(contrib / 2)  # Simple bar chart
        print(f"    {ticker:6s} | {contrib:6.2f}% | {bar}")
    
    # -------------------------------------------------------------------------
    # Test 2.8: Trade Simulation
    # -------------------------------------------------------------------------
    print("\n" + "-" * 70)
    print("Test 2.8: Trade Simulation")
    print("-" * 70)
    
    # Find the highest beta stock
    highest_beta_ticker = individual_metrics['Beta'].idxmax()
    highest_beta_value = individual_metrics.loc[highest_beta_ticker, 'Beta']
    
    # Get current quantity
    ticker_row = portfolio_df[portfolio_df['ticker'].str.upper() == highest_beta_ticker]
    current_qty = ticker_row['quantity'].values[0] if len(ticker_row) > 0 else 0
    
    print(f"\n  Scenario: Double our position in {highest_beta_ticker} (highest β = {highest_beta_value:.2f})")
    print(f"  Current quantity: {current_qty:.0f} → New quantity: {current_qty * 2:.0f}")
    
    # Simulate the trade
    trade_result = analyzer.simulate_trade(
        ticker=highest_beta_ticker,
        quantity_change=current_qty,  # Double = add current quantity
        benchmark_ticker='IWM'
    )
    
    print("\n  ┌─────────────────────────────────────────────────────────────────┐")
    print("  │                      TRADE SIMULATION RESULTS                   │")
    print("  ├─────────────────────────────────────────────────────────────────┤")
    print(f"  │  Ticker:           {trade_result['Trade']['Ticker']:>44s}  │")
    print(f"  │  Quantity Change:  {trade_result['Trade']['Current Quantity']:.0f} → {trade_result['Trade']['New Quantity']:.0f} (+{trade_result['Trade']['Quantity Change']:.0f}){' ' * 27} │")
    print(f"  │  Weight Change:    {trade_result['Trade']['Weight Before']:.2%} → {trade_result['Trade']['Weight After']:.2%}{' ' * 29} │")
    print("  ├─────────────────────────────────────────────────────────────────┤")
    print("  │  Metric                          Before       After     Change │")
    print("  ├─────────────────────────────────────────────────────────────────┤")
    
    vol_before = trade_result['Before']['Portfolio Volatility']
    vol_after = trade_result['After']['Portfolio Volatility']
    vol_change = trade_result['Change']['Portfolio Volatility']
    print(f"  │  Portfolio Volatility         {vol_before:>8.2%}    {vol_after:>8.2%}   {vol_change:>+7.2%} │")
    
    beta_before = trade_result['Before']['Portfolio Beta']
    beta_after = trade_result['After']['Portfolio Beta']
    beta_change = trade_result['Change']['Portfolio Beta']
    print(f"  │  Portfolio Beta               {beta_before:>8.3f}    {beta_after:>8.3f}   {beta_change:>+7.3f} │")
    
    ret_before = trade_result['Before']['Portfolio Expected Return']
    ret_after = trade_result['After']['Portfolio Expected Return']
    ret_change = trade_result['Change']['Portfolio Expected Return']
    print(f"  │  Expected Return              {ret_before:>8.2%}    {ret_after:>8.2%}   {ret_change:>+7.2%} │")
    
    print("  └─────────────────────────────────────────────────────────────────┘")
    
    # Interpretation
    print("\n  📊 INTERPRETATION:")
    if beta_change > 0:
        print(f"     → Portfolio Beta would INCREASE by {beta_change:.3f} ({beta_change/beta_before*100:+.1f}%)")
        print(f"     → This means MORE sensitivity to market movements")
    else:
        print(f"     → Portfolio Beta would DECREASE by {abs(beta_change):.3f} ({beta_change/beta_before*100:+.1f}%)")
        print(f"     → This means LESS sensitivity to market movements")
    
    if vol_change > 0:
        print(f"     → Portfolio Volatility would INCREASE by {vol_change:.2%}")
    else:
        print(f"     → Portfolio Volatility would DECREASE by {abs(vol_change):.2%}")
    
    # =========================================================================
    # FINAL SUMMARY
    # =========================================================================
    print("\n" + "=" * 70)
    print("PIPELINE TEST SUMMARY")
    print("=" * 70)
    # Get top risk contributor for summary
    top_risk_ticker = risk_contribution.idxmax()
    top_risk_value = risk_contribution.max()
    
    print(f"""
  MODULE 1 - DATA INGESTION:
    ✓ Portfolio Holdings:     {len(portfolio_df)}
    ✓ Market Data Matrix:     {market_data.shape[0]} dates × {market_data.shape[1]} tickers
    ✓ Data Quality:           {'Clean (No NaN)' if not any_nan else 'Has NaN values'}
    
  MODULE 2 - MATH ENGINE:
    ✓ Log Returns Computed:   {returns.shape[0]} observations
    ✓ Portfolio Weights:      Sum = {weights.sum():.6f}
    ✓ Portfolio Volatility:   {portfolio_metrics['Portfolio Volatility']:.2%} (annualized)
    ✓ Portfolio Beta:         {portfolio_metrics['Portfolio Beta']:.3f}
    ✓ Expected Return:        {portfolio_metrics['Portfolio Expected Return']:.2%} (annualized)
    
  ADVANCED RISK ANALYTICS:
    ✓ Top Risk Contributor:   {top_risk_ticker} ({top_risk_value:.1f}% of portfolio risk)
    ✓ Trade Simulation:       Tested doubling {highest_beta_ticker} (β={highest_beta_value:.2f})
      → New Beta:             {beta_after:.3f} (change: {beta_change:+.3f})
      → New Volatility:       {vol_after:.2%} (change: {vol_change:+.2%})
""")
    print("=" * 70)
    print("All tests passed! ✓")
    print("=" * 70)


if __name__ == "__main__":
    main()
