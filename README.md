# Indian Equity Portfolio Management System

A production-ready, AI-powered portfolio management and analysis tool for Indian equities. This system provides intelligent portfolio tracking, equity ranking, and AI-driven recommendations with a modern dashboard.

## 🎯 Features

### Core Capabilities
- **📊 Interactive Dashboard**: Real-time portfolio monitoring with advanced visualizations
- **📈 Performance Analytics**: Track returns, volatility, Sharpe ratio, drawdowns, and more
- **🏢 Market Cap Segmentation**: Auto-classify equities (Large/Mid/Small cap)
- **⭐ AI Ranking Engine**: Intelligent equity ranking based on fundamental and technical factors
- **🤖 Portfolio AI Agent**: Smart recommendations, rebalancing, and explanations
- **⚙️ Portfolio Optimization**: Mean-variance and risk parity optimization
- **💼 Multi-Segment Analysis**: Separate views for market cap segments
- **🔍 Search & Filter**: Quick equity lookup by NSE/BSE ticker

### Data Integration
- Real-time data from NSE/BSE equities
- Multiple data sources (Yahoo Finance, NSE API, financial metrics)
- Sector classification
- Financial ratios (P/E, ROE, Debt/Equity)

### AI Agent Capabilities
- Suggest optimal portfolio allocation
- Recommend stocks based on ranking metrics
- Explain ranking and allocation decisions
- Rebalance portfolios automatically
- Natural language portfolio queries
- Generate detailed portfolio reports

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- pip or conda
- Git

### Installation

```bash
git clone https://github.com/yourusername/portfolio.git
cd portfolio
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Running the Application

**Launch Dashboard**
```bash
streamlit run ui/app.py
```

**Start API Server**
```bash
uvicorn api.main:app --reload
```

## 📖 Documentation

- [Architecture](docs/ARCHITECTURE.md) - System design and components
- [API Reference](docs/API.md) - Complete API documentation
- [Ranking Methodology](docs/RANKING_METHODOLOGY.md) - Algorithm details
- [Agent Workflow](docs/AGENT_WORKFLOW.md) - AI agent operation
- [Deployment](docs/DEPLOYMENT.md) - Production deployment guide

## 🔌 API Endpoints

### Portfolio Management
- `GET /api/portfolio/summary` - Portfolio overview
- `GET /api/portfolio/holdings` - Current holdings
- `POST /api/portfolio/add` - Add position
- `DELETE /api/portfolio/{ticker}` - Remove position

### Data & Ranking
- `GET /api/ranking/scores` - Get equity ranking
- `GET /api/data/equity/{ticker}` - Equity data

### AI Agent
- `POST /api/agent/chat` - Chat interface
- `POST /api/agent/recommend` - Get recommendations

### Market Cap Segments
- `GET /api/segments/large-cap` - Large cap equities
- `GET /api/segments/mid-cap` - Mid cap equities
- `GET /api/segments/small-cap` - Small cap equities

## ⚠️ Disclaimer

This is an educational tool. Use at your own risk. Past performance does not guarantee future results. Always conduct your own due diligence and consult with financial advisors before making investment decisions.

---

**Version**: 1.0.0  
**Last Updated**: February 2026  
**Status**: Production Ready