"""Example usage of the portfolio management system."""

import sys
sys.path.insert(0, '/workspaces/portfolio')

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

from data.fetcher import DataFetcher, MultiSourceFetcher
from data.processor import DataProcessor
from data.cache import CacheManager
from portfolio.portfolio import Portfolio
from portfolio.metrics import MetricsCalculator
from portfolio.segmentation import MarketCapSegmentation


def example_data_fetching():
    """Example: Fetching market data."""
    print("\n" + "="*60)
    print("EXAMPLE 1: Data Fetching")
    print("="*60)
    
    fetcher = MultiSourceFetcher()
    
    # Fetch OHLCV data
    print("\nFetching OHLCV data for INFY...")
    data = fetcher.fetch_equity_data("INFY", period="3mo")
    if data is not None:
        print(f"Retrieved {len(data)} rows of data")
        print(f"Latest close: {data['close'].iloc[-1]:.2f}")
    
    # Fetch financial metrics
    print("\nFetching financial metrics for TCS...")
    metrics = fetcher.fetch_financial_metrics("TCS")
    if metrics:
        print(f"Market Cap: {metrics.get('market_cap', 'N/A')}")
        print(f"P/E Ratio: {metrics.get('pe_ratio', 'N/A')}")
        print(f"ROE: {metrics.get('roe', 'N/A')}")


def example_data_processing():
    """Example: Processing and validating data."""
    print("\n" + "="*60)
    print("EXAMPLE 2: Data Processing")
    print("="*60)
    
    fetcher = MultiSourceFetcher()
    processor = DataProcessor()
    
    # Fetch and process
    print("\nFetching and processing data...")
    raw_data = fetcher.fetch_equity_data("TCS", period="1y")
    
    if raw_data is not None:
        processed_data = processor.process_ohlcv(raw_data)
        
        if processed_data is not None:
            print(f"Original rows: {len(raw_data)}, Processed rows: {len(processed_data)}")
            
            # Calculate returns
            returns = processor.calculate_returns(processed_data)
            print(f"Average daily return: {returns.mean()*100:.3f}%")
            
            # Calculate volatility (use returns series)
            volatility_series = processor.calculate_volatility(returns.iloc[20:])  # Use last 232 returns
            print(f"Annualized volatility: {volatility_series.iloc[-1]*100:.2f}%")
            
            # Calculate moving averages
            ma_50 = processor.calculate_moving_average(processed_data, window=50)
            current_price = processed_data['close'].iloc[-1]
            current_ma_50 = ma_50.iloc[-1]
            print(f"Current price: {current_price:.2f}")
            print(f"50-day MA: {current_ma_50:.2f}")
            print(f"% above MA: {((current_price - current_ma_50) / current_ma_50)*100:.2f}%")


def example_caching():
    """Example: Using cache system."""
    print("\n" + "="*60)
    print("EXAMPLE 3: Caching System")
    print("="*60)
    
    cache_manager = CacheManager(cache_type="hybrid")
    
    # Cache some data
    print("\nCaching equity data...")
    sample_data = pd.DataFrame({
        'close': [100, 101, 102, 103],
        'volume': [1000000, 1100000, 1050000, 1200000]
    })
    
    cache_manager.set_equity_data("INFY", sample_data)
    print("Data cached for INFY")
    
    # Retrieve from cache
    cached = cache_manager.get_equity_data("INFY")
    if cached is not None:
        print(f"Retrieved from cache: {len(cached)} rows")
    
    # Non-existent key
    missing = cache_manager.get_equity_data("XYZ")
    print(f"Missing data: {missing}")


def example_portfolio_management():
    """Example: Portfolio creation and management."""
    print("\n" + "="*60)
    print("EXAMPLE 4: Portfolio Management")
    print("="*60)
    
    # Create portfolio
    portfolio = Portfolio(
        portfolio_id="demo_portfolio_001",
        name="Demo Investment Portfolio"
    )
    
    # Add holdings
    print("\nAdding holdings to portfolio...")
    portfolio.add_holding("INFY", quantity=100, price=2500)
    portfolio.add_holding("TCS", quantity=50, price=3200)
    portfolio.add_holding("WIPRO", quantity=75, price=450)
    
    # Update prices (simulated)
    prices = {
        "INFY": 2800,
        "TCS": 3400,
        "WIPRO": 480
    }
    portfolio.update_prices(prices)
    
    # Display portfolio
    print("\nPortfolio Summary:")
    print(f"Total Invested: ₹{portfolio.total_invested:,.2f}")
    print(f"Current Value: ₹{portfolio.total_value:,.2f}")
    print(f"Gain/Loss: ₹{portfolio.total_gain_loss:,.2f} ({portfolio.total_gain_loss_pct:.2f}%)")
    print(f"Number of Holdings: {portfolio.number_of_holdings}")
    
    # Portfolio allocation
    print("\nPortfolio Allocation:")
    allocation = portfolio.get_allocation()
    for ticker, weight in allocation.items():
        print(f"  {ticker}: {weight*100:.2f}%")
    
    # Holdings details
    print("\nHoldings Details:")
    holdings_df = portfolio.to_dataframe()
    print(holdings_df[['ticker', 'quantity', 'current_price', 'current_value', 'gain_loss_pct']].to_string())


