# AI Agent Workflow

## Overview

The Portfolio AI Agent is an intelligent system that provides Smart recommendations, portfolio analysis, and interactive assistance to users. It operates using a hybrid approach combining rule-based logic with large language models for natural language understanding and explanation generation.

## Agent Architecture

```
┌─────────────────┐
│  User Input     │
│  (Text Query)   │
└────────┬────────┘
         │
    ┌────▼────────────────────────────┐
    │  1. Query Parser & Intent       │
    │     Recognition (LLM/Rules)     │
    └────┬────────────────────────────┘
         │
         ├─────────────────┬──────────────────────┬──────────────┐
         │                 │                      │              │
    ┌────▼──┐      ┌──────▼────┐        ┌───────▼────┐     ┌───▼────┐
    │ RECOM │      │  ANALYZE  │        │ REBALANCE  │     │ EXPLAIN│
    │ MEND  │      │  PORTFOLIO│        │ PORTFOLIO  │     │        │
    └────┬──┘      └──────┬────┘        └───────┬────┘     └───┬────┘
         │                 │                      │              │
         └────────────────┬┴──────────────────────┴──────────────┘
                          │
         ┌────────────────▼────────────────────┐
         │ 2. Tool Selection                   │
         │    - Ranking Tool                   │
         │    - Optimizer Tool                 │
         │    - Data Tool                      │
         │    - Portfolio Analytics Tool       │
         └────────────────┬────────────────────┘
                          │
         ┌────────────────▼────────────────────┐
         │ 3. Tool Execution Layer             │
         │                                      │
         │  ┌──────────────────────────────┐  │
         │  │ Ranking Tool                 │  │
         │  │ - Score equities             │  │
         │  │ - Handle filters             │  │
         │  │ - Return ranked list         │  │
         │  └──────────────────────────────┘  │
         │                                      │
         │  ┌──────────────────────────────┐  │
         │  │ Optimization Tool            │  │
         │  │ - Run optimizers             │  │
         │  │ - Apply constraints          │  │
         │  │ - Compare strategies         │  │
         │  └──────────────────────────────┘  │
         │                                      │
         │  ┌──────────────────────────────┐  │
         │  │ Data Tool                    │  │
         │  │ - Fetch OHLCV data           │  │
         │  │ - Get financial metrics      │  │
         │  │ - Retrieve sector data       │  │
         │  └──────────────────────────────┘  │
         │                                      │
         │  ┌──────────────────────────────┐  │
         │  │ Portfolio Analytics Tool     │  │
         │  │ - Calculate metrics          │  │
         │  │ - Analyze allocation         │  │
         │  │ - Risk assessment            │  │
         │  └──────────────────────────────┘  │
         └────────────────┬────────────────────┘
                          │
         ┌────────────────▼────────────────────┐
         │ 4. Results Aggregation              │
         │    - Combine tool outputs          │
         │    - Apply rules/filters           │
         │    - Rank alternatives             │
         └────────────────┬────────────────────┘
                          │
         ┌────────────────▼────────────────────┐
         │ 5. Response Generation (LLM)        │
         │    - Natural language response      │
         │    - Reasoning explanation          │
         │    - Confidence level               │
         │    - Alternative suggestions        │
         └────────────────┬────────────────────┘
                          │
         ┌────────────────▼────────────────────┐
         │ 6. Output Formatting & Delivery     │
         │    - JSON response to API           │
         │    - UI rendering                   │
         │    - Follow-up suggestions          │
         └──────────────────────────────────────┘
```

## Intent Recognition

### 1. Recommendation Intent

**Examples**:
- "Recommend 5 stocks for my portfolio"
- "What should I buy right now?"
- "Suggest growth stocks"

**Processing**:
1. Extract recommendation type (growth, dividend, value, etc.)
2. Extract constraints (market cap, sector, budget)
3. Extract portfolio context if available
4. Call ranking tool
5. Apply user constraints
6. Generate recommendations with reasoning

