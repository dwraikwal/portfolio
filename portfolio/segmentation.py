"""Market cap segmentation for Indian equities."""

import logging
from typing import Dict, List, Optional
from enum import Enum

logger = logging.getLogger(__name__)


class MarketCapSegment(Enum):
    """Market cap segments."""
    LARGE_CAP = "LARGE_CAP"
    MID_CAP = "MID_CAP"
    SMALL_CAP = "SMALL_CAP"


class MarketCapSegmentation:
    """Classifies equities by market capitalization."""
    
    def __init__(
        self,
        large_cap_min: float = 500_000_000_000,  # 5 Lakh Cr
        mid_cap_min: float = 50_000_000_000      # 50k Cr
    ):
        """
        Initialize market cap segmentation.
        
        Args:
            large_cap_min: Minimum market cap for large cap (INR)
            mid_cap_min: Minimum market cap for mid cap (INR)
        """
        self.large_cap_min = large_cap_min
        self.mid_cap_min = mid_cap_min
    
    def classify(self, market_cap: float) -> MarketCapSegment:
        """
        Classify an equity based on market cap.
        
        Args:
            market_cap: Market capitalization in INR
        
        Returns:
            Market cap segment
        """
        if market_cap >= self.large_cap_min:
            return MarketCapSegment.LARGE_CAP
        elif market_cap >= self.mid_cap_min:
            return MarketCapSegment.MID_CAP
        else:
            return MarketCapSegment.SMALL_CAP
    
    def classify_multiple(
        self, 
        equities: Dict[str, float]
    ) -> Dict[str, MarketCapSegment]:
        """
        Classify multiple equities.
        
        Args:
            equities: Dictionary mapping ticker to market cap
        
        Returns:
            Dictionary mapping ticker to market cap segment
        """
        classifications = {}
        for ticker, market_cap in equities.items():
            classifications[ticker] = self.classify(market_cap)
            logger.debug(f"Classified {ticker} as {classifications[ticker].value}")
        
        return classifications
    
    def get_segment_list(
        self,
        equities: Dict[str, float],
        segment: MarketCapSegment
    ) -> List[str]:
        """
        Get list of equities in a specific segment.
        
        Args:
            equities: Dictionary mapping ticker to market cap
            segment: Target segment
        
        Returns:
            List of tickers in the segment
        """
        return [
            ticker for ticker, market_cap in equities.items()
            if self.classify(market_cap) == segment
        ]
    
    def get_segment_stats(
        self,
        equities: Dict[str, float]
    ) -> Dict[str, Dict]:
        """
        Get statistics for each segment.
        
        Args:
            equities: Dictionary mapping ticker to market cap
        
        Returns:
            Dictionary with segment statistics
        """
        classifications = self.classify_multiple(equities)
        
        stats = {
            'LARGE_CAP': {'count': 0, 'min': float('inf'), 'max': 0, 'avg': 0},
            'MID_CAP': {'count': 0, 'min': float('inf'), 'max': 0, 'avg': 0},
            'SMALL_CAP': {'count': 0, 'min': float('inf'), 'max': 0, 'avg': 0},
        }
        
        segment_values = {
            'LARGE_CAP': [],
            'MID_CAP': [],
            'SMALL_CAP': [],
        }
        
        # Collect values by segment
        for ticker, market_cap in equities.items():
            segment = classifications[ticker].value
            segment_values[segment].append(market_cap)
        
        # Calculate statistics
        for segment, values in segment_values.items():
            if values:
                stats[segment]['count'] = len(values)
                stats[segment]['min'] = min(values)
                stats[segment]['max'] = max(values)
                stats[segment]['avg'] = sum(values) / len(values)
        
        return stats
    
    def get_segment_distribution(
        self,
        equities: Dict[str, float]
    ) -> Dict[str, float]:
        """
        Get distribution of equities across segments.
        
        Args:
            equities: Dictionary mapping ticker to market cap
        
        Returns:
            Dictionary with percentage distribution
        """
        classifications = self.classify_multiple(equities)
        
        total = len(classifications)
        if total == 0:
            return {}
        
        segments = {
            'LARGE_CAP': 0,
            'MID_CAP': 0,
            'SMALL_CAP': 0,
        }
        
        for segment_enum in classifications.values():
            segments[segment_enum.value] += 1
        
        distribution = {
            segment: (count / total) * 100
            for segment, count in segments.items()
        }
        
        return distribution
    
    @staticmethod
    def nifty_50_check(ticker: str) -> bool:
        """Check if ticker is in Nifty 50 (simplified)."""
        nifty_50 = {
            'RELIANCE', 'TCS', 'HDFC', 'INFY', 'LT', 'HUL', 'MARUTI',
            'HDFC-Bank', 'Axis', 'ICICI', 'Wipro', 'NTPC', 'ITC', 'Kotak',
            'Sunpharma', 'Bajaj-FS', 'Nestlae', 'Hero', 'Britannia', 'CIPLA',
            'Bhartiartl', 'Sbin', 'M-M', 'Drreddy', 'Powergrid', 'LarsenT',
            'Techm', 'Hcltech', 'Mindtree', 'Lupin', 'PharmaC', 'Suntv',
            'Justdial', 'Dmart', 'Adanigreen', 'Adaniports', 'Bajajfinsv',
            'Bpcl', 'Divislab', 'Eil', 'Gail', 'Grasim', 'IOCL', 'Jswsteel',
        }
        return ticker.upper() in nifty_50
    
    @staticmethod
    def nifty_100_check(ticker: str) -> bool:
        """Check if ticker is likely in Nifty 100."""
        # Simplified - includes Nifty 50 + selected others
        return (
            MarketCapSegmentation.nifty_50_check(ticker) or
            ticker.upper() in ['ACC', 'ASHOKLEY', 'AURO', 'BANKINDIA']
        )
