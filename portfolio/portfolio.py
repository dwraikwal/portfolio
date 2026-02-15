"""Portfolio management and tracking."""

import logging
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)


@dataclass
class Holding:
    """Represents a single holding in a portfolio."""
    
    ticker: str
    quantity: float
    avg_cost: float
    purchase_date: datetime
    sector: Optional[str] = None
    market_cap_segment: Optional[str] = None
    current_price: float = 0.0
    
    @property
    def cost_basis(self) -> float:
        """Total cost of holding."""
        return self.quantity * self.avg_cost
    
    @property
    def current_value(self) -> float:
        """Current market value."""
        return self.quantity * self.current_price
    
    @property
    def gain_loss(self) -> float:
        """Absolute gain/loss."""
        return self.current_value - self.cost_basis
    
    @property
    def gain_loss_pct(self) -> float:
        """Percentage gain/loss."""
        if self.cost_basis == 0:
            return 0.0
        return (self.gain_loss / self.cost_basis) * 100


@dataclass
class Transaction:
    """Represents a transaction (buy, sell, dividend)."""
    
    ticker: str
    transaction_type: str  # "BUY", "SELL", "DIVIDEND"
    quantity: float
    price: float
    date: datetime
    commission: float = 0.0


@dataclass
class Portfolio:
    """Main portfolio class."""
    
    portfolio_id: str
    name: str
    created_date: datetime = field(default_factory=datetime.now)
    holdings: Dict[str, Holding] = field(default_factory=dict)
    transactions: List[Transaction] = field(default_factory=list)
    currency: str = "INR"
    
    @property
    def total_invested(self) -> float:
        """Total amount invested (cost basis)."""
        return sum(holding.cost_basis for holding in self.holdings.values())
    
    @property
    def total_value(self) -> float:
        """Current portfolio value."""
        return sum(holding.current_value for holding in self.holdings.values())
    
    @property
    def total_gain_loss(self) -> float:
        """Total gain/loss in portfolio."""
        return sum(holding.gain_loss for holding in self.holdings.values())
    
    @property
    def total_gain_loss_pct(self) -> float:
        """Total percentage gain/loss."""
        if self.total_invested == 0:
            return 0.0
        return (self.total_gain_loss / self.total_invested) * 100
    
    @property
    def number_of_holdings(self) -> int:
        """Number of holdings."""
        return len([h for h in self.holdings.values() if h.quantity > 0])
    
    def add_holding(
        self,
        ticker: str,
        quantity: float,
        price: float,
        date: Optional[datetime] = None
    ) -> None:
        """Add or update a holding."""
        date = date or datetime.now()
        
        if ticker in self.holdings:
            holding = self.holdings[ticker]
            # Update average cost for additional purchase
            total_qty = holding.quantity + quantity
            if total_qty > 0:
                holding.avg_cost = (
                    (holding.quantity * holding.avg_cost + quantity * price) / total_qty
                )
            holding.quantity = total_qty
        else:
            holding = Holding(
                ticker=ticker,
                quantity=quantity,
                avg_cost=price,
                purchase_date=date
            )
            self.holdings[ticker] = holding
        
        # Record transaction
        self.transactions.append(
            Transaction(
                ticker=ticker,
                transaction_type="BUY",
                quantity=quantity,
                price=price,
                date=date
            )
        )
        
        logger.info(f"Added {quantity} shares of {ticker} at {price}")
    
    def remove_holding(self, ticker: str, quantity: float) -> None:
        """Remove/reduce a holding."""
        if ticker not in self.holdings:
            logger.warning(f"Holding {ticker} not found")
            return
        
        holding = self.holdings[ticker]
        if quantity >= holding.quantity:
            # Remove entire holding
            del self.holdings[ticker]
            logger.info(f"Removed holding {ticker}")
        else:
            # Reduce quantity
            holding.quantity -= quantity
            logger.info(f"Reduced {ticker} by {quantity} shares")
        
        # Record transaction
        self.transactions.append(
            Transaction(
                ticker=ticker,
                transaction_type="SELL",
                quantity=quantity,
                price=holding.current_price,
                date=datetime.now()
            )
        )
    
    def update_prices(self, prices: Dict[str, float]) -> None:
        """Update current prices for holdings."""
        for ticker, price in prices.items():
            if ticker in self.holdings:
                self.holdings[ticker].current_price = price
    
    def get_allocation(self) -> Dict[str, float]:
        """Get portfolio allocation by weight."""
        if self.total_value == 0:
            return {}
        
        allocation = {}
        for ticker, holding in self.holdings.items():
            allocation[ticker] = holding.current_value / self.total_value
        
        return allocation
    
    def get_sector_allocation(self) -> Dict[str, float]:
        """Get portfolio allocation by sector."""
        sector_values = {}
        for holding in self.holdings.values():
            if holding.sector:
                sector_values[holding.sector] = (
                    sector_values.get(holding.sector, 0) + holding.current_value
                )
        
        if self.total_value == 0:
            return {}
        
        return {
            sector: value / self.total_value 
            for sector, value in sector_values.items()
        }
    
    def get_segment_allocation(self) -> Dict[str, float]:
        """Get portfolio allocation by market cap segment."""
        segment_values = {}
        for holding in self.holdings.values():
            if holding.market_cap_segment:
                segment_values[holding.market_cap_segment] = (
                    segment_values.get(holding.market_cap_segment, 0) + holding.current_value
                )
        
        if self.total_value == 0:
            return {}
        
        return {
            segment: value / self.total_value 
            for segment, value in segment_values.items()
        }
    
    def to_dataframe(self) -> pd.DataFrame:
        """Convert holdings to DataFrame."""
        data = []
        for ticker, holding in self.holdings.items():
            data.append({
                'ticker': ticker,
                'quantity': holding.quantity,
                'avg_cost': holding.avg_cost,
                'current_price': holding.current_price,
                'cost_basis': holding.cost_basis,
                'current_value': holding.current_value,
                'gain_loss': holding.gain_loss,
                'gain_loss_pct': holding.gain_loss_pct,
                'weight': holding.current_value / self.total_value if self.total_value > 0 else 0,
                'sector': holding.sector,
                'segment': holding.market_cap_segment,
            })
        
        return pd.DataFrame(data)
