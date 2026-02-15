"""Mathematical models for portfolio optimization."""

import numpy as np
from typing import Tuple


class OptimizationModel:
    """Base class for optimization models."""
    
    @staticmethod
    def calculate_portfolio_return(
        weights: np.ndarray,
        expected_returns: np.ndarray
    ) -> float:
        """Calculate portfolio expected return."""
        return np.dot(weights, expected_returns)
    
    @staticmethod
    def calculate_portfolio_volatility(
        weights: np.ndarray,
        covariance_matrix: np.ndarray
    ) -> float:
        """Calculate portfolio volatility."""
        variance = np.dot(weights, np.dot(covariance_matrix, weights))
        volatility = np.sqrt(variance)
        return volatility
    
    @staticmethod
    def calculate_sharpe_ratio(
        weights: np.ndarray,
        expected_returns: np.ndarray,
        covariance_matrix: np.ndarray,
        risk_free_rate: float = 0.065
    ) -> float:
        """Calculate portfolio Sharpe ratio."""
        portfolio_return = OptimizationModel.calculate_portfolio_return(weights, expected_returns)
        portfolio_volatility = OptimizationModel.calculate_portfolio_volatility(weights, covariance_matrix)
        
        if portfolio_volatility == 0:
            return 0.0
        
        sharpe = (portfolio_return - risk_free_rate) / portfolio_volatility
        return sharpe
