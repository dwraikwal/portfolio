# System Architecture

## Overview

The Indian Equity Portfolio Management System is built using a modular, layered architecture designed for scalability, maintainability, and performance. The system separates concerns into distinct layers:

1. **Data Layer**: Handles all data ingestion, processing, and caching
2. **Business Logic Layer**: Implements ranking, portfolio management, and optimization
3. **Agent Layer**: Provides intelligent decision-making and recommendations
4. **API Layer**: Exposes functionality via RESTful endpoints
5. **Presentation Layer**: Delivers interactive UI via Streamlit

## High-Level Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                    Presentation Layer                            │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────┐  │
│  │  Streamlit UI    │  │  FastAPI Docs    │  │  Mobile API  │  │
│  │  Dashboard       │  │                  │  │              │  │
│  └────────┬─────────┘  └────────┬─────────┘  └──────┬───────┘  │
└───────────┼────────────────────┼──────────────────┼─────────────┘
            │                    │                  │
┌───────────┼────────────────────┼──────────────────┼─────────────┐
│           │          API Layer (FastAPI)          │             │
│  ┌────────▼────────────────────────────────────┬──▼──────────┐  │
│  │  Route Handlers                            │  Auth Layer │  │
│  │  - Portfolio Routes                        │  - JWT Tokens
│  │  - Ranking Routes                          │  - User Mgmt │
│  │  - Agent Routes                            │              │  │
│  │  - Data Routes                             └──────────────┘  │
│  └────────┬─────────────────────────────────────────────────────┘
└───────────┼────────────────────────────────────────────────────┘
            │
┌───────────┼────────────────────────────────────────────────────┐
│           │         Agent & Business Logic Layer               │
│  ┌────────▼─────────┐  ┌─────────────┐  ┌─────────────────┐  │
│  │  Agent Engine    │  │  Ranking    │  │  Portfolio      │  │
│  │  - Query Parser  │  │  Engine     │  │  Management     │  │
│  │  - Tool Selector │  │  - Factors  │  │  - Metrics      │  │
│  │  - LLM Interface │  │  - Scoring  │  │  - Segmentation │  │
│  └──────────────────┘  │  - Ranking  │  └─────────────────┘  │
│                        └─────────────┘                         │
│  ┌──────────────────┐  ┌─────────────────────────────────┐    │
│  │ Optimization     │  │ Market Cap Segmentation         │    │
│  │ Engine           │  │ - Classification Logic          │    │
│  │ - Mean-Variance  │  │ - Threshold Management          │    │
│  │ - Risk Parity    │  │ - Growth Tracking               │    │
│  │ - Constraints    │  └─────────────────────────────────┘    │
│  └──────────────────┘                                         │
└───────────┬────────────────────────────────────────────────────┘
            │
┌───────────┼────────────────────────────────────────────────────┐
│           │              Cache Layer (Redis/Local)             │
│  ┌────────▼──────────────────────────────────────────────────┐ │
│  │  - Time-series cache                                      │ │
│  │  - Ranking scores cache                                  │ │
│  │  - Portfolio summaries cache                             │ │
│  └──────────────────────────────────────────────────────────┘ │
└───────────┼────────────────────────────────────────────────────┘
            │
┌───────────┼────────────────────────────────────────────────────┐
│           │              Data Layer                             │
│  ┌────────▼──────────────────────────────────────────────────┐ │
│  │  Data Fetcher & Processor                                 │ │
│  │  ├─ Yahoo Finance API                                    │ │
│  │  ├─ NSE Official API                                     │ │
│  │  ├─ Web Scraping (Financial Metrics)                     │ │
│  │  └─ Local Cache Management                               │ │
│  └──────────────────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────────────────┘
            │
┌───────────▼────────────────────────────────────────────────────┐
│                    Data Sources (External)                      │
│  ├─ NSE India Official                                          │
│  ├─ BSE India Official                                          │
│  ├─ Yahoo Finance                                               │
│  ├─ Alpha Vantage                                               │
│  └─ Screener.in                                                 │
└────────────────────────────────────────────────────────────────┘
```

## Components

### 1. Data Layer (`data/`)

**Responsibility**: Fetch, validate, and process market data

**Key Components**:
- **DataFetcher**: Multi-source data fetching with fallback logic
  - Fetches OHLCV data
  - Retrieves financial metrics (P/E, ROE, etc.)
  - Gets market cap and sector information
  - Implements retry logic and error handling

- **DataProcessor**: Data cleaning and standardization
  - Validates data quality
  - Fills missing values
  - Normalizes time series
  - Calculates technical indicators

- **Cache**: High-performance caching layer
  - In-memory cache (for recent data)
  - File-based cache (for historical data)
  - TTL-based cache invalidation
  - Efficient memory management

**Design Pattern**: Factory + Strategy Pattern for flexible data source selection

### 2. Business Logic Layer

#### 2.1 Ranking Engine (`ranking/`)

**Responsibility**: Score equities based on multiple factors

**Components**:
- **FactorAnalyzer**: Computes fundamental and technical factors
  - Fundamental: Revenue growth, earnings growth, ROE, debt ratio
  - Technical: Momentum, trend strength, volatility
  - Risk: Beta, idiosyncratic risk, drawdown

- **EquityRanker**: Main ranking logic
  - Applies weighted scoring
  - Handles normalization
  - Produces ranked lists with explanations

- **Explainer**: Generates interpretable score breakdowns
  - Factor contributions
  - Reasoning for scores
  - Alternative explanations

**Scoring Model**:
```
Score = 0.4 * Fundamental_Score + 0.3 * Technical_Score + 
        0.2 * Risk_Score + 0.1 * Market_Score
