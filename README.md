# 🌐 Market Sphere - AI-Powered Paper Trading Platform

A full-stack paper trading application with real-time stock data, AI analytics powered by Databricks Delta Lake, and comprehensive portfolio management.

![Market Sphere](https://img.shields.io/badge/Status-Active-success)
![React](https://img.shields.io/badge/React-19.1.0-blue)
![Python](https://img.shields.io/badge/Python-3.13-yellow)
![Databricks](https://img.shields.io/badge/Databricks-Delta%20Lake-orange)

## 🎯 Features

### 📊 Trading Dashboard
- **Real-time stock prices** from Yahoo Finance
- **Interactive charts** with multiple timeframes (1D, 1W, 1M, YTD, 1Y, 5Y, MAX)
- **Live trading** with buy/sell functionality
- **14+ stocks** including AAPL, MSFT, GOOGL, TSLA, AMZN, NVDA, META, and more

### 💼 Portfolio Management
- **Account summary** with cash, positions, and total value
- **P&L tracking** with visual charts
- **Order history** with complete trade logs
- **Performance metrics** and insights
- **Top/worst performers** analysis

### 🤖 AI Analytics Dashboard
- **Query stock data** from Databricks Delta Lake
- **Performance analysis** with min/max/avg statistics
- **Compare multiple stocks** side-by-side
- **Historical data** for 5 major stocks (250 days × 5 stocks = 1,250 rows)

### 🔐 User Authentication
- Firebase authentication with email verification
- Secure login/signup flows
- Password reset functionality

---

## 🏗️ Technology Stack

### Frontend
- **React 19.1.0** - Modern UI framework
- **React Router** - Client-side routing
- **Recharts** - Data visualization
- **Lucide React** - Icons
- **Firebase Auth** - Authentication

### Backend
- **Flask** - AI Analytics API (Port 5001)
- **FastAPI** - WebSocket server for real-time data (Port 8000)
- **SQLite** - User data & trade history
- **Databricks SQL** - Data warehouse queries

### Data Infrastructure
- **Databricks SQL Warehouse** - Cloud data processing
- **Delta Lake** - ACID-compliant data lakehouse
- **Azure ADLS Gen2** - Cloud storage
- **Yahoo Finance API** - Live stock prices

---

## 📦 Installation

### Prerequisites
- Python 3.13+
- Node.js 18+
- Git

### 1. Clone Repository
```bash
git clone https://github.com/Sagnik26Nik/Market-Sphere.git
cd Market-Sphere
```

### 2. Install Python Dependencies
```bash
cd python
pip install -r requirements.txt
```

### 3. Install Frontend Dependencies
```bash
cd frontend
npm install
```

### 4. Configure Environment Variables

Create `python/secrets.env`:
```env
# Databricks Configuration
DATABRICKS_TOKEN=your_databricks_token
DATABRICKS_HOST=your_databricks_host
DATABRICKS_HTTP_PATH=your_sql_warehouse_path

# Azure Configuration (optional)
AZURE_TENANT_ID=your_tenant_id
AZURE_CLIENT_ID=your_client_id
AZURE_CLIENT_SECRET=your_client_secret
```

Create `frontend/src/firebaseConfig.js`:
```javascript
// Your Firebase configuration
export const firebaseConfig = {
  apiKey: "your_api_key",
  authDomain: "your_auth_domain",
  projectId: "your_project_id",
  // ... other config
};
```

---

## 🚀 Running the Application

### Start Backend Servers

**Terminal 1 - Flask API (AI Analytics):**
```bash
cd python
python ai_api.py
```
Runs on: `http://localhost:5001`

**Terminal 2 - WebSocket Server (Live Data):**
```bash
cd python
python simple_websocket.py
```
Runs on: `http://localhost:8000`

### Start Frontend

**Terminal 3 - React App:**
```bash
cd frontend
npm start
```
Runs on: `http://localhost:3000`

---

## 📊 Data Architecture
```
┌─────────────────────────────────────────────┐
│           React Frontend (Port 3000)        │
│  • Dashboard  • Portfolio  • AI Analytics   │
└────────────┬────────────────┬───────────────┘
             │                │
             │                │
    ┌────────▼─────┐   ┌─────▼──────────┐
    │   FastAPI    │   │  Flask API     │
    │  WebSocket   │   │  AI Analytics  │
    │  (Port 8000) │   │  (Port 5001)   │
    └────────┬─────┘   └─────┬──────────┘
             │                │
    ┌────────▼─────┐   ┌─────▼──────────┐
    │ Yahoo Finance│   │   Databricks   │
    │  Live Prices │   │  SQL Warehouse │
    └──────────────┘   └─────┬──────────┘
                             │
                      ┌──────▼───────────┐
                      │    Delta Lake    │
                      │ (Azure ADLS Gen2)│
                      └──────────────────┘
```

---

## 🎨 Features in Detail

### AI Analytics Tools

1. **Query Stock Data**
   - Fetch OHLCV data for any symbol
   - Adjustable row limits
   - Date range filtering

2. **Analyze Stock Performance**
   - Trading days count
   - Min/max price range
   - Average closing price
   - Average volume

3. **Compare Stocks**
   - Side-by-side comparison
   - Performance metrics
   - Price ranges
   - Volume analysis

### Portfolio Features

- **Real-time P&L** calculations
- **Position tracking** with average cost basis
- **Order history** with timestamps
- **Performance charts** (pie, bar, line)
- **Top/worst performers** identification
- **Diversification analysis**

---

## 🗂️ Project Structure
```
Market-Sphere/
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   │   ├── MarketDataContext.js
│   │   │   ├── StockTrade.js
│   │   │   └── TradeBox.js
│   │   ├── pages/
│   │   │   ├── auth/
│   │   │   ├── AIDashboard.js
│   │   │   └── Landing.js
│   │   ├── App.js
│   │   ├── Portfolio.js
│   │   └── Sample_Dash.js
│   └── package.json
├── python/
│   ├── ai_api.py              # Flask API for AI analytics
│   ├── simple_websocket.py    # FastAPI WebSocket server
│   ├── databricks_tools.py    # AI query functions
│   ├── databricks_reader.py   # Databricks connection
│   ├── database.py            # SQLite operations
│   ├── profit_loss.py         # Trading logic
│   └── secrets.env            # Configuration (gitignored)
├── utils/
│   └── ingestUtility.py
├── .gitignore
├── requirements.txt
└── README.md
```

---

## 🔧 Configuration

### Databricks Setup
1. Create a SQL Warehouse in Databricks
2. Create database: `CREATE DATABASE paper_trading`
3. Upload stock data to Delta Lake
4. Get your access token and SQL warehouse path

### Firebase Setup
1. Create Firebase project
2. Enable Email/Password authentication
3. Add web app and get configuration
4. Update `firebaseConfig.js`

---

## 📈 Sample Data

The application includes sample data for:
- **AAPL** (Apple Inc.)
- **MSFT** (Microsoft Corporation)
- **GOOGL** (Alphabet Inc.)
- **TSLA** (Tesla Inc.)
- **AMZN** (Amazon.com Inc.)

**Time Period**: ~250 trading days  
**Total Rows**: 1,250 OHLCV records

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📝 License

This project is licensed under the MIT License.

---

## 👨‍💻 Author

**Sagnik Chatterjee**
- GitHub: [@Sagnik26Nik](https://github.com/Sagnik26Nik)
- Email: sagnikc2608@gmail.com

---

## 🙏 Acknowledgments

- **Yahoo Finance** for real-time stock data
- **Databricks** for Delta Lake data infrastructure
- **Firebase** for authentication services
- **React** and **FastAPI** communities

---

## 🐛 Known Issues

- WebSocket requires live internet connection for Yahoo Finance API
- Portfolio page needs WebSocket server running
- MCP Data Lake Agent partially implemented (direct SQL used instead)

---

## 🚀 Future Enhancements

- [ ] Real MCP integration with NLP queries
- [ ] More technical indicators (RSI, MACD, Bollinger Bands)
- [ ] Backtesting framework
- [ ] Social features (leaderboards, shared portfolios)
- [ ] Mobile responsive improvements
- [ ] Dark/light theme toggle
- [ ] Export portfolio to PDF/CSV
- [ ] Email notifications for price alerts

---

**⭐ Star this repo if you find it helpful!**