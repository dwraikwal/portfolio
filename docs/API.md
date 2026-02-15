# API Reference

Complete RESTful API documentation for the Indian Equity Portfolio Management System.

## Base URL

```
http://localhost:8000/api
```

## Authentication

All endpoints require Bearer token authentication:

```bash
Authorization: Bearer <your_jwt_token>
```

Obtain token via login endpoint.

## Response Format

All responses are JSON with standard format:

**Success Response**:
```json
{
  "success": true,
  "data": {...},
  "message": "Operation successful"
}
```

**Error Response**:
```json
{
  "success": false,
  "error": "Error code",
  "message": "Detailed error message",
  "details": {...}
}
```

## Endpoints

### Portfolio Management

#### 1. Get Portfolio Summary
```
GET /portfolio/summary/{portfolio_id}
```

**Response**:
```json
{
  "success": true,
  "data": {
    "portfolio_id": "uuid",
    "name": "My Portfolio",
    "total_value": 5000000.00,
    "total_invested": 4800000.00,
    "current_pl": 200000.00,
    "current_pl_percent": 4.17,
    "holdings_count": 12,
    "sectors": {
      "IT": 35.5,
      "Finance": 25.0,
      "Pharma": 20.0,
      "Energy": 19.5
    },
    "market_cap_allocation": {
      "LARGE_CAP": 60.0,
      "MID_CAP": 30.0,
      "SMALL_CAP": 10.0
    },
    "last_updated": "2026-02-15T10:30:00Z"
  }
}
```

#### 2. Get Portfolio Holdings
```
GET /portfolio/holdings/{portfolio_id}
?sort_by=value&order=desc&limit=20
```

**Query Parameters**:
- `sort_by`: ticker, value, return, weight (default: ticker)
- `order`: asc, desc (default: asc)
- `limit`: max results (default: 50)

**Response**:
```json
{
  "success": true,
  "data": {
    "holdings": [
      {
        "ticker": "INFY",
        "company_name": "Infosys Limited",
        "quantity": 100,
        "avg_cost": 2500.00,
        "current_price": 2800.00,
        "total_value": 280000.00,
        "total_invested": 250000.00,
        "gain_loss": 30000.00,
        "gain_loss_percent": 12.0,
        "weight": 5.6,
        "sector": "IT",
        "market_cap_segment": "LARGE_CAP",
        "last_updated": "2026-02-15T10:30:00Z"
      }
    ],
    "total_holdings": 1,
    "total_value": 5000000.00
  }
}
```

#### 3. Add Position to Portfolio
```
POST /portfolio/add
```

**Request Body**:
```json
{
  "portfolio_id": "uuid",
  "ticker": "INFY",
  "quantity": 50,
  "price": 2800.00,
  "date": "2026-02-15",
  "commission": 500.00
}
```

**Response**:
```json
{
  "success": true,
  "data": {
    "holding_id": "uuid",
    "ticker": "INFY",
    "quantity": 50,
    "current_value": 140000.00,
    "transaction_id": "uuid"
  },
  "message": "Position added successfully"
}
```

#### 4. Remove Position from Portfolio
```
DELETE /portfolio/{portfolio_id}/holdings/{ticker}
```

**Response**:
```json
{
  "success": true,
  "message": "Position removed successfully"
}
```

#### 5. Get Portfolio Metrics
```
GET /portfolio/{portfolio_id}/metrics
?period=1y&frequency=daily
```

**Query Parameters**:
- `period`: 1mo, 3mo, 6mo, 1y, 3y, 5y, all (default: 1y)
- `frequency`: daily, weekly, monthly (default: daily)

**Response**:
```json
{
  "success": true,
  "data": {
    "total_return": 12.5,
    "annualized_return": 12.5,
    "volatility": 15.3,
    "sharpe_ratio": 0.82,
    "max_drawdown": -8.5,
    "calmar_ratio": 1.47,
    "sortino_ratio": 1.23,
    "win_rate": 65.0,
    "profit_factor": 1.85,
    "best_day": 5.2,
    "worst_day": -4.8,
    "avg_win": 0.95,
    "avg_loss": -0.73
  }
}
```

### Ranking & Scoring

#### 1. Get Equity Rankings
```
GET /ranking/scores
?limit=10&factors=revenue_growth,roe,momentum&market_cap=LARGE_CAP
```

**Query Parameters**:
- `limit`: max results (default: 50)
- `factors`: comma-separated factor names
- `market_cap`: LARGE_CAP, MID_CAP, SMALL_CAP
- `sector`: specific sector name
- `min_score`: minimum rank score (0-100)

**Response**:
```json
{
  "success": true,
  "data": {
    "rankings": [
      {
        "rank": 1,
        "ticker": "TCS",
        "company_name": "Tata Consultancy Services",
        "score": 92.5,
        "market_cap_segment": "LARGE_CAP",
        "sector": "IT",
        "price": 3500.00,
        "market_cap": 15000000000000.00,
        "factors": {
          "revenue_growth": 85.0,
          "roe": 95.0,
          "momentum": 88.5,
          "pe_ratio": 25.0,
          "debt_equity": 10.0
        },
        "trend": "up"
      }
    ],
    "total_ranked": 1,
    "generated_at": "2026-02-15T10:30:00Z"
  }
}
```

#### 2. Get Factor Details
```
GET /ranking/factors/{ticker}
```

**Response**:
```json
{
  "success": true,
  "data": {
    "ticker": "INFY",
    "company_name": "Infosys Limited",
    "fundamental_factors": {
      "revenue_growth_5y": 12.3,
      "earnings_growth_5y": 15.6,
      "roe": 28.5,
      "pe_ratio": 22.0,
      "debt_equity": 0.15
    },
    "technical_factors": {
      "momentum_52w": 18.5,
      "trend_strength": 0.75,
      "volatility": 18.0,
      "volume_trend": "increasing"
    },
    "risk_factors": {
      "beta": 1.1,
      "idiosyncratic_risk": 0.12,
      "max_drawdown": -8.9
    },
    "market_factors": {
      "relative_strength": 0.85,
      "sector_trend": "bullish"
    }
  }
}
```

#### 3. Get Ranking Explanation
```
GET /ranking/explain/{ticker}
```

**Response**:
```json
{
  "success": true,
  "data": {
    "ticker": "INFY",
    "score": 87.5,
    "explanation": "Strong fundamental factors with good earnings growth...",
    "key_strengths": [
      "Excellent ROE of 28.5%",
      "Consistent revenue growth",
      "Strong momentum"
    ],
    "areas_of_concern": [
      "Elevated PE ratio compared to peers"
    ],
    "score_breakdown": {
      "fundamentals": 90.0,
      "technicals": 85.0,
      "risk": 80.0,
      "market_factors": 88.0
    }
  }
}
```

### Market Data

#### 1. Get Equity Data
```
GET /data/equity/{ticker}
?period=1y&interval=daily
```

**Query Parameters**:
- `period`: 1mo, 3mo, 6mo, 1y, 3y, 5y, all
- `interval`: daily, weekly, monthly

**Response**:
```json
{
  "success": true,
  "data": {
    "ticker": "INFY",
    "company_name": "Infosys Limited",
    "sector": "IT",
    "market_cap": 12000000000000.00,
    "current_price": 2800.00,
    "pe_ratio": 22.0,
    "market_cap_segment": "LARGE_CAP",
    "historical_data": [
      {
        "date": "2026-02-15",
        "open": 2750.00,
        "high": 2850.00,
        "low": 2745.00,
        "close": 2800.00,
        "volume": 5000000,
        "dividend": 0
      }
    ]
  }
}
```

#### 2. Get Sector Data
```
GET /data/sector/{sector}
?period=3mo
```

**Response**:
```json
{
  "success": true,
  "data": {
    "sector": "IT",
    "total_companies": 150,
    "average_pe": 22.5,
    "average_roe": 25.0,
    "sector_trend": "bullish",
    "top_performers": [
      {"ticker": "TCS", "return": 15.0},
      {"ticker": "INFY", "return": 12.5}
    ],
    "sector_performance": 13.2
  }
}
```

### Market Cap Segments

#### 1. Get Large Cap Equities
```
GET /segments/large-cap
?limit=20&sort_by=market_cap
```

**Response**:
```json
{
  "success": true,
  "data": {
    "segment": "LARGE_CAP",
    "count": 100,
    "equities": [
      {
        "rank": 1,
        "ticker": "RELIANCE",
        "market_cap": 20000000000000.00,
        "current_price": 2500.00,
        "pe_ratio": 20.0,
        "dividend_yield": 1.5
      }
    ]
  }
}
```

#### 2. Get Mid Cap Equities
```
GET /segments/mid-cap?limit=20
```

#### 3. Get Small Cap Equities
```
GET /segments/small-cap?limit=20
```

### AI Agent Interface

#### 1. Chat with Agent
```
POST /agent/chat
```

**Request Body**:
```json
{
  "query": "Recommend 5 large cap stocks for conservative investors",
  "context": {
    "portfolio_id": "uuid",
    "risk_tolerance": "conservative",
    "investment_horizon": "long_term"
  }
}
```

**Response**:
```json
{
  "success": true,
  "data": {
    "response": "Based on your conservative profile, I recommend...",
    "recommendations": [
      {
        "ticker": "TCS",
        "score": 92.5,
        "reason": "Strong fundamentals and consistent returns"
      }
    ],
    "confidence_level": 0.95,
    "source_tools": ["ranking", "portfolio_optimizer"]
  }
}
```