```

#### 2.2 Portfolio Management (`portfolio/`)

**Responsibility**: Track and analyze portfolio performance

**Components**:
- **Portfolio**: Core portfolio object
  - Holds positions (ticker, quantity, cost basis)
  - Tracks transactions (buy, sell, dividend)
  - Calculates net worth

- **MetricsCalculator**: Performance metrics computation
  - Daily/Monthly/Annual returns
  - Cumulative returns
  - Volatility (annualized)
  - Sharpe ratio
  - Drawdown analysis
  - Win/loss ratio

- **MarketCapSegmentation**: Equity classification
  - Classifies by market cap thresholds
  - Large Cap: Top 100 companies
  - Mid Cap: 101-250 companies
  - Small Cap: 251+ companies

#### 2.3 Optimization Engine (`optimization/`)

**Responsibility**: Generate optimal allocations

**Algorithms**:
- **Mean-Variance Optimization**
  - Maximizes Sharpe ratio
  - Subject to constraints

- **Risk Parity**
  - Equal risk contribution from each position
  - Useful for diversified portfolios

- **Custom Optimization**
  - User-defined objective
  - Multiple constraint types

**Constraints Manager**:
- Position limits (min/max weight)
- Sector allocation limits
- Turnover constraints
- Liquidity requirements
- Box constraints

### 3. Agent Layer (`agent/`)

**Responsibility**: Intelligent decision making and recommendations

**Components**:
- **PortfolioAgent**: Main agent orchestrator
  - Query understanding
  - Tool selection
  - Response generation

- **AgentTools**: Tool implementations
  - Ranking tool
  - Optimization tool
  - Portfolio analysis tool
  - Data lookup tool

- **LLMInterface**: LLM integration
  - Supports multiple LLM providers
  - Prompt engineering
  - Response parsing

- **RulesEngine**: Rule-based logic
  - Heuristic recommendations
  - Risk-based filtering
  - Portfolio constraints

**Agent Workflow**:
1. Parse user query
2. Extract intent (recommend, analyze, optimize, explain)
3. Select appropriate tools
4. Execute tools with parameters
5. Aggregate results
6. Generate natural language response

### 4. API Layer (`api/`)

**Responsibility**: RESTful interface to all system capabilities

**Technology**: FastAPI with Pydantic validation

**Routes**:
- `/api/portfolio/` - Portfolio management
- `/api/ranking/` - Equity ranking
- `/api/agent/` - AI agent interface
- `/api/data/` - Market data
- `/api/segments/` - Market cap segments
- `/api/portfolio/metrics/` - Performance metrics

**Features**:
- Automatic API documentation (Swagger)
- Request validation
- Error handling
- Logging
- Rate limiting (optional)

### 5. Presentation Layer (`ui/`)

**Responsibility**: User interface for portfolio management

**Technology**: Streamlit (rapid development, good for finance dashboards)

**Features**:
- Interactive portfolio dashboard
- Real-time performance tracking
- Ranking visualization
- Portfolio optimizer UI
- AI agent chatbot
- Export capabilities

## Data Flow

### Portfolio Creation & Tracking Flow

```
User Input
    ↓
Portfolio Manager
    ↓
Data Fetcher → Yahoo Finance / NSE API
    ↓
Data Processor → Validate, Clean, Normalize
    ↓
Cache Layer → Store processed data
    ↓
Metrics Calculator → Compute performance metrics
    ↓
Database/JSON Store
    ↓
Dashboard / API Response
```

### Ranking Generation Flow

```
User Request (equity list)
    ↓
Data Fetcher → Get fundamental and technical data
    ↓
Factor Analyzer → Compute all factors
    ↓
Equity Ranker → Score equations
    ↓
Explainer → Generate explanations
    ↓
Sort & Filter
    ↓
API Response / UI Display
```

### Agent Query Flow

```
User Natural Language Query
    ↓
LLM Query Parser → Extract intent
    ↓
Tool Selector → Choose tools to use
    ↓
Tool Executor
    ├─ Data Tool (if data needed)
    ├─ Ranking Tool (if scoring needed)
    └─ Optimization Tool (if optimization needed)
    ↓
Results Aggregator → Combine outputs
    ↓
LLM Response Generator → Natural language response
    ↓
User-facing Response
```

## Database Schema

### Portfolio Table
```sql
portfolios {
  id: UUID (PK)
  name: String
  user_id: UUID (FK)
  created_at: DateTime
  updated_at: DateTime
  total_value: Decimal
  currency: String (default: 'INR')
}
```

### Holdings Table
```sql
holdings {
  id: UUID (PK)
  portfolio_id: UUID (FK)
  ticker: String
  quantity: Decimal
  avg_cost: Decimal
  current_price: Decimal
  last_updated: DateTime
  sector: String
  market_cap_segment: Enum (LARGE_CAP, MID_CAP, SMALL_CAP)
}
```

### Transactions Table
```sql
transactions {
  id: UUID (PK)
  portfolio_id: UUID (FK)
  ticker: String
  type: Enum (BUY, SELL, DIVIDEND)
  quantity: Decimal
  price: Decimal
  commission: Decimal
  date: DateTime
}
```

### EquityMetrics Table
```sql
equity_metrics {
  ticker: String (PK)
  date: DateTime (PK)
  revenue_growth_5y: Float
  earnings_growth_5y: Float
  roe: Float
  pe_ratio: Float
  debt_equity: Float
  momentum_52w: Float
  volatility: Float
  beta: Float
  market_cap: Decimal
  sector: String
  rank_score: Float
  updated_at: DateTime
}
```

## Deployment Architecture

### Single Server Deployment
```
┌─────────────────────────────────────┐
│         Single Server (AWS/GCP)     │
│  ├─ Streamlit UI                    │
│  ├─ FastAPI Server                  │
│  ├─ Scheduler (for data updates)    │
│  └─ SQLite / PostgreSQL             │
└─────────────────────────────────────┘
```

### Kubernetes Deployment
```
┌──────────────────────────────────────────────┐
│         Kubernetes Cluster                    │
│  ┌────────────────────────────────────────┐  │
│  │  API Pod (FastAPI - Scale: 2-5)        │  │
│  └────────────────────────────────────────┘  │
│  ┌────────────────────────────────────────┐  │
│  │  UI Pod (Streamlit - Scale: 1-2)       │  │
│  └────────────────────────────────────────┘  │
│  ┌────────────────────────────────────────┐  │
│  │  Worker Pod (Data Aggregation)         │  │
│  └────────────────────────────────────────┘  │
│  ┌────────────────────────────────────────┐  │
│  │  Database (PostgreSQL StatefulSet)     │  │
│  └────────────────────────────────────────┘  │
│  ┌────────────────────────────────────────┐  │
│  │  Cache (Redis)                         │  │
│  └────────────────────────────────────────┘  │
└──────────────────────────────────────────────┘
```

## Security Considerations

1. **Authentication**: JWT token-based auth for API
2. **Authorization**: Role-based access control (RBAC)
3. **Data Protection**: Encryption at rest and in transit
4. **API Security**: Rate limiting, input validation
5. **Database**: SQL injection prevention, encrypted passwords
6. **Secrets Management**: Environment variables, vault services

## Performance Optimization

1. **Caching Strategy**: Multi-level caching (memory, disk, distributed)
2. **Database Indexing**: Indexes on frequently queried columns
3. **Async Operations**: Async/await for I/O bound operations
4. **Batch Operations**: Bulk data processing where possible
5. **Query Optimization**: Efficient aggregations and joins

## Monitoring & Logging

1. **Logging**: Structured logging with JSON output
2. **Metrics**: Prometheus metrics for system health
3. **Tracing**: Distributed tracing for request tracking
4. **Alerting**: Slack/email alerts for critical issues
5. **Health Checks**: Regular health checks for all services

## Technology Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Streamlit, Plotly |
| API | FastAPI, Pydantic |
| Backend Logic | Python 3.10+ |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn |
| Optimization | SciPy, CVXPY |
| Caching | Redis, Disk Cache |
| Database | PostgreSQL / SQLite |
| Deployment | Docker, Kubernetes, AWS |
| Monitoring | Prometheus, ELK Stack |

## Scalability Considerations

1. **Horizontal Scaling**: Multiple API instances behind load balancer
2. **Vertical Scaling**: Increase compute power for data processing
3. **Database Scaling**: Read replicas, sharding based on user ID
4. **Cache Scaling**: Distributed Redis cache
5. **Task Queue**: Celery for async tasks (optional)

## Version History

- v1.0.0: Initial release with core features
- v1.1.0: Advanced visualization and ML features (planned)
- v2.0.0: Microservices architecture (planned)