def example_metrics_calculation():
    """Example: Performance metrics calculation."""
    print("\n" + "="*60)
    print("EXAMPLE 5: Performance Metrics")
    print("="*60)
    
    # Generate sample portfolio values
    np.random.seed(42)
    dates = pd.date_range(end=datetime.now(), periods=252, freq='D')  # 1 year
    returns = np.random.normal(0.0005, 0.02, 252)
    portfolio_values = pd.Series(
        10_000_000 * np.exp(np.cumsum(returns)),
        index=dates
    )
    
    # Calculate metrics
    print("\nCalculating performance metrics...")
    metrics = MetricsCalculator.calculate_all_metrics(portfolio_values)
    
    print("\nPortfolio Performance Metrics:")
    print(f"  Total Return: {metrics.get('total_return', 0)*100:.2f}%")
    print(f"  Annualized Return: {metrics.get('annualized_return', 0)*100:.2f}%")
    print(f"  Volatility: {metrics.get('volatility', 0)*100:.2f}%")
    print(f"  Sharpe Ratio: {metrics.get('sharpe_ratio', 0):.3f}")
    print(f"  Sortino Ratio: {metrics.get('sortino_ratio', 0):.3f}")
    print(f"  Max Drawdown: {metrics.get('max_drawdown', 0)*100:.2f}%")
    print(f"  Calmar Ratio: {metrics.get('calmar_ratio', 0):.3f}")
    print(f"  Win Rate: {metrics.get('win_rate', 0)*100:.2f}%")
    print(f"  Profit Factor: {metrics.get('profit_factor', 0):.2f}")


def example_market_cap_segmentation():
    """Example: Market cap segmentation."""
    print("\n" + "="*60)
    print("EXAMPLE 6: Market Cap Segmentation")
    print("="*60)
    
    segmentation = MarketCapSegmentation()
    
    # Sample equities with market caps
    equities = {
        "RELIANCE": 20_000_000_000_000,  # 20 Lakh Cr - Large Cap
        "TCS": 15_000_000_000_000,        # 15 Lakh Cr - Large Cap
        "INFY": 12_000_000_000_000,       # 12 Lakh Cr - Large Cap
        "Mindtree": 200_000_000_000,      # 2 Lakh Cr - Mid Cap
        "Lupin": 150_000_000_000,         # 1.5 Lakh Cr - Mid Cap
        "Suntv": 10_000_000_000_000,      # 10k Cr - Small Cap
    }
    
    # Classify
    print("\nClassifying equities by market cap...")
    classifications = segmentation.classify_multiple(equities)
    for ticker, segment in classifications.items():
        print(f"  {ticker}: {segment.value}")
    
    # Segment statistics
    print("\nSegment Statistics:")
    stats = segmentation.get_segment_stats(equities)
    for segment, seg_stats in stats.items():
        if seg_stats['count'] > 0:
            print(f"\n  {segment}:")
            print(f"    Count: {seg_stats['count']}")
            print(f"    Avg Market Cap: ₹{seg_stats['avg']/1_000_000_000:.0f}k Cr")
    
    # Distribution
    print("\nSegment Distribution:")
    distribution = segmentation.get_segment_distribution(equities)
    for segment, pct in distribution.items():
        print(f"  {segment}: {pct:.1f}%")


def main():
    """Run all examples."""
    print("\n" + "="*60)
    print("Portfolio Management System - Usage Examples")
    print("="*60)
    
    try:
        example_data_fetching()
        example_data_processing()
        example_caching()
        example_portfolio_management()
        example_metrics_calculation()
        example_market_cap_segmentation()
        
        print("\n" + "="*60)
        print("All examples completed successfully!")
        print("="*60 + "\n")
        
    except Exception as e:
        print(f"\nError running examples: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
