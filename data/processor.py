"""Data processing and validation module."""

import logging
import pandas as pd
import numpy as np
from typing import Optional, Dict

logger = logging.getLogger(__name__)


class DataValidator:
    """Validates market data quality."""
    
    @staticmethod
    def validate_ohlcv(data: pd.DataFrame) -> bool:
        """
        Validate OHLCV data.
        
        Args:
            data: DataFrame with OHLCV columns
        
        Returns:
            True if valid, False otherwise
        """
        required_columns = {'open', 'high', 'low', 'close', 'volume'}
        
        # Check columns
        if not required_columns.issubset(set(data.columns)):
            logger.error(f"Missing required columns. Got: {data.columns.tolist()}")
            return False
        
        # Check data types
        numeric_columns = {'open', 'high', 'low', 'close', 'volume'}
        for col in numeric_columns:
            if not pd.api.types.is_numeric_dtype(data[col]):
                logger.error(f"Column {col} is not numeric")
                return False
        
        # Check high >= low
        if (data['high'] < data['low']).any():
            logger.warning("High < Low found in some rows")
        
        # Check data range
        if (data['open'] < 0).any() or (data['close'] < 0).any():
            logger.error("Negative prices found")
            return False
        
        if (data['volume'] < 0).any():
            logger.error("Negative volume found")
            return False
        
        return True
    
    @staticmethod
    def check_data_gaps(data: pd.DataFrame) -> Dict:
        """
        Check for data gaps and anomalies.
        
        Args:
            data: Time series data
        
        Returns:
            Dictionary with gap information
        """
        gaps = {
            'missing_values': data.isnull().sum().to_dict(),
            'duplicates': data.index.duplicated().sum(),
            'date_gaps': _calculate_date_gaps(data),
        }
        return gaps


def _calculate_date_gaps(data: pd.DataFrame) -> int:
    """Calculate number of missing trading days."""
    if len(data) < 2:
        return 0
    
    date_diffs = data.index.to_series().diff().dt.days
    trading_days = (date_diffs[1:] > 1).sum()  # Skip first NaT
    return trading_days


