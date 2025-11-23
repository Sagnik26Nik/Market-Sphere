# 📈 MarketSphere - AI-Powered Trading Platform

> A full-stack paper trading application with real-time market data, AI analytics, and Databricks integration.

![MarketSphere Banner](https://img.shields.io/badge/MarketSphere-AI%20Trading-00c853?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.11+-blue?style=for-the-badge&logo=python)
![React](https://img.shields.io/badge/React-18.0+-61DAFB?style=for-the-badge&logo=react)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?style=for-the-badge&logo=fastapi)

---

## 🚀 **Features**

### **Core Trading Platform**
- 📊 **Real-time Market Data** - Live stock prices via WebSocket connections
- 💰 **Paper Trading** - Practice trading with $10,000 virtual cash
- 📈 **Portfolio Management** - Track positions, P&L, and performance
- 🔄 **Order Execution** - Buy/sell stocks with instant execution
- 📉 **Historical Charts** - Interactive price charts with multiple timeframes

### **AI-Powered Features**
- 🤖 **AI Chatbot** - Natural language portfolio queries with markdown support
- 🛡️ **Risk Analytics** - VaR, Beta, Sharpe Ratio, and volatility metrics
- ⚡ **Predictive Alerts** - AI-powered price predictions and anomaly detection
- 💡 **Smart Order Suggestions** - Optimize trade execution and save on spreads
- 🔄 **Backtesting Simulator** - Test strategies against historical data
- 📊 **Sentiment Analysis** - Real-time market sentiment for your holdings
- 👥 **Social Trading** - Copy trades from top-performing traders
- ⚖️ **AI Rebalancing** - Automated portfolio rebalancing recommendations

### **Data Analytics**
- 🏢 **Databricks Integration** - Query Delta Lake with AI tools
- 💾 **Intelligent Caching** - LRU cache with 15x speedup on repeated queries
- 🔥 **Connection Pre-warming** - Sub-5s query times (from 142s cold start)
- 📊 **Performance Monitoring** - Real-time cache stats and query metrics

---

## 🏗️ **Architecture**
```
┌─────────────────────────────────────────────────────────────┐
│                     Frontend (React)                        │
│  - Real-time Dashboard    - AI Chatbot                     │
│  - Portfolio Manager      - Risk Analytics                 │
│  - Trading Interface      - Charts & Visualizations        │
└──────────────────┬──────────────────────────────────────────┘
                   │
                   │ WebSocket + REST API
                   │
┌──────────────────┴──────────────────────────────────────────┐
│              Backend (FastAPI + Flask)                      │
│  - WebSocket Server (Port 8000) - Market Data              │
│  - AI API (Port 5001)           - Databricks Queries       │
│  - SQLite Database              - Caching Layer            │
└──────────────────┬──────────────────────────────────────────┘
                   │
                   │ SQL Warehouse Connector
                   │
┌──────────────────┴──────────────────────────────────────────┐
│              Data Layer (Databricks)                        │
│  - Delta Lake Tables                                        │
│  - Stock Market Data (250+ days, 16 tickers)               │
│  - MCP Data Lake Agent                                      │
└─────────────────────────────────────────────────────────────┘
```

---

## 📦 **Tech Stack**

### **Frontend**
- **React 18** - UI framework
- **Recharts** - Data visualization
- **Lucide Icons** - Modern icon library
- **Marked** - Markdown parsing for AI responses
- **WebSocket** - Real-time data updates

### **Backend**
- **FastAPI** - High-performance async API (Port 8000)
- **Flask** - AI analytics API (Port 5001)
- **yfinance** - Real-time stock data
- **SQLite** - Trade history persistence
- **Uvicorn** - ASGI server

### **Data & AI**
- **Databricks SQL Warehouse** - Cloud data warehouse
- **Delta Lake** - Lakehouse storage format
- **LRU Cache** - Query result caching
- **MCP Bridge** - Model Context Protocol integration

---

## 🛠️ **Installation**

### **Prerequisites**
- Python 3.11+
- Node.js 18+
- Databricks Account (for AI Dashboard)

### **1. Clone Repository**
```bash
git clone https://github.com/yourusername/marketsphere.git
cd marketsphere
```

### **2. Backend Setup**
```bash
cd python

# Install dependencies
pip install fastapi uvicorn yfinance pandas numpy python-multipart websockets

# For AI features (optional)
pip install flask flask-cors databricks-sql-connector
```

### **3. Frontend Setup**
```bash
cd frontend

# Install dependencies
npm install

# Install AI chatbot dependencies
npm install marked lucide-react
```

### **4. Databricks Configuration (Optional)**
Create `.env` in `python/` folder:
```bash
DATABRICKS_SERVER_HOSTNAME=your-workspace.azuredatabricks.net
DATABRICKS_HTTP_PATH=/sql/1.0/warehouses/your-warehouse-id
DATABRICKS_ACCESS_TOKEN=your-token
```

---

## 🚀 **Running the Application**

### **Start Backend (Terminal 1)**
```bash
cd python
python simple_websocket.py
```
✅ Backend running on `http://localhost:8000`

### **Start AI API (Terminal 2 - Optional)**
```bash
cd python
python ai_api.py
```
✅ AI API running on `http://localhost:5001`

### **Start Frontend (Terminal 3)**
```bash
cd frontend
npm start
```
✅ Frontend running on `http://localhost:3000`

---

## 📱 **Usage**

### **1. Access the Application**
Navigate to: `http://localhost:3000`

### **2. Sign Up / Login**
- Create account with email
- Firebase authentication (email/password)

### **3. Start Trading**
- Click **"Trade Now"** button
- Select stock symbol
- Choose BUY or SELL
- Enter quantity
- Execute trade

### **4. Use AI Features**

#### **AI Chatbot**
- Click green AI button (bottom right)
- Ask questions like:
  - "What's my best performing stock?"
  - "Analyze my portfolio risk"
  - "Should I rebalance?"

#### **Risk Analytics**
- Go to Portfolio → Overview
- View VaR, Beta, Sharpe Ratio
- Check volatility metrics

#### **AI Dashboard** (with Databricks)
- Navigate to AI Analytics
- Select analysis type
- Choose stock symbol
- Execute query
- View results with sub-5s response time

---

## 🎯 **Key Features Demo**

### **Real-time Market Data**
```javascript
// WebSocket connection provides live updates every 5 seconds
WebSocket: ws://localhost:8000/ws
Updates: 16 stocks (AAPL, MSFT, GOOGL, AMZN, META, NVDA, TSLA, AMD, etc.)
```

### **AI-Powered Queries**
```python
# Example: Analyze stock performance
POST /api/ai/query
{
  "tool_name": "analyze_stock_performance",
  "params": {"symbol": "AAPL"}
}

# Response time: ~3-5s (cached: <1s)
```

### **Portfolio Metrics**
- **Base Balance**: $10,000
- **Cash Available**: Real-time calculation
- **Positions Value**: Live market prices
- **Total P&L**: Automatic calculation
- **12-Month Return**: Performance tracking

---

## 📊 **Performance Metrics**

### **Query Performance**
| Metric | Cold Start | Warm Connection | Cached |
|--------|-----------|----------------|--------|
| First Query | 142s | 5-10s | <1s |
| Subsequent | 3-5s | 3-5s | <1s |
| Cache Hit Rate | - | - | ~75% |

### **Optimizations**
- ✅ **Connection Pooling** - Reuse Databricks connections
- ✅ **LRU Cache** - Store 100 most recent queries
- ✅ **Pre-warming** - Background connection establishment
- ✅ **Threading** - Async query execution

---

## 🔧 **Configuration**

### **Backend Configuration**
```python
# simple_websocket.py
PORT = 8000
TRACKED_STOCKS = 16  # AAPL, MSFT, GOOGL, etc.
UPDATE_INTERVAL = 5  # seconds
BASE_BALANCE = 10000  # dollars
```

### **Frontend Configuration**
```javascript
// src/config.js
BACKEND_URL = "http://127.0.0.1:8000"
AI_API_URL = "http://127.0.0.1:5001"
WEBSOCKET_URL = "ws://127.0.0.1:8000/ws"
```

---

## 🐛 **Troubleshooting**

### **Backend Won't Start**
```bash
# Check if port is already in use
netstat -ano | findstr :8000

# Kill existing process
taskkill /PID <PID> /F

# Restart backend
python simple_websocket.py
```

### **Frontend Compilation Error**
```bash
# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install
npm start
```

### **WebSocket Connection Failed**
- Ensure backend is running on port 8000
- Check firewall settings
- Verify CORS is enabled

### **Slow Query Times**
- Wait 10-15 seconds for connection warming
- Check Databricks warehouse status
- Verify network connectivity
- Clear cache: `POST /api/cache/clear`

---

## 📈 **API Documentation**

### **Trading API (Port 8000)**

#### **Execute Trade**
```http
POST /trade
Content-Type: application/json

{
  "action": "BUY",
  "symbol": "AAPL",
  "quantity": 10,
  "email": "user@example.com"
}
```

#### **Get Portfolio**
```http
GET /portfolio?email=user@example.com
```

#### **Historical Data**
```http
GET /historical?ticker=AAPL&period=1M
```

### **AI API (Port 5001)**

#### **AI Query**
```http
POST /api/ai/query
Content-Type: application/json

{
  "tool_name": "analyze_stock_performance",
  "params": {"symbol": "AAPL"}
}
```

#### **Cache Stats**
```http
GET /api/cache/stats
```

#### **Clear Cache**
```http
POST /api/cache/clear
```

---

## 🎨 **Screenshots**

### **Dashboard**
![Dashboard](docs/images/dashboard.png)

### **Portfolio View**
![Portfolio](docs/images/portfolio.png)

### **AI Chatbot**
![AI Chatbot](docs/images/chatbot.png)

### **AI Analytics**
![AI Dashboard](docs/images/ai-dashboard.png)

---

## 🤝 **Contributing**

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

---

## 📝 **License**

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 👨‍💻 **Author**

**Your Name**
- GitHub: [@yourusername](https://github.com/yourusername)
- Email: your.email@example.com
- LinkedIn: [Your Name](https://linkedin.com/in/yourname)

---

## 🙏 **Acknowledgments**

- **yfinance** - Real-time stock data
- **Databricks** - Cloud data warehouse
- **FastAPI** - High-performance backend framework
- **React** - Frontend UI library
- **Marshall Wace** - Inspiration for AI-powered trading features

---

## 📌 **Project Status**

🟢 **Active Development** - Ready for production demo

### **Roadmap**
- [ ] Add more AI prediction models
- [ ] Implement options trading
- [ ] Multi-user leaderboard
- [ ] Mobile app (React Native)
- [ ] Real-time news integration
- [ ] Advanced charting tools

---

## 🔗 **Related Projects**

- [yfinance](https://github.com/ranaroussi/yfinance) - Stock data library
- [FastAPI](https://github.com/tiangolo/fastapi) - Modern API framework
- [Databricks](https://databricks.com) - Data lakehouse platform

---

## 📞 **Support**

Having issues? Need help?

- 📧 Email: support@marketsphere.com
- 💬 Discord: [Join our community](https://discord.gg/marketsphere)
- 📖 Docs: [documentation.marketsphere.com](https://docs.marketsphere.com)

---

<div align="center">

**Built with ❤️ for traders and data enthusiasts**

[⭐ Star this repo](https://github.com/yourusername/marketsphere) | [🐛 Report Bug](https://github.com/yourusername/marketsphere/issues) | [💡 Request Feature](https://github.com/yourusername/marketsphere/issues)

</div>