#### 2. Get Portfolio Recommendations
```
POST /agent/recommend
```

**Request Body**:
```json
{
  "portfolio_id": "uuid",
  "allocation_type": "mean_variance",
  "constraints": {
    "max_position_weight": 0.15,
    "min_position_weight": 0.05,
    "target_return": 12.0,
    "risk_tolerance": "moderate"
  }
}
```

**Response**:
```json
{
  "success": true,
  "data": {
    "recommendations": [
      {
        "ticker": "INFY",
        "target_weight": 0.12,
        "current_weight": 0.10,
        "action": "increase",
        "reason": "Strong fundamentals"
      }
    ],
    "expected_return": 12.5,
    "expected_volatility": 14.2,
    "expected_sharpe_ratio": 0.88
  }
}
```

#### 3. Get Rebalancing Suggestions
```
POST /agent/rebalance
```

**Request Body**:
```json
{
  "portfolio_id": "uuid",
  "drift_tolerance": 0.02,
  "transaction_limit": 5
}
```

**Response**:
```json
{
  "success": true,
  "data": {
    "rebalancing_needed": true,
    "drift": 0.035,
    "transactions": [
      {
        "type": "sell",
        "ticker": "WIPRO",
        "shares": 50,
        "estimated_proceeds": 75000.00
      }
    ],
    "total_estimated_cost": 500.00
  }
}
```

### Portfolio Optimization

#### 1. Optimize Portfolio
```
POST /optimization/optimize
```

**Request Body**:
```json
{
  "tickers": ["INFY", "TCS", "WIPRO", "HDFC"],
  "optimization_type": "mean_variance",
  "constraints": {
    "min_weight": 0.05,
    "max_weight": 0.25,
    "target_return": 12.0,
    "max_volatility": 15.0,
    "sector_limits": {
      "IT": 0.4,
      "Finance": 0.3
    }
  }
}
```

**Response**:
```json
{
  "success": true,
  "data": {
    "optimal_weights": {
      "INFY": 0.25,
      "TCS": 0.20,
      "WIPRO": 0.15,
      "HDFC": 0.40
    },
    "expected_return": 12.5,
    "expected_volatility": 14.2,
    "sharpe_ratio": 0.88,
    "optimization_convergence": 0.99
  }
}
```

#### 2. Risk Parity Allocation
```
POST /optimization/risk-parity
```

**Request Body**:
```json
{
  "tickers": ["INFY", "TCS", "WIPRO"],
  "constraints": {
    "min_weight": 0.05,
    "max_weight": 0.50
  }
}
```

**Response**:
```json
{
  "success": true,
  "data": {
    "allocations": {
      "INFY": 0.40,
      "TCS": 0.35,
      "WIPRO": 0.25
    },
    "risk_contributions": {
      "INFY": 0.334,
      "TCS": 0.333,
      "WIPRO": 0.333
    }
  }
}
```

### Authentication

#### 1. Login
```
POST /auth/login
```

**Request**:
```json
{
  "email": "user@example.com",
  "password": "secure_password"
}
```

**Response**:
```json
{
  "success": true,
  "data": {
    "access_token": "eyJhbGc...",
    "token_type": "bearer",
    "expires_in": 3600
  }
}
```

#### 2. Register
```
POST /auth/register
```

#### 3. Refresh Token
```
POST /auth/refresh
```

## Error Codes

| Code | Meaning |
|------|---------|
| 400 | Bad Request - Invalid parameters |
| 401 | Unauthorized - Invalid/missing token |
| 403 | Forbidden - No permission |
| 404 | Not Found - Resource doesn't exist |
| 422 | Validation Error - Invalid data format |
| 429 | Too Many Requests - Rate limited |
| 500 | Internal Server Error |

## Rate Limiting

- Standard tier: 100 requests/hour
- Pro tier: 1000 requests/hour
- Enterprise: Unlimited

Rate limit headers included in responses:
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1645000000
```

## Pagination

Large result sets support pagination:

```
GET /endpoint?page=1&page_size=20
```

Response includes:
```json
{
  "data": [...],
  "pagination": {
    "current_page": 1,
    "page_size": 20,
    "total_items": 500,
    "total_pages": 25
  }
}
```

## WebSocket Endpoints (Real-time)

### Real-time Price Updates
```
ws://localhost:8000/ws/prices
```

Send subscription message:
```json
{
  "action": "subscribe",
  "tickers": ["INFY", "TCS"]
}
```

Receive updates:
```json
{
  "ticker": "INFY",
  "price": 2800.00,
  "change": 2.5,
  "timestamp": "2026-02-15T10:30:00Z"
}
```
