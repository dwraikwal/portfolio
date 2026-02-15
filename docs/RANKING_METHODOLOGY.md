# Ranking Methodology

## Executive Summary

The Equity Ranking Engine is a sophisticated multi-factor scoring system designed to identify Indian equities with strong future potential. The system evaluates companies across four major dimensions (Fundamental, Technical, Risk, and Market factors) to produce a composite score ranging from 0-100.

## Scoring Framework

### Overall Rank Score Calculation

```
Rank Score = 40% * Fundamental_Score + 
             30% * Technical_Score + 
             20% * Risk_Score + 
             10% * Market_Score
```

All component scores are normalized to 0-100 scale before aggregation.

### Score Interpretation

| Score Range | Rating | Interpretation |
|-------------|--------|-----------------|
| 90-100 | A+ | Excellent - Strong buy |
| 80-89 | A | Very Good - Buy |
| 70-79 | B | Good - Hold/Buy |
| 60-69 | C | Fair - Hold |
| 50-59 | D | Below Average - Reduce |
| 0-49 | F | Poor - Sell |

## 1. Fundamental Factors (40% Weight)

Fundamental analysis focuses on the company's financial health and growth prospects.

### 1.1 Revenue Growth (15% of Fundamental)

**Definition**: Compound Annual Growth Rate (CAGR) of revenue over the past 5 years

**Calculation**:
```
Revenue_CAGR = (Current_Revenue / Revenue_5Y_Ago)^(1/5) - 1
```

**Scoring**:
- CAGR > 20%: 100 points
- CAGR 15-20%: 80 points
- CAGR 10-15%: 60 points
- CAGR 5-10%: 40 points
- CAGR < 5%: 20 points

### 1.2 Earnings Growth (20% of Fundamental)

**Definition**: CAGR of Net Profit over past 5 years

**Scoring**:
- CAGR > 25%: 100 points
- CAGR 20-25%: 85 points
- CAGR 15-20%: 70 points
- CAGR 10-15%: 50 points
- CAGR < 10%: 30 points

### 1.3 Return on Equity (25% of Fundamental)

**Definition**: Net Income / Average Shareholder Equity

**Scoring**:
- ROE > 25%: 100 points
- ROE 20-25%: 85 points
- ROE 15-20%: 70 points
- ROE 10-15%: 50 points
- ROE < 10%: 30 points

### 1.4 Debt-to-Equity Ratio (20% of Fundamental)

**Definition**: Total Debt / Total Equity (Lower is better)

**Scoring**:
- D/E < 0.5: 100 points
- D/E 0.5-1.0: 80 points
- D/E 1.0-1.5: 60 points
- D/E 1.5-2.0: 40 points
- D/E > 2.0: 20 points

### 1.5 Valuation Metrics (20% of Fundamental)

**Definition**: P/E ratio relative to sector average and historical levels

**Calculation**:
```
Valuation_Score = 100 * (Sector_Avg_PE - Company_PE) / Sector_Avg_PE
```

**Constraints**: 
- If P/E < 0 (loss-making): 10 points
- If Score > 100: capped at 100
- If Score < 0: 0 points

## 2. Technical Factors (30% Weight)

Technical analysis evaluates price action and momentum indicators.

### 2.1 52-Week Momentum (40% of Technical)

**Definition**: Percentage price gain/loss over 52 weeks (1 year)

**Calculation**:
```
Momentum = (Current_Price - Price_1Y_Ago) / Price_1Y_Ago
```

**Scoring**:
- Momentum > 40%: 100 points
- Momentum 20-40%: 80 points
- Momentum 0-20%: 60 points
- Momentum -20-0%: 40 points
- Momentum < -20%: 20 points

### 2.2 Trend Strength (30% of Technical)

**Definition**: Position relative to 200-day moving average

**Calculation**:
```
Trend_Strength = (Current_Price - MA_200) / MA_200
```

**Scoring**:
- Above MA_200 by > 20%: 100 points
- Above MA_200 by 10-20%: 80 points
- Above MA_200 by 0-10%: 60 points
- Below MA_200 by 0-10%: 40 points
- Below MA_200 by > 10%: 20 points

### 2.3 Volatility (20% of Technical)

**Definition**: Annualized standard deviation of daily returns (Lower is better)

**Calculation**:
```
Annualized_Volatility = Daily_Std_Dev * sqrt(252)  // 252 trading days/year
```

**Scoring** (normalized to sector):
- Below 50th percentile: 100 points
- 50-60th percentile: 80 points
- 60-70th percentile: 60 points
- 70-80th percentile: 40 points
- Above 80th percentile: 20 points

### 2.4 Volume Trend (10% of Technical)

**Definition**: Whether trading volume is increasing

**Calculation**:
```
Volume_Trend_Score = (Current_Avg_Vol - Vol_3M_Avg) / Vol_3M_Avg
```

**Scoring**:
- Volume trending up > 20%: 100 points
- Volume up 10-20%: 80 points
- Volume stable (±10%): 60 points
- Volume down 10-20%: 40 points
- Volume down > 20%: 20 points

## 3. Risk Factors (20% Weight)

Risk factors measure downside protection and stability.

### 3.1 Beta Coefficient (40% of Risk)

**Definition**: Systematic risk relative to market (1.0 = market risk)

**Calculation**:
```
Beta = Covariance(Stock Returns, Market Returns) / Variance(Market Returns)
```

