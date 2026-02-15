"""Equity factor analysis for ranking."""

import logging
from typing import Dict, Optional
import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)


class FactorAnalyzer:
    """Analyzes fundamental and technical factors."""
    
    def __init__(self, config=None):
        """Initialize factor analyzer."""
        self.config = config
    
    def calculate_revenue_growth(self, data: Dict) -> Optional[float]:
        """Calculate 5-year revenue CAGR."""
        if 'revenue_5y_ago' not in data or 'current_revenue' not in data:
            return None
        
        current = data['current_revenue']
        past = data['revenue_5y_ago']
        
        if past <= 0:
            return None
        
        cagr = (current / past) ** (1/5) - 1
        return cagr
    
    def calculate_earnings_growth(self, data: Dict) -> Optional[float]:
        """Calculate 5-year earnings CAGR."""
        if 'earnings_5y_ago' not in data or 'current_earnings' not in data:
            return None
        
        current = data['current_earnings']
        past = data['earnings_5y_ago']
        
        if past <= 0:
            return None
        
        cagr = (current / past) ** (1/5) - 1
        return cagr
    
    def calculate_momentum(self, prices: pd.Series) -> Optional[float]:
        """Calculate 52-week momentum (1-year return)."""
        if len(prices) < 252:
            return None
        
        current_price = prices.iloc[-1]
        price_1y_ago = prices.iloc[-252]
        
        if price_1y_ago <= 0:
            return None
        
        momentum = (current_price / price_1y_ago) - 1
        return momentum
    
    def calculate_trend_strength(self, prices: pd.Series, window: int = 200) -> Optional[float]:
        """Calculate trend strength (distance from 200-day MA)."""
        if len(prices) < window:
            return None
        
        ma_200 = prices.rolling(window=window).mean().iloc[-1]
        current_price = prices.iloc[-1]
        
        if ma_200 <= 0:
            return None
        
        trend_strength = (current_price / ma_200) - 1
        return trend_strength
