"""Configuration settings for the portfolio management system."""

import os
from typing import Optional
from dataclasses import dataclass, field


@dataclass
class DataSourceConfig:
    """Data source configuration."""
    
    yahoo_finance_enabled: bool = True
    nse_api_enabled: bool = False
    screener_enabled: bool = True
    cache_ttl_hours: int = 24
    retry_attempts: int = 3
    timeout_seconds: int = 30


@dataclass
class RankingConfig:
    """Ranking engine configuration."""
    
    fundamental_weight: float = 0.40
    technical_weight: float = 0.30
    risk_weight: float = 0.20
    market_weight: float = 0.10
    
    # Factor specific configs
    min_revenue_growth: float = -0.2  # Allow negative growth
    min_roe: float = 0.05
    max_debt_equity: float = 2.5
    
    # Large/Mid/Small cap thresholds (in INR)
    large_cap_min: float = 500_000_000_000  # 5 Lakh Cr
    mid_cap_min: float = 50_000_000_000     # 50k Cr
    small_cap_min: float = 0


@dataclass
class OptimizationConfig:
    """Portfolio optimization configuration."""
    
    min_position_weight: float = 0.05
    max_position_weight: float = 0.25
    max_concentration_3: float = 0.60  # Top 3 holdings
    max_sector_weight: float = 0.40
    min_positions: int = 5
    max_positions: int = 20
    
    # Optimization parameters
    target_return: float = 12.0  # 12% annual return
    max_volatility: float = 15.0  # 15% annual volatility
    risk_free_rate: float = 0.065  # 6.5% (Indian Govt securities)


@dataclass
class PortfolioConfig:
    """Portfolio configuration."""
    
    default_currency: str = "INR"
    default_brokerage_fee: float = 0.001  # 0.1%
    default_slippage: float = 0.0005  # 0.05%
    default_tax_rate: float = 0.0  # No tax by default


@dataclass
class AgentConfig:
    """AI Agent configuration."""
    
    llm_provider: str = "anthropic"  # "anthropic", "openai", "local"
    llm_model: str = "claude-3-haiku-20240307"
    max_recommendations: int = 10
    confidence_threshold: float = 0.7
    use_cache: bool = True
    cache_ttl_minutes: int = 60
    
    # Tool configurations
    use_ranking_tool: bool = True
    use_optimization_tool: bool = True
    use_data_tool: bool = True
    use_analytics_tool: bool = True


@dataclass
class APIConfig:
    """FastAPI configuration."""
    
    host: str = "0.0.0.0"
    port: int = 8000
    workers: int = 4
    reload: bool = False
    log_level: str = "INFO"
    
    # Security
    secret_key: str = "your-secret-key-change-in-production"
    algorithm: str = "HS256"
    token_expire_minutes: int = 60 * 24  # 24 hours
    
    # Rate limiting
    rate_limit_per_hour: int = 100
    rate_limit_burst: int = 10


@dataclass
class UIConfig:
    """Streamlit UI configuration."""
    
    page_title: str = "Portfolio Management System"
    page_icon: str = "📊"
    layout: str = "wide"
    initial_sidebar_state: str = "expanded"
    
    # Theme
    theme: str = "dark"  # "light" or "dark"
    primary_color: str = "#00A36F"  # NSE green
    background_color: str = "#F8F9F9"
    secondary_background_color: str = "#E8EAED"


@dataclass
class DatabaseConfig:
    """Database configuration."""
    
    # SQLite for development, PostgreSQL for production
    database_url: str = "sqlite:///./portfolio.db"
    echo_sql: bool = False
    pool_size: int = 20
    max_overflow: int = 40


@dataclass
class CacheConfig:
    """Cache configuration."""
    
    cache_type: str = "memory"  # "memory", "redis", "disk"
    redis_url: str = "redis://localhost:6379/0"
    disk_cache_dir: str = "./data/cache"
    default_ttl_seconds: int = 3600 * 24  # 24 hours


@dataclass
class LoggingConfig:
    """Logging configuration."""
    
    level: str = "INFO"
    format_string: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    file: Optional[str] = "./logs/portfolio.log"
    json_format: bool = True


@dataclass
class Settings:
    """Main settings class combining all configurations."""
    
    # Environment
    env: str = os.getenv("ENV", "development")
    debug: bool = os.getenv("DEBUG", "false").lower() == "true"
    
    # Configurations
    data_source: DataSourceConfig = field(default_factory=DataSourceConfig)
    ranking: RankingConfig = field(default_factory=RankingConfig)
    optimization: OptimizationConfig = field(default_factory=OptimizationConfig)
    portfolio: PortfolioConfig = field(default_factory=PortfolioConfig)
    agent: AgentConfig = field(default_factory=AgentConfig)
    api: APIConfig = field(default_factory=APIConfig)
    ui: UIConfig = field(default_factory=UIConfig)
    database: DatabaseConfig = field(default_factory=DatabaseConfig)
    cache: CacheConfig = field(default_factory=CacheConfig)
    logging: LoggingConfig = field(default_factory=LoggingConfig)
    
    def __post_init__(self):
        """Load environment-specific overrides."""
        if self.env == "production":
            self.debug = False
            self.api.reload = False
            self.database.echo_sql = False
        elif self.env == "testing":
            self.debug = True
            self.database.database_url = "sqlite:///:memory:"
    
    @classmethod
    def from_env(cls) -> "Settings":
        """Create Settings from environment variables."""
        return cls(
            env=os.getenv("ENV", "development"),
            debug=os.getenv("DEBUG", "false").lower() == "true",
        )


# Global settings instance
settings = Settings.from_env()
