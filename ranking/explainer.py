"""Ranking score explanation generator."""

import logging
from typing import Dict, Optional

logger = logging.getLogger(__name__)


class Explainer:
    """Explains ranking scores in detail."""
    
    def explain_score(
        self,
        ticker: str,
        score: float,
        factors: Dict[str, float]
    ) -> Dict:
        """
        Generate explanation for ranking score.
        
        Args:
            ticker: Equity ticker
            score: Overall score (0-100)
            factors: Dictionary of factor scores
        
        Returns:
            Dictionary with explanation details
        """
        explanation = {
            'ticker': ticker,
            'score': score,
            'rating': self._get_rating(score),
            'summary': self._generate_summary(score, factors),
            'strengths': self._identify_strengths(factors),
            'weaknesses': self._identify_weaknesses(factors),
            'factors': factors,
        }
        
        return explanation
    
    @staticmethod
    def _get_rating(score: float) -> str:
        """Get rating based on score."""
        if score >= 90:
            return "A+"
        elif score >= 80:
            return "A"
        elif score >= 70:
            return "B"
        elif score >= 60:
            return "C"
        elif score >= 50:
            return "D"
        else:
            return "F"
    
    @staticmethod
    def _generate_summary(score: float, factors: Dict[str, float]) -> str:
        """Generate summary explanation."""
        if score >= 80:
            return "Strong performer with solid fundamentals."
        elif score >= 60:
            return "Fair opportunity amid mixed signals."
        else:
            return "Limited upside potential at current valuation."
    
    @staticmethod
    def _identify_strengths(factors: Dict[str, float]) -> list:
        """Identify key strengths."""
        strengths = []
        
        if factors.get('roe', 0) > 20:
            strengths.append("Excellent ROE")
        if factors.get('growth', 0) > 15:
            strengths.append("Strong growth rate")
        if factors.get('momentum', 0) > 0:
            strengths.append("Positive momentum")
        
        return strengths
    
    @staticmethod
    def _identify_weaknesses(factors: Dict[str, float]) -> list:
        """Identify key weaknesses."""
        weaknesses = []
        
        if factors.get('debt_equity', 0) > 1.5:
            weaknesses.append("High debt levels")
        if factors.get('volatility', 0) > 25:
            weaknesses.append("High volatility")
        if factors.get('pe_ratio', 0) > 30:
            weaknesses.append("Elevated valuation")
        
        return weaknesses
