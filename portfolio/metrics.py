"""Portfolio performance metrics calculation."""

import logging
import numpy as np
import pandas as pd
from typing import Dict, Optional, Tuple
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class MetricsCalculator:
    """Calculates portfolio performance metrics."""
    
    @staticmethod
    def calculate_returns(
        portfolio_values: pd.Series,
        period: Optional[str] = None
    ) -> Dict[str, float]:
        """
        Calculate various return metrics.
        
        Args:
            portfolio_values: Series of portfolio values over time
            period: Period for calculation (e.g., "1mo", "1y")
        
        Returns:
            Dictionary with return metrics
        """
        if portfolio_values.empty or len(portfolio_values) < 2:
            return {}
        
        returns = {
            'total_return': (portfolio_values.iloc[-1] - portfolio_values.iloc[0]) / portfolio_values.iloc[0],
            'first_value': portfolio_values.iloc[0],
            'last_value': portfolio_values.iloc[-1],
            'daily_returns': portfolio_values.pct_change(),
        }
        
        # Annualized return
        if len(portfolio_values) >= 252:  # At least 1 year
            num_years = len(portfolio_values) / 252
            returns['annualized_return'] = (
                (portfolio_values.iloc[-1] / portfolio_values.iloc[0]) ** (1 / num_years) - 1
            )
        
        return returns
    
    @staticmethod
    def calculate_volatility(
        returns: pd.Series,
        periods_per_year: int = 252
    ) -> float:
        """
        Calculate annualized volatility.
        
        Args:
            returns: Series of returns (daily)
            periods_per_year: Trading periods per year (default 252 for daily)
        
        Returns:
            Annualized volatility
        """
        daily_volatility = returns.std()
        annualized_volatility = daily_volatility * np.sqrt(periods_per_year)
        return annualized_volatility
    
    @staticmethod
    def calculate_sharpe_ratio(
        returns: pd.Series,
        risk_free_rate: float = 0.065,
        periods_per_year: int = 252
    ) -> float:
        """
        Calculate Sharpe Ratio.
        
        Args:
            returns: Series of returns
            risk_free_rate: Annual risk-free rate (default 6.5%)
            periods_per_year: Trading periods per year
        
        Returns:
            Sharpe Ratio
        """
        if len(returns) == 0:
            return 0.0
        
        excess_return = returns.mean() * periods_per_year - risk_free_rate
        volatility = returns.std() * np.sqrt(periods_per_year)
        
        if volatility == 0:
            return 0.0
        
        sharpe = excess_return / volatility
        return sharpe
    
    @staticmethod
    def calculate_max_drawdown(portfolio_values: pd.Series) -> float:
        """
        Calculate maximum drawdown.
        
        Args:
            portfolio_values: Series of portfolio values
        
        Returns:
            Maximum drawdown (negative value)
        """
        if len(portfolio_values) == 0:
            return 0.0
        
        cummax = portfolio_values.expanding().max()
        drawdown = (portfolio_values - cummax) / cummax
        max_drawdown = drawdown.min()
        
        return max_drawdown
    
    @staticmethod
    def calculate_calmar_ratio(
        returns: pd.Series,
        portfolio_values: pd.Series
    ) -> float:
        """
        Calculate Calmar Ratio (annualized return / max drawdown).
        
        Args:
            returns: Series of returns
            portfolio_values: Series of portfolio values
        
        Returns:
            Calmar Ratio
        """
        if len(portfolio_values) < 252:
            return 0.0
        
        annual_return = returns.mean() * 252
        max_drawdown = MetricsCalculator.calculate_max_drawdown(portfolio_values)
        
        if max_drawdown == 0 or abs(max_drawdown) < 1e-6:
            return 0.0
        
        calmar = annual_return / abs(max_drawdown)
        return calmar
    
    @staticmethod
    def calculate_sortino_ratio(
        returns: pd.Series,
        risk_free_rate: float = 0.065,
        periods_per_year: int = 252
    ) -> float:
        """
        Calculate Sortino Ratio (downside deviation only).
        
        Args:
            returns: Series of returns
            risk_free_rate: Annual risk-free rate
            periods_per_year: Trading periods per year
        
        Returns:
            Sortino Ratio
        """
        if len(returns) == 0:
            return 0.0
        
        excess_return = returns.mean() * periods_per_year - risk_free_rate
        
        # Downside deviation (only negative returns)
        downside_returns = returns[returns < 0]
        downside_deviation = downside_returns.std() * np.sqrt(periods_per_year)
        
        if downside_deviation == 0:
            return 0.0
        
        sortino = excess_return / downside_deviation
        return sortino
    
    @staticmethod
    def calculate_win_rate(returns: pd.Series) -> float:
        """
        Calculate win rate (% of positive return days).
        
        Args:
            returns: Series of returns
        
        Returns:
            Win rate (0-1)
        """
        if len(returns) == 0:
            return 0.0
        
        positive_returns = (returns > 0).sum()
        win_rate = positive_returns / len(returns)
        return win_rate
    
    @staticmethod
    def calculate_profit_factor(returns: pd.Series) -> float:
        """
        Calculate profit factor (sum gains / sum losses).
        
        Args:
            returns: Series of returns
        
        Returns:
            Profit Factor
        """
        gains = returns[returns > 0].sum()
        losses = abs(returns[returns < 0].sum())
        
        if losses == 0:
            return float('inf') if gains > 0 else 0.0
        
        return gains / losses
    
    @staticmethod
    def calculate_all_metrics(
        portfolio_values: pd.Series,
        returns: Optional[pd.Series] = None,
        risk_free_rate: float = 0.065
    ) -> Dict[str, float]:
        """
        Calculate all performance metrics.
        
        Args:
            portfolio_values: Series of portfolio values
            returns: Series of returns (if None, calculated from portfolio_values)
            risk_free_rate: Risk-free rate
        
        Returns:
            Dictionary with all metrics
        """
        if len(portfolio_values) < 2:
            logger.warning("Insufficient data for metrics calculation")
            return {}
        
        # Calculate returns if not provided
        if returns is None:
            returns = portfolio_values.pct_change().dropna()
        
        metrics = {
            # Return metrics
            'total_return': (portfolio_values.iloc[-1] - portfolio_values.iloc[0]) / portfolio_values.iloc[0],
            'annualized_return': (portfolio_values.iloc[-1] / portfolio_values.iloc[0]) ** (252 / len(portfolio_values)) - 1 if len(portfolio_values) > 0 else 0,
            'average_daily_return': returns.mean(),
            
            # Risk metrics
            'volatility': MetricsCalculator.calculate_volatility(returns),
            'downside_volatility': returns[returns < 0].std() * np.sqrt(252),
            'max_drawdown': MetricsCalculator.calculate_max_drawdown(portfolio_values),
            
            # Risk-adjusted metrics
            'sharpe_ratio': MetricsCalculator.calculate_sharpe_ratio(returns, risk_free_rate),
            'sortino_ratio': MetricsCalculator.calculate_sortino_ratio(returns, risk_free_rate),
            'calmar_ratio': MetricsCalculator.calculate_calmar_ratio(returns, portfolio_values),
            
            # Trading metrics
            'win_rate': MetricsCalculator.calculate_win_rate(returns),
            'profit_factor': MetricsCalculator.calculate_profit_factor(returns),
            'best_day': returns.max(),
            'worst_day': returns.min(),
            'avg_win': returns[returns > 0].mean(),
            'avg_loss': returns[returns < 0].mean(),
            
            # Period metrics
            'num_days': len(portfolio_values),
            'num_positive_days': (returns > 0).sum(),
            'num_negative_days': (returns < 0).sum(),
        }
        
        return metrics
    
    @staticmethod
    def calculate_rolling_metrics(
        portfolio_values: pd.Series,
        window: int = 30
    ) -> pd.DataFrame:
        """
        Calculate rolling metrics over time.
        
        Args:
            portfolio_values: Series of portfolio values
            window: Rolling window size (in days)
        
        Returns:
            DataFrame with rolling metrics
        """
        rolling_data = []
        
        for i in range(window, len(portfolio_values) + 1):
            window_values = portfolio_values.iloc[i-window:i]
            window_returns = window_values.pct_change().dropna()
            
            if len(window_returns) > 0:
                rolling_data.append({
                    'date': portfolio_values.index[i-1],
                    'return': (window_values.iloc[-1] - window_values.iloc[0]) / window_values.iloc[0],
                    'volatility': MetricsCalculator.calculate_volatility(window_returns),
                    'sharpe_ratio': MetricsCalculator.calculate_sharpe_ratio(window_returns),
                    'max_drawdown': MetricsCalculator.calculate_max_drawdown(window_values),
                })
        
        return pd.DataFrame(rolling_data)