**Output Format**:
```json
{
  "intent": "recommend",
  "recommendations": [
    {
      "ticker": "INFY",
      "reason": "Strong fundamentals...",
      "score": 87.5,
      "confidence": 0.92
    }
  ]
}
```

### 2. Analysis Intent

**Examples**:
- "Analyze my portfolio"
- "Is my portfolio balanced?"
- "How is INFY performing?"

**Processing**:
1. Extract portfolio ID or ticker
2. Fetch portfolio data
3. Calculate metrics
4. Compare to benchmarks
5. Generate analysis

**Output Format**:
```json
{
  "intent": "analyze",
  "analysis": {
    "strengths": [...],
    "weaknesses": [...],
    "recommendations": [...]
  }
}
```

### 3. Rebalancing Intent

**Examples**:
- "Should I rebalance my portfolio?"
- "Rebalance my portfolio"
- "What's drifted in my portfolio?"

**Processing**:
1. Get current portfolio allocation
2. Get target allocation (from preferences or optimize)
3. Calculate drift
4. Generate rebalancing trades
5. Estimate costs

**Output Format**:
```json
{
  "intent": "rebalance",
  "drift": 0.045,
  "transactions": [...]
}
```

### 4. Explanation Intent

**Examples**:
- "Why is TCS rated so high?"
- "Explain the ranking"
- "What factors affect the score?"

**Processing**:
1. Get factor breakdown
2. Generate explanations
3. Highlight key drivers
4. Compare to alternatives

## Context Management

### Portfolio Context

```python
portfolio_context = {
    "portfolio_id": "uuid",
    "name": "My Portfolio",
    "total_value": 5000000,
    "holdings": {
        "INFY": 100,
        "TCS": 50
    },
    "risk_profile": "moderate",
    "investment_horizon": "long_term"
}
```

### User Preferences

```python
user_preferences = {
    "preferred_sectors": ["IT", "Finance"],
    "avoid_sectors": ["Energy"],
    "market_cap_preference": "LARGE_CAP",
    "max_position_size": 0.2,
    "min_annual_return": 10.0
}
```

### Market Context

```python
market_context = {
    "market_trend": "bullish",
    "volatility_index": 18.5,
    "sector_sentiments": {
        "IT": "strong",
        "Finance": "mixed"
    }
}
```

## Tool Descriptions

### Ranking Tool

**Purpose**: Score and rank equities

**Input**:
```json
{
  "tickers": ["INFY", "TCS"],
  "factors": ["revenue_growth", "roe"],
  "market_cap": "LARGE_CAP",
  "limit": 10
}
```

**Output**:
```json
{
  "rankings": [
    {
      "ticker": "TCS",
      "score": 92.5,
      "factors": {...}
    }
  ]
}
```

### Optimization Tool

**Purpose**: Generate optimal allocations

**Input**:
```json
{
  "tickers": ["INFY", "TCS", "WIPRO"],
  "optimization_type": "mean_variance",
  "constraints": {...}
}
```

**Output**:
```json
{
  "allocations": {
    "INFY": 0.25,
    "TCS": 0.40,
    "WIPRO": 0.35
  },
  "expected_return": 12.5,
  "expected_volatility": 14.2
}
```

### Data Tool

**Purpose**: Fetch market data

**Usage**:
```json
{
  "action": "get_equity_data",
  "ticker": "INFY",
  "period": "1y"
}
```

### Portfolio Analytics Tool

**Purpose**: Analyze portfolio metrics

**Usage**:
```json
{
  "action": "calculate_metrics",
  "portfolio_id": "uuid",
  "period": "1y"
}
```

## Conversation Flow Examples

### Example 1: Stock Recommendation

```
User: "Recommend 5 large cap stocks for growth"
    ↓
Agent: Parse Query
    - Intent: Recommend
    - Type: Large cap growth
    ↓
Agent: Select Tools
    - Ranking Tool (score large cap stocks)
    ↓
Agent: Execute Tools
    - Score all LARGE_CAP equities with growth factors
    - Get top 5 ranked
    ↓
Agent: Aggregate Results
    - Top 5: [TCS, INFY, WIPRO, HCL-Tech, Tech-M]
    ↓
Agent: Generate Response
    "Based on growth metrics, I recommend these tech leaders..."
    ↓
User Response
```

