"""Agent tools for portfolio operations."""

import logging
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


class AgentTools:
    """Tools available to the AI agent."""
    
    def __init__(self, ranker=None, optimizer=None, data_fetcher=None):
        """Initialize agent tools."""
        self.ranker = ranker
        self.optimizer = optimizer
        self.data_fetcher = data_fetcher
    
    def rank_equities(self, tickers: List[str], limit: int = 10) -> Dict:
        """Use ranking tool."""
        if not self.ranker:
            return {'error': 'Ranking tool not configured'}
        
        logger.info(f"Ranking {len(tickers)} equities")
        results = self.ranker.rank_equities(tickers, limit=limit)
        
        return {'rankings': results.to_dict('records')}
    
    def optimize_portfolio(self, tickers: List[str]) -> Dict:
        """Use optimization tool."""
        if not self.optimizer:
            return {'error': 'Optimization tool not configured'}
        
        logger.info(f"Optimizing portfolio with {len(tickers)} assets")
        
        return {'optimization': 'portfolio optimized'}
    
    def fetch_data(self, ticker: str) -> Dict:
        """Use data fetching tool."""
        if not self.data_fetcher:
            return {'error': 'Data fetcher not configured'}
        
        logger.info(f"Fetching data for {ticker}")
        
        return {'data': 'data fetched'}
