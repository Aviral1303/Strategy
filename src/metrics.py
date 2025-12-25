"""
Metrics Module - The Math Engine
Calculates risk and return metrics at Ticker and Portfolio level.
"""

import numpy as np
import pandas as pd
from typing import Dict, Optional, Tuple


class PortfolioAnalyzer:
    """
    Analyzes portfolio risk and return metrics.
    
    Parameters:
    -----------
    market_data : pd.DataFrame
        DataFrame of daily prices with Date index and ticker columns.
    portfolio_data : pd.DataFrame
        DataFrame of holdings with columns including 'ticker' and 'quantity'.
    """
    
    TRADING_DAYS_PER_YEAR = 252
    
    def __init__(self, market_data: pd.DataFrame, portfolio_data: pd.DataFrame):
        self.market_data = market_data
        self.portfolio_data = portfolio_data
        
        # Cache for computed values
        self._returns = None
        self._weights = None
    
    @property
    def returns(self) -> pd.DataFrame:
        """
        Calculate daily log returns.
        
        Returns:
        --------
        pd.DataFrame
            Daily log returns for each ticker.
        """
        if self._returns is None:
            # Log returns: ln(P_t / P_{t-1})
            self._returns = np.log(self.market_data / self.market_data.shift(1))
            # Drop first row (NaN)
            self._returns = self._returns.dropna()
        return self._returns
    
    @property
    def weights(self) -> pd.Series:
        """
        Calculate current portfolio weights based on latest prices and quantities.
        
        Returns:
        --------
        pd.Series
            Portfolio weights for each ticker (sums to 1.0).
        """
        if self._weights is None:
            # Get latest prices
            latest_prices = self.market_data.iloc[-1]
            
            # Get quantities from portfolio data
            # Create a mapping of ticker -> quantity
            quantity_map = dict(zip(
                self.portfolio_data['ticker'].str.upper(),
                self.portfolio_data['quantity']
            ))
            
            # Calculate market values for each ticker in market_data
            market_values = {}
            for ticker in self.market_data.columns:
                if ticker in quantity_map:
                    market_values[ticker] = latest_prices[ticker] * quantity_map[ticker]
            
            # Convert to Series
            mv_series = pd.Series(market_values)
            
            # Normalize to get weights (sum = 1.0)
            self._weights = mv_series / mv_series.sum()
        
        return self._weights
    
    def calculate_individual_metrics(
        self, 
        benchmark_ticker: str = 'IWM'
    ) -> pd.DataFrame:
        """
        Calculate individual asset metrics.
        
        Parameters:
        -----------
        benchmark_ticker : str, default 'IWM'
            Ticker symbol for the benchmark.
        
        Returns:
        --------
        pd.DataFrame
            DataFrame with columns: 
            ['Annualized Volatility', 'Beta', 'Correlation to Bench']
        """
        returns = self.returns
        benchmark_ticker = benchmark_ticker.upper()
        
        if benchmark_ticker not in returns.columns:
            raise ValueError(f"Benchmark ticker '{benchmark_ticker}' not found in market data")
        
        benchmark_returns = returns[benchmark_ticker]
        benchmark_variance = benchmark_returns.var()
        
        metrics = []
        
        # Get tickers excluding benchmark
        asset_tickers = [col for col in returns.columns if col != benchmark_ticker]
        
        for ticker in asset_tickers:
            asset_returns = returns[ticker]
            
            # Annualized Volatility: std * sqrt(252)
            volatility = asset_returns.std() * np.sqrt(self.TRADING_DAYS_PER_YEAR)
            
            # Beta: Cov(Asset, Bench) / Var(Bench)
            covariance = asset_returns.cov(benchmark_returns)
            beta = covariance / benchmark_variance
            
            # Correlation: Pearson correlation with benchmark
            correlation = asset_returns.corr(benchmark_returns)
            
            metrics.append({
                'Ticker': ticker,
                'Annualized Volatility': volatility,
                'Beta': beta,
                'Correlation to Bench': correlation
            })
        
        df = pd.DataFrame(metrics)
        df = df.set_index('Ticker')
        
        return df
    
    def calculate_portfolio_metrics(
        self, 
        benchmark_ticker: str = 'IWM'
    ) -> Dict[str, float]:
        """
        Calculate aggregate portfolio metrics.
        
        Parameters:
        -----------
        benchmark_ticker : str, default 'IWM'
            Ticker symbol for the benchmark.
        
        Returns:
        --------
        Dict[str, float]
            Dictionary containing:
            - 'Portfolio Volatility': Annualized portfolio volatility
            - 'Portfolio Beta': Weighted sum of individual betas
            - 'Portfolio Expected Return': Annualized expected return
        """
        returns = self.returns
        weights = self.weights
        benchmark_ticker = benchmark_ticker.upper()
        
        # Get tickers that are in both weights and returns (excluding benchmark)
        portfolio_tickers = [t for t in weights.index if t in returns.columns and t != benchmark_ticker]
        
        # Subset returns to portfolio tickers only
        portfolio_returns = returns[portfolio_tickers]
        
        # Align weights with portfolio tickers
        aligned_weights = weights[portfolio_tickers].values
        
        # Calculate covariance matrix (daily)
        cov_matrix = portfolio_returns.cov()
        
        # Portfolio Volatility: sqrt(w^T * Σ * w) * sqrt(252)
        # Using matrix algebra with @ operator
        portfolio_variance = aligned_weights @ cov_matrix.values @ aligned_weights
        portfolio_volatility = np.sqrt(portfolio_variance) * np.sqrt(self.TRADING_DAYS_PER_YEAR)
        
        # Individual metrics for weighted beta calculation
        individual_metrics = self.calculate_individual_metrics(benchmark_ticker)
        
        # Portfolio Beta: weighted sum of individual betas
        portfolio_beta = 0.0
        for ticker in portfolio_tickers:
            if ticker in individual_metrics.index:
                portfolio_beta += weights[ticker] * individual_metrics.loc[ticker, 'Beta']
        
        # Portfolio Expected Return (annualized mean return)
        portfolio_daily_return = (portfolio_returns * aligned_weights).sum(axis=1).mean()
        portfolio_expected_return = portfolio_daily_return * self.TRADING_DAYS_PER_YEAR
        
        return {
            'Portfolio Volatility': portfolio_volatility,
            'Portfolio Beta': portfolio_beta,
            'Portfolio Expected Return': portfolio_expected_return,
            'Number of Holdings': len(portfolio_tickers)
        }
    
    def get_correlation_matrix(
        self, 
        include_benchmark: bool = True,
        benchmark_ticker: str = 'IWM'
    ) -> pd.DataFrame:
        """
        Calculate the correlation matrix of all assets.
        
        Parameters:
        -----------
        include_benchmark : bool, default True
            Whether to include the benchmark in the correlation matrix.
        benchmark_ticker : str, default 'IWM'
            Ticker symbol for the benchmark.
        
        Returns:
        --------
        pd.DataFrame
            Correlation matrix of asset returns.
        """
        returns = self.returns
        benchmark_ticker = benchmark_ticker.upper()
        
        if include_benchmark:
            return returns.corr()
        else:
            # Exclude benchmark
            tickers = [col for col in returns.columns if col != benchmark_ticker]
            return returns[tickers].corr()
    
    def get_covariance_matrix(
        self, 
        annualized: bool = True,
        include_benchmark: bool = False,
        benchmark_ticker: str = 'IWM'
    ) -> pd.DataFrame:
        """
        Calculate the covariance matrix of asset returns.
        
        Parameters:
        -----------
        annualized : bool, default True
            Whether to annualize the covariance matrix.
        include_benchmark : bool, default False
            Whether to include the benchmark.
        benchmark_ticker : str, default 'IWM'
            Ticker symbol for the benchmark.
        
        Returns:
        --------
        pd.DataFrame
            Covariance matrix of asset returns.
        """
        returns = self.returns
        benchmark_ticker = benchmark_ticker.upper()
        
        if not include_benchmark:
            tickers = [col for col in returns.columns if col != benchmark_ticker]
            returns = returns[tickers]
        
        cov_matrix = returns.cov()
        
        if annualized:
            cov_matrix = cov_matrix * self.TRADING_DAYS_PER_YEAR
        
        return cov_matrix
    
    def calculate_risk_contribution(
        self, 
        benchmark_ticker: str = 'IWM'
    ) -> pd.Series:
        """
        Calculate each stock's contribution to total portfolio volatility.
        
        Math:
        - Marginal Contribution = (Covariance_Matrix @ Weights) / Portfolio_Volatility
        - Component Contribution = Marginal_Contribution * Weights
        - Percentage Contribution = Component_Contribution / sum(Component_Contribution) * 100
        
        Parameters:
        -----------
        benchmark_ticker : str, default 'IWM'
            Ticker symbol for the benchmark (excluded from calculation).
        
        Returns:
        --------
        pd.Series
            Percentage contribution to risk for each asset (sums to 100%).
        """
        returns = self.returns
        weights = self.weights
        benchmark_ticker = benchmark_ticker.upper()
        
        # Get portfolio tickers (excluding benchmark)
        portfolio_tickers = [t for t in weights.index if t in returns.columns and t != benchmark_ticker]
        
        # Subset returns and weights
        portfolio_returns = returns[portfolio_tickers]
        aligned_weights = weights[portfolio_tickers]
        
        # Calculate daily covariance matrix
        cov_matrix = portfolio_returns.cov()
        
        # Calculate portfolio variance and volatility (daily)
        w = aligned_weights.values
        portfolio_variance = w @ cov_matrix.values @ w
        portfolio_volatility = np.sqrt(portfolio_variance)
        
        # Marginal Contribution to Risk (MCR)
        # MCR_i = (Σ @ w)_i / σ_portfolio
        marginal_contribution = (cov_matrix.values @ w) / portfolio_volatility
        
        # Component Contribution to Risk (CCR)
        # CCR_i = w_i * MCR_i
        component_contribution = aligned_weights.values * marginal_contribution
        
        # Percentage Contribution (sums to 100%)
        # The component contributions sum to portfolio volatility
        # So percentage = CCR_i / σ_portfolio * 100
        pct_contribution = (component_contribution / portfolio_volatility) * 100
        
        # Create Series with ticker names
        risk_contribution = pd.Series(
            pct_contribution, 
            index=portfolio_tickers, 
            name='Risk Contribution (%)'
        )
        
        return risk_contribution.sort_values(ascending=False)
    
    def simulate_trade(
        self, 
        ticker: str, 
        quantity_change: float,
        benchmark_ticker: str = 'IWM'
    ) -> Dict[str, Dict[str, float]]:
        """
        Simulate the impact of a trade on portfolio metrics.
        
        Parameters:
        -----------
        ticker : str
            Ticker symbol to trade.
        quantity_change : float
            Change in quantity (positive = buy, negative = sell).
        benchmark_ticker : str, default 'IWM'
            Ticker symbol for the benchmark.
        
        Returns:
        --------
        Dict[str, Dict[str, float]]
            Dictionary with 'Before' and 'After' metrics, plus 'Change'.
        """
        ticker = ticker.upper()
        benchmark_ticker = benchmark_ticker.upper()
        
        # Get current metrics
        before_metrics = self.calculate_portfolio_metrics(benchmark_ticker)
        
        # Create a copy of portfolio data
        new_portfolio = self.portfolio_data.copy()
        
        # Find and update the ticker's quantity
        ticker_mask = new_portfolio['ticker'].str.upper() == ticker
        
        if not ticker_mask.any():
            raise ValueError(f"Ticker '{ticker}' not found in portfolio")
        
        # Get current quantity
        current_qty = new_portfolio.loc[ticker_mask, 'quantity'].values[0]
        new_qty = current_qty + quantity_change
        
        if new_qty < 0:
            raise ValueError(f"Cannot sell more than current holdings. Current: {current_qty}, Attempted change: {quantity_change}")
        
        # Update the quantity
        new_portfolio.loc[ticker_mask, 'quantity'] = new_qty
        
        # If quantity becomes 0, we could remove it, but let's keep it for now
        # The weight will just be 0
        
        # Create a new analyzer with the modified portfolio
        new_analyzer = PortfolioAnalyzer(self.market_data, new_portfolio)
        
        # Calculate new metrics
        after_metrics = new_analyzer.calculate_portfolio_metrics(benchmark_ticker)
        
        # Calculate changes
        changes = {
            'Portfolio Volatility': after_metrics['Portfolio Volatility'] - before_metrics['Portfolio Volatility'],
            'Portfolio Beta': after_metrics['Portfolio Beta'] - before_metrics['Portfolio Beta'],
            'Portfolio Expected Return': after_metrics['Portfolio Expected Return'] - before_metrics['Portfolio Expected Return'],
            'Number of Holdings': after_metrics['Number of Holdings'] - before_metrics['Number of Holdings']
        }
        
        # Get weight changes for the specific ticker
        before_weight = self.weights.get(ticker, 0)
        after_weight = new_analyzer.weights.get(ticker, 0)
        
        return {
            'Trade': {
                'Ticker': ticker,
                'Current Quantity': current_qty,
                'Quantity Change': quantity_change,
                'New Quantity': new_qty,
                'Weight Before': before_weight,
                'Weight After': after_weight
            },
            'Before': before_metrics,
            'After': after_metrics,
            'Change': changes
        }
    
    def get_summary(self, benchmark_ticker: str = 'IWM') -> str:
        """
        Generate a text summary of portfolio metrics.
        
        Parameters:
        -----------
        benchmark_ticker : str, default 'IWM'
            Ticker symbol for the benchmark.
        
        Returns:
        --------
        str
            Formatted summary string.
        """
        portfolio_metrics = self.calculate_portfolio_metrics(benchmark_ticker)
        individual_metrics = self.calculate_individual_metrics(benchmark_ticker)
        
        lines = [
            "=" * 60,
            "PORTFOLIO ANALYSIS SUMMARY",
            "=" * 60,
            "",
            "PORTFOLIO METRICS:",
            f"  • Annualized Volatility: {portfolio_metrics['Portfolio Volatility']:.2%}",
            f"  • Portfolio Beta:        {portfolio_metrics['Portfolio Beta']:.3f}",
            f"  • Expected Return (Ann): {portfolio_metrics['Portfolio Expected Return']:.2%}",
            f"  • Number of Holdings:    {portfolio_metrics['Number of Holdings']}",
            "",
            "TOP 5 HIGHEST VOLATILITY ASSETS:",
        ]
        
        top_vol = individual_metrics.nlargest(5, 'Annualized Volatility')
        for ticker, row in top_vol.iterrows():
            lines.append(f"  • {ticker}: {row['Annualized Volatility']:.2%} (β={row['Beta']:.2f})")
        
        lines.extend([
            "",
            "TOP 5 LOWEST VOLATILITY ASSETS:",
        ])
        
        low_vol = individual_metrics.nsmallest(5, 'Annualized Volatility')
        for ticker, row in low_vol.iterrows():
            lines.append(f"  • {ticker}: {row['Annualized Volatility']:.2%} (β={row['Beta']:.2f})")
        
        lines.append("=" * 60)
        
        return "\n".join(lines)


if __name__ == "__main__":
    # Quick test with sample data
    import sys
    sys.path.insert(0, '.')
    
    from data_loader import load_portfolio
    from market_data import fetch_market_data
    
    print("Loading sample data for testing...")
    
    # Create sample portfolio data
    sample_portfolio = pd.DataFrame({
        'ticker': ['AAPL', 'MSFT', 'GOOGL'],
        'quantity': [100, 50, 30]
    })
    
    # Fetch market data
    prices = fetch_market_data(
        tickers=['AAPL', 'MSFT', 'GOOGL'],
        benchmark_ticker='IWM',
        period='1y'
    )
    
    # Initialize analyzer
    analyzer = PortfolioAnalyzer(prices, sample_portfolio)
    
    print("\nReturns (first 5 rows):")
    print(analyzer.returns.head())
    
    print("\nWeights:")
    print(analyzer.weights)
    
    print("\nIndividual Metrics:")
    print(analyzer.calculate_individual_metrics())
    
    print("\nPortfolio Metrics:")
    for key, value in analyzer.calculate_portfolio_metrics().items():
        print(f"  {key}: {value}")
    
    print("\n" + analyzer.get_summary())

