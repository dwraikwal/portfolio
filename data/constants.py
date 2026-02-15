"""Constants for data sources and configurations."""

# NSE/BSE Ticker Suffixes
NSE_SUFFIX = ".NS"
BSE_SUFFIX = ".BO"
DEFAULT_EXCHANGE = "NSE"

# Market Cap Thresholds (in INR)
LARGE_CAP_THRESHOLD = 500_000_000_000  # 5 Lakh Crore
MID_CAP_THRESHOLD = 50_000_000_000      # 50k Crore
SMALL_CAP_THRESHOLD = 0

# Common Sectors
SECTORS = {
    'IT': ['INFY', 'TCS', 'WIPRO', 'HCL-Tech', 'Tech-M', 'Mindtree'],
    'Finance': ['HDFC', 'ICICI', 'Axis', 'Kotak', 'SBIN'],
    'Pharma': ['Cipla', 'LUPIN', 'Dr-Reddy', 'Pharmac', 'SunPharma'],
    'Auto': ['Maruti', 'Hero', 'M-M', 'Bajaj', 'ASHOKLEY'],
    'FMCG': ['HUL', 'ITC', 'Britannia', 'Nestlae', 'Godrej'],
    'Energy': ['RIL', 'NTPC', 'PowerGrid', 'IOCL', 'BPCL'],
}

# Date Formats
DATE_FORMAT = "%Y-%m-%d"
DATETIME_FORMAT = "%Y-%m-%d %H:%M:%S"

# Data Update Frequency
UPDATE_FREQ_INTRADAY = "1h"      # 1 hour
UPDATE_FREQ_DAILY = "1d"          # 1 day
UPDATE_FREQ_WEEKLY = "1w"         # 1 week
UPDATE_FREQ_MONTHLY = "1mo"       # 1 month

# Risk-Free Rate (Indian Government Securities)
RISK_FREE_RATE = 0.065  # 6.5% per annum

# Trading Days Per Year
TRADING_DAYS_PER_YEAR = 252

# Data Source URLs
class DataSources:
    """URLs and endpoints for data sources."""
    
    # Yahoo Finance (no auth required)
    YFINANCE_BASE = "https://query1.finance.yahoo.com"
    
    # NSE Official (requires authentication)
    NSE_BASE = "https://www.nseindia.com"
    NSE_API = "https://www.nseindia.com/api"
    
    # Screener.in (for Indian equities metrics)
    SCREENER_BASE = "https://www.screener.in"
    
    # Alpha Vantage (requires API key)
    ALPHA_VANTAGE_BASE = "https://www.alphavantage.co"