**Scoring** (Lower is better):
- Beta < 0.8: 100 points
- Beta 0.8-1.0: 80 points
- Beta 1.0-1.2: 60 points
- Beta 1.2-1.5: 40 points
- Beta > 1.5: 20 points

### 3.2 Maximum Drawdown (40% of Risk)

**Definition**: Peak-to-trough decline (Lower is better)

**Calculation**:
```
Max_Drawdown = (Trough_Price - Peak_Price) / Peak_Price
```

**Scoring**:
- Max DD > -10% (better than this): 100 points
- Max DD -10% to -20%: 80 points
- Max DD -20% to -30%: 60 points
- Max DD -30% to -40%: 40 points
- Max DD < -40%: 20 points

### 3.3 Idiosyncratic Risk (20% of Risk)

**Definition**: Company-specific risk not explained by market movements

**Calculation**:
```
Idiosyncratic_Risk = sqrt(Variance - Beta^2 * Market_Variance)
```

**Scoring** (Lower is better, normalized to sector):
- Below 50th percentile: 100 points
- 50-60th percentile: 80 points
- 60-70th percentile: 60 points
- 70-80th percentile: 40 points
- Above 80th percentile: 20 points

## 4. Market Factors (10% Weight)

Market factors evaluate relative and sectoral strength.

### 4.1 Relative Strength vs Sector (60% of Market)

**Definition**: Performance relative to sector average

**Calculation**:
```
Relative_Return = (Stock_Return - Sector_Avg_Return) / Sector_Std_Dev
```

**Scoring**:
- Relative Return > 1.5 SD: 100 points
- Relative Return 1.0-1.5 SD: 80 points
- Relative Return 0.5-1.0 SD: 60 points
- Relative Return 0-0.5 SD: 40 points
- Relative Return < 0 SD: 20 points

### 4.2 Sector Trend (40% of Market)

**Definition**: Overall sector health and momentum

**Classification**:
- Strongly Bullish (Sector momentum > 15%): 100 points
- Bullish (Sector momentum 8-15%): 80 points
- Neutral (Sector momentum -8% to 8%): 60 points
- Bearish (Sector momentum -15% to -8%): 40 points
- Strongly Bearish (Sector momentum < -15%): 20 points

## Market Cap Considerations

Scoring may be adjusted based on market cap segment to account for different risk/return profiles:

### Large Cap Adjustment
- Lower volatility threshold (scores volatility more favorably)
- Higher growth expectations
- Lower P/E requirement

### Mid Cap Adjustment
- Standard scoring
- Moderate growth expectations
- Medium P/E requirement

### Small Cap Adjustment
- Higher volatility tolerance
- Higher growth expectations required
- More flexible P/E ratios

## Sector Adjustments

Different sectors have different natural characteristics. Scoring incorporates sector-specific benchmarks:

- **IT**: Higher growth expectations, moderate volatility
- **Finance**: Lower growth expectations, stability valued
- **Pharma**: Moderate growth, R&D spending considered
- **Energy**: Commodity price sensitivity
- **Auto**: Cyclicality considerations
- **FMCG**: Consistent growth, lower volatility expected

## Quality Controls

### Data Validation
- Missing data assigned worst score (20 points)
- Extreme outliers capped at 5th/95th percentile
- Consistency checks on ratios
- Time series validation

### Score Stability
- Scores updated weekly (not daily) to avoid noise
- 10% minimum change threshold for updates
- Historical score tracking to detect anomalies

### Sector Ranking
- Each equity ranked within sector + overall
- Sector rankings adjusted for segment

## Explainability

Each score includes factor-level breakdown:

```
Stock: INFY (Score: 87.5)

Fundamental (35/40): 87.5%
  - Revenue Growth: 85 
  - Earnings Growth: 90
  - ROE: 85
  - Debt/Equity: 80
  - Valuation: 90

Technical (26/30): 86.7%
  - Momentum: 85
  - Trend Strength: 90
  - Volatility: 80
  - Volume Trend: 85

Risk (18/20): 90%
  - Beta: 90
  - Max Drawdown: 85
  - Idiosyncratic Risk: 95

Market (9/10): 90%
  - Relative Strength: 90
  - Sector Trend: 90
```

## Factor Recalculation Frequency

| Factor | Update Frequency | Data Lag |
|--------|------------------|----------|
| Price-based factors | Daily | Real-time |
| Volume indicators | Daily | Real-time |
| Momentum/Trend | Daily | Real-time |
| Volatility | Weekly | 1-7 days |
| Fundamental ratios | Quarterly | 30-40 days |
| Revenue/Earnings growth | Quarterly/Annual | 30-120 days |
| Beta/Risk metrics | Monthly | 1-30 days |

## Machine Learning Enhancements (Optional)

Advanced version includes:
- Factor weights optimization via ML
- Non-linear scoring functions
- Anomaly detection for data quality
- Predictive score models

## Validation & Backtesting

The ranking methodology is validated via:
- **Backtesting**: Historical ranking vs actual performance
- **Correlation Analysis**: Factor redundancy detection
- **Stress Testing**: Performance in different market regimes
- **Walk-forward Analysis**: Out-of-sample validation

## Version History

- v1.0: Initial multi-factor score (60/40/30/20/10 weights)
- v1.1: Sector-specific adjustments added
- v1.2: ML-based weight optimization (future)

---

For questions or methodology improvements, please see CONTRIBUTING.md
