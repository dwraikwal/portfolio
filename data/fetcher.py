"""Data fetching module for multi-source market data."""

import logging
from typing import Dict, Optional, List
from datetime import datetime, timedelta
import pandas as pd
import numpy as np

try:
    import yfinance as yf
except ImportError:
    yf = None

logger = logging.getLogger(__name__)


class DataFetcherError(Exception):
    """Exception raised by data fetcher."""
    pass


class DataFetcher:
    """Fetches market data from multiple sources."""
    
    def __init__(self, config=None):
        """Initialize data fetcher."""
        self.config = config
        self.retry_attempts = config.retry_attempts if config else 3
        self.timeout = config.timeout_seconds if config else 30
    
    def fetch_equity_data(
        self, 
        ticker: str, 
        period: str = "1y",
        interval: str = "1d"
    ) -> Optional[pd.DataFrame]:
        """
        Fetch OHLCV data for an equity.
        
        Args:
            ticker: Equity ticker (e.g., 'INFY.NS')
            period: Period (1mo, 3mo, 6mo, 1y, 3y, 5y, 10y)
            interval: Interval (1m, 5m, 15m, 30m, 60m, 1d, 1wk, 1mo)
        
        Returns:
            DataFrame with OHLCV data or None if fetch fails
        """
        if not yf:
            logger.warning("yfinance not installed, returning mock data")
            return self._generate_mock_data(ticker, period)
        
        for attempt in range(self.retry_attempts):
            try:
                # Ensure ticker has .NS or .BO suffix for NSE/BSE
                if '.' not in ticker:
                    ticker_full = f"{ticker}.NS"  # Default to NSE
                else:
                    ticker_full = ticker
                
                data = yf.download(
                    ticker_full,
                    period=period,
                    interval=interval,
                    progress=False,
                    timeout=self.timeout
                )
                
                if data.empty:
                    logger.warning(f"No data retrieved for {ticker_full}")
                    continue
                
                # Rename columns to lowercase
                data.columns = [col.lower() for col in data.columns]
                logger.info(f"Successfully fetched data for {ticker}")
                return data
                
            except Exception as e:
                logger.warning(f"Attempt {attempt + 1} failed for {ticker}: {e}")
                if attempt == self.retry_attempts - 1:
                    raise DataFetcherError(f"Failed to fetch data for {ticker} after {self.retry_attempts} attempts")
        
        return None
    
    def fetch_financial_metrics(self, ticker: str) -> Optional[Dict]:
        """
        Fetch financial metrics for an equity.
        
        Args:
            ticker: Equity ticker
        
        Returns:
            Dictionary with financial metrics or None
        """
        if not yf:
            logger.warning("yfinance not installed, returning mock metrics")
            return self._generate_mock_metrics()
        
        try:
            if '.' not in ticker:
                ticker_full = f"{ticker}.NS"
            else:
                ticker_full = ticker
            
            equity = yf.Ticker(ticker_full)
            info = equity.info
            
            metrics = {
                'ticker': ticker,
                'name': info.get('longName', ticker),
                'sector': info.get('sector', 'N/A'),
                'market_cap': info.get('marketCap'),
                'pe_ratio': info.get('pe', None),
                'roe': info.get('returnOnEquity', None),
                'revenue_growth': info.get('revenueGrowth', None),
                'earnings_growth': info.get('earningsGrowth', None),
                'debt_to_equity': info.get('debtToEquity', None),
                'dividend_yield': info.get('dividendYield', None),
                'beta': info.get('beta', 1.0),
            }
            
            logger.info(f"Successfully fetched metrics for {ticker}")
            return metrics
            
        except Exception as e:
            logger.error(f"Failed to fetch metrics for {ticker}: {e}")
            return None
    
    def fetch_multiple(
        self, 
        tickers: List[str], 
        period: str = "1y"
    ) -> Dict[str, Optional[pd.DataFrame]]:
        """
        Fetch data for multiple equities.
        
        Args:
            tickers: List of equity tickers
            period: Data period
        
        Returns:
            Dictionary mapping ticker to DataFrame
        """
        results = {}
        for ticker in tickers:
            try:
                results[ticker] = self.fetch_equity_data(ticker, period)
            except Exception as e:
                logger.error(f"Failed to fetch {ticker}: {e}")
                results[ticker] = None
        
        return results
    
    @staticmethod
    def _generate_mock_data(ticker: str, period: str) -> pd.DataFrame:
        """Generate mock OHLCV data for testing."""
        # Parse period to number of days
        period_map = {
            '1mo': 30, '3mo': 90, '6mo': 180,
            '1y': 252, '3y': 756, '5y': 1260
        }
        days = period_map.get(period, 252)
        
        dates = pd.date_range(end=datetime.now(), periods=days, freq='D')
        
        # Generate random price path
        returns = np.random.normal(0.0005, 0.02, days)
        prices = 1000 * np.exp(np.cumsum(returns))
        
        data = pd.DataFrame({
            'open': prices * (1 + np.random.uniform(-0.01, 0.01, days)),
            'high': prices * (1 + np.random.uniform(0, 0.02, days)),
            'low': prices * (1 - np.random.uniform(0, 0.02, days)),
            'close': prices,
            'volume': np.random.randint(1000000, 50000000, days),
            'adj close': prices,
        }, index=dates)
        
        return data
    
    @staticmethod
    def _generate_mock_metrics() -> Dict:
        """Generate mock financial metrics for testing."""
        return {
            'ticker': 'MOCK',
            'name': 'Mock Company Ltd.',
            'sector': 'IT',
            'market_cap': 1_000_000_000_000,
            'pe_ratio': 22.5,
            'roe': 0.28,
            'revenue_growth': 0.15,
            'earnings_growth': 0.18,
            'debt_to_equity': 0.5,
            'dividend_yield': 0.02,
            'beta': 1.1,
        }


class MultiSourceFetcher(DataFetcher):
    """Fetches from multiple data sources with fallback logic."""
    
    def fetch_equity_data(
        self, 
        ticker: str, 
        period: str = "1y",
        interval: str = "1d"
    ) -> Optional[pd.DataFrame]:
        """Fetch from multiple sources with fallback."""
        
        # Try Yahoo Finance first
        try:
            return super().fetch_equity_data(ticker, period, interval)
        except DataFetcherError as e:
            logger.warning(f"Yahoo Finance failed for {ticker}, trying fallback: {e}")
        
        # Try NSE API (if configured)
        try:
            return self._fetch_from_nse_api(ticker, period)
        except Exception as e:
            logger.warning(f"NSE API failed for {ticker}: {e}")
        
        # Return mock data as last resort
        logger.info(f"Using mock data for {ticker}")
        return self._generate_mock_data(ticker, period)
    
    @staticmethod
    def _fetch_from_nse_api(ticker: str, period: str) -> Optional[pd.DataFrame]:
        """Fetch from NSE official API (placeholder)."""
        # This would be implemented with NSE API credentials
        logger.info("NSE API integration placeholder")
        return None