### Example 2: Portfolio Analysis

```
User: "Analyze my portfolio and suggest improvements"
    ↓
Agent: Parse Query
    - Intent: Analyze
    - Get portfolio context
    ↓
Agent: Select Tools
    - Portfolio Analytics Tool
    - Data Tool
    ↓
Agent: Execute Tools
    - Calculate metrics (return, sharpe, etc.)
    - Fetch current data
    - Risk analysis
    ↓
Agent: Analyze Results
    - Identify weak positions
    - Check diversification
    ↓
Agent: Generate Response
    "Your portfolio has good returns but is concentrated in IT..."
    ↓
User Response
```

### Example 3: Rebalancing Suggestion

```
User: "Should I rebalance my portfolio?"
    ↓
Agent: Parse Query
    - Intent: Rebalance
    ↓
Agent: Select Tools
    - Portfolio Analytics Tool
    - Optimization Tool
    ↓
Agent: Execute Tools
    - Calculate current allocation drift
    - Generate optimal allocation
    - Calculate transactions needed
    ↓
Agent: Evaluate Results
    - Drift: 4.5% (above 3% threshold)
    - Estimated cost: $500
    ↓
Agent: Generate Response
    "Yes, your portfolio has drifted 4.5%. I recommend 3 trades..."
    ↓
User Response
```

## Error Handling

### Query Parsing Errors

```python
if query not understood:
    response = {
        "error": "Could not understand query",
        "suggestions": [
            "Try: 'Recommend stocks'",
            "Try: 'Analyze my portfolio'"
        ]
    }
```

### Data Errors

```python
if data fetch fails:
    # Retry with different source
    # Use cached data if available
    # Return error with fallback suggestions
```

### Computation Errors

```python
if optimization fails:
    # Use simpler model
    # Return rule-based recommendation
    # Flag for manual review
```

## Response Quality Metrics

The agent tracks response quality:

```python
response_quality = {
    "query_understanding": 0.95,      # 95% correct intent recognition
    "tool_execution_success": 0.99,   # 99% tool execution success
    "response_relevance": 0.94,       # 94% relevant to query
    "confidence_level": 0.92,         # 92% confidence in response
    "user_satisfaction": 0.88         # 88% user satisfaction (optional)
}
```

## Learning & Adaptation

The agent improves over time through:

1. **Feedback Loop**: Track user actions after recommendations
2. **Performance Tracking**: Monitor recommendation accuracy
3. **Usage Patterns**: Learn common queries
4. **Personalization**: Adapt to user preferences
5. **A/B Testing**: Test different response formats

## Constraints & Safety

The agent enforces constraints:

```python
safety_constraints = {
    "max_position_weight": 0.25,      # No single position > 25%
    "max_sector_weight": 0.40,        # No sector > 40%
    "max_concentration": 0.60,        # Top 3 holdings < 60%
    "minimum_liquidity": 1_000_000,   # Minimum daily volume
    "minimum_market_cap": 50_000_000_000  # Minimum market cap
}
```

## Logging & Audit Trail

All agent interactions are logged:

```json
{
  "timestamp": "2026-02-15T10:30:00Z",
  "user_id": "uuid",
  "query": "Recommend 5 stocks",
  "intent": "recommend",
  "tools_used": ["ranking"],
  "response_generated": "...",
  "response_quality_score": 0.92,
  "processing_time_ms": 245
}
```

## Future Enhancements

1. **Multi-turn Conversations**: Context carry-over across messages
2. **Personalization**: User preference learning
3. **Proactive Alerts**: Notify on significant changes
4. **Advanced NL**: Better query understanding
5. **Portfolio Backtesting**: Historical performance simulation
6. **Risk Scenarios**: Stress testing and scenario analysis

---

For questions, refer to API.md and ARCHITECTURE.md