class DataProcessor:
    """Processes and normalizes market data."""
    
    def __init__(self, validator=None):
        """Initialize processor."""
        self.validator = validator or DataValidator()
    
    def process_ohlcv(
        self, 
        data: pd.DataFrame,
        fill_method: str = 'ffill'
    ) -> Optional[pd.DataFrame]:
        """
        Process raw OHLCV data.
        
        Args:
            data: Raw OHLCV DataFrame
            fill_method: Method to fill gaps ('ffill', 'bfill', 'interpolate')
        
        Returns:
            Processed DataFrame or None if invalid
        """
        # Validate
        if not self.validator.validate_ohlcv(data):
            logger.error("Data validation failed")
            return None
        
        # Check for gaps
        gaps = self.validator.check_data_gaps(data)
        if gaps['missing_values']:
            logger.warning(f"Found missing values: {gaps['missing_values']}")
        if gaps['date_gaps'] > 0:
            logger.info(f"Found {gaps['date_gaps']} date gaps (trading days)")
        
        # Make a copy
        processed = data.copy()
        
        # Normalize column names
        processed.columns = [col.lower() for col in processed.columns]
        
        # Handle missing values
        processed = _fill_missing_values(processed, fill_method)
        
        # Remove outliers (optional - can be disabled)
        processed = _remove_outliers(processed)
        
        # Ensure proper data types
        numeric_cols = ['open', 'high', 'low', 'close', 'volume']
        for col in numeric_cols:
            if col in processed.columns:
                processed[col] = pd.to_numeric(processed[col], errors='coerce')
        
        logger.info(f"Successfully processed {len(processed)} rows of data")
        return processed
    
    @staticmethod
    def calculate_returns(data: pd.DataFrame) -> pd.Series:
        """
        Calculate daily returns.
        
        Args:
            data: DataFrame with 'close' column
        
        Returns:
            Series of returns
        """
        returns = data['close'].pct_change()
        return returns
    
    @staticmethod
    def calculate_moving_average(
        data: pd.DataFrame,
        window: int = 50,
        column: str = 'close'
    ) -> pd.Series:
        """Calculate moving average."""
        return data[column].rolling(window=window).mean()
    
    @staticmethod
    def calculate_volatility(
        data: pd.DataFrame,
        window: int = 20
    ) -> pd.Series:
        """
        Calculate rolling volatility (annualized).
        
        Args:
            data: DataFrame with 'close' column or Series of returns
            window: Rolling window in days
        
        Returns:
            Series of volatility values (annualized)
        """
        if isinstance(data, pd.DataFrame):
            returns = data['close'].pct_change()
        else:
            returns = data.pct_change() if not all(data < 1.5) else data  # data is already returns if values < 1.5
        
        volatility = returns.rolling(window=window).std() * np.sqrt(252)
        return volatility
    
    @staticmethod
    def calculate_technical_indicators(
        data: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Calculate common technical indicators.
        
        Args:
            data: OHLCV DataFrame
        
        Returns:
            DataFrame with additional indicator columns
        """
        result = data.copy()
        
        # Moving averages
        result['ma_20'] = result['close'].rolling(window=20).mean()
        result['ma_50'] = result['close'].rolling(window=50).mean()
        result['ma_200'] = result['close'].rolling(window=200).mean()
        
        # RSI (Relative Strength Index)
        result['rsi'] = _calculate_rsi(result['close'])
        
        # MACD (Moving Average Convergence Divergence)
        result['macd'] = _calculate_macd(result['close'])
        
        # Bollinger Bands
        bb_upper, bb_middle, bb_lower = _calculate_bollinger_bands(
            result['close']
        )
        result['bb_upper'] = bb_upper
        result['bb_middle'] = bb_middle
        result['bb_lower'] = bb_lower
        
        # Volume moving average
        result['volume_ma'] = result['volume'].rolling(window=20).mean()
        
        return result


def _fill_missing_values(
    data: pd.DataFrame, 
    method: str = 'ffill'
) -> pd.DataFrame:
    """Fill missing values in time series."""
    if method == 'ffill':
        return data.ffill().bfill()
    elif method == 'bfill':
        return data.bfill().ffill()
    elif method == 'interpolate':
        return data.interpolate(method='linear')
    else:
        return data.dropna()


def _remove_outliers(
    data: pd.DataFrame,
    threshold: float = 3.0
) -> pd.DataFrame:
    """Remove price outliers using z-score."""
    numeric_cols = data.select_dtypes(include=[np.number]).columns
    
    for col in numeric_cols:
        if col not in ['volume']:  # Don't normalize volume
            z_scores = np.abs((data[col] - data[col].mean()) / data[col].std())
            outlier_mask = z_scores > threshold
            
            if outlier_mask.any():
                logger.warning(f"Removed {outlier_mask.sum()} outliers from {col}")
                # Replace outliers with interpolation
                data.loc[outlier_mask, col] = np.nan
                data[col] = data[col].interpolate()
    
    return data


def _calculate_rsi(prices: pd.Series, period: int = 14) -> pd.Series:
    """Calculate Relative Strength Index."""
    delta = prices.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    return rsi


def _calculate_macd(
    prices: pd.Series,
    fast: int = 12,
    slow: int = 26,
    signal: int = 9
) -> pd.Series:
    """Calculate MACD indicator."""
    ema_fast = prices.ewm(span=fast).mean()
    ema_slow = prices.ewm(span=slow).mean()
    macd = ema_fast - ema_slow
    return macd


def _calculate_bollinger_bands(
    prices: pd.Series,
    window: int = 20,
    num_std_dev: float = 2.0
) -> tuple:
    """Calculate Bollinger Bands."""
    middle = prices.rolling(window=window).mean()
    std = prices.rolling(window=window).std()
    upper = middle + (num_std_dev * std)
    lower = middle - (num_std_dev * std)
    return upper, middle, lower
