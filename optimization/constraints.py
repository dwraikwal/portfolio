"""Portfolio optimization constraints."""

import logging
from typing import Dict, Optional

logger = logging.getLogger(__name__)


class ConstraintManager:
    """Manages portfolio constraints."""
    
    def __init__(self, constraints: Optional[Dict] = None):
        """Initialize constraint manager."""
        self.constraints = constraints or {}
    
    def validate_weights(self, weights: Dict[str, float]) -> bool:
        """Validate portfolio weights against constraints."""
        # Check sum equals 1
        total_weight = sum(weights.values())
        if abs(total_weight - 1.0) > 0.01:
            logger.warning(f"Weights sum to {total_weight}, expected 1.0")
            return False
        
        # Check individual position limits
        min_weight = self.constraints.get('min_weight', 0.01)
        max_weight = self.constraints.get('max_weight', 0.3)
        
        for ticker, weight in weights.items():
            if weight < min_weight or weight > max_weight:
                logger.warning(f"{ticker} weight {weight} outside bounds [{min_weight}, {max_weight}]")
                return False
        
        return True
