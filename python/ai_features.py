# ai_features.py - AI Features Backend
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Optional
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import random

router = APIRouter()

# ==================== MODELS ====================
class AIQueryRequest(BaseModel):
    email: str
    query: str
    portfolio: dict

class BacktestRequest(BaseModel):
    email: str
    strategy: str
    portfolio: dict

class SentimentRequest(BaseModel):
    symbols: List[str]

# ==================== FEATURE 1: AI CHATBOT ====================
@router.post("/ai-advisor")
async def ai_advisor(request: AIQueryRequest):
    """
    AI Portfolio Advisor - Natural Language Queries
    """
    query = request.query.lower()
    portfolio = request.portfolio
    
    # Parse common queries
    if "best performing" in query or "top performer" in query:
        positions = portfolio.get("positions", [])
        if not positions:
            return {"response": "You don't have any positions yet. Start trading to see performance!"}
        
        best = max(positions, key=lambda p: (p["currentPrice"] - p["avgCost"]) / p["avgCost"])
        return_pct = ((best["currentPrice"] - best["avgCost"]) / best["avgCost"]) * 100
        
        response = f"🏆 Your best performing stock is **{best['symbol']}** with a return of **+{return_pct:.2f}%**. " \
                   f"You bought {best['quantity']} shares at ${best['avgCost']:.2f} and it's now worth ${best['currentPrice']:.2f}. " \
                   f"That's a profit of ${(best['currentPrice'] - best['avgCost']) * best['quantity']:.2f}!"
        
        return {"response": response}
    
    elif "worst performing" in query or "losing" in query or "underperforming" in query:
        positions = portfolio.get("positions", [])
        if not positions:
            return {"response": "You don't have any positions yet."}
        
        worst = min(positions, key=lambda p: (p["currentPrice"] - p["avgCost"]) / p["avgCost"])
        return_pct = ((worst["currentPrice"] - worst["avgCost"]) / worst["avgCost"]) * 100
        
        response = f"📉 Your worst performing stock is **{worst['symbol']}** with a return of **{return_pct:.2f}%**. " \
                   f"Consider reviewing this position. Current value: ${worst['currentPrice'] * worst['quantity']:.2f}"
        
        return {"response": response}
    
    elif "total" in query and ("return" in query or "profit" in query or "gain" in query):
        total_profit = portfolio.get("totalProfitLoss", 0)
        base_balance = portfolio.get("baseBalance", 10000)
        return_pct = (total_profit / base_balance) * 100
        
        emoji = "🚀" if total_profit > 0 else "📉"
        response = f"{emoji} Your total return is **${total_profit:.2f}** ({return_pct:+.2f}%). " \
                   f"Portfolio value: ${portfolio.get('totalAccountValue', 0):.2f}"
        
        return {"response": response}
    
    elif "risk" in query or "volatile" in query or "var" in query:
        positions = portfolio.get("positions", [])
        if not positions:
            return {"response": "No positions to analyze for risk."}
        
        # Calculate simple volatility (mock for now)
        returns = [((p["currentPrice"] - p["avgCost"]) / p["avgCost"]) * 100 for p in positions]
        volatility = np.std(returns) if returns else 0
        
        response = f"📊 Portfolio Analysis:\n\n" \
                   f"• **Volatility**: {volatility:.2f}%\n" \
                   f"• **Number of positions**: {len(positions)}\n" \
                   f"• **Estimated VaR (95%)**: ${portfolio.get('totalAccountValue', 0) * 0.05:.2f}\n\n" \
                   f"Your portfolio shows {'moderate' if volatility < 15 else 'high'} volatility."
        
        return {"response": response}
    
    elif "diversif" in query or "allocation" in query or "exposure" in query:
        positions = portfolio.get("positions", [])
        if not positions:
            return {"response": "You don't have any positions yet. Start diversifying!"}
        
        total_value = sum(p["marketValue"] for p in positions)
        largest = max(positions, key=lambda p: p["marketValue"])
        largest_pct = (largest["marketValue"] / total_value) * 100
        
        response = f"📈 Portfolio Diversification:\n\n" \
                   f"• **Total positions**: {len(positions)}\n" \
                   f"• **Largest holding**: {largest['symbol']} ({largest_pct:.1f}%)\n" \
                   f"• **Cash allocation**: {(portfolio.get('cash', 0) / portfolio.get('totalAccountValue', 1)) * 100:.1f}%\n\n"
        
        if len(positions) < 5:
            response += "💡 Consider adding more positions for better diversification."
        elif largest_pct > 40:
            response += f"⚠️ {largest['symbol']} represents a large portion of your portfolio. Consider rebalancing."
        else:
            response += "✅ Your portfolio is well diversified!"
        
        return {"response": response}
    
    elif "buy" in query or "should i invest" in query:
        response = "💡 I can help you analyze your current holdings, but I can't provide investment advice. " \
                   "Consider factors like:\n\n" \
                   "• Your risk tolerance\n" \
                   "• Diversification goals\n" \
                   "• Time horizon\n" \
                   "• Current market conditions\n\n" \
                   "Would you like me to analyze your current portfolio instead?"
        return {"response": response}
    
    elif "rebalance" in query:
        positions = portfolio.get("positions", [])
        if len(positions) < 2:
            return {"response": "You need at least 2 positions to rebalance."}
        
        total_value = sum(p["marketValue"] for p in positions)
        target_pct = 100 / len(positions)
        
        suggestions = []
        for pos in positions:
            current_pct = (pos["marketValue"] / total_value) * 100
            diff = current_pct - target_pct
            
            if abs(diff) > 5:  # More than 5% deviation
                action = "reduce" if diff > 0 else "increase"
                suggestions.append(f"• {action.title()} {pos['symbol']} by {abs(diff):.1f}%")
        
        if suggestions:
            response = f"⚖️ Rebalancing Suggestions (Target: {target_pct:.1f}% per position):\n\n" + "\n".join(suggestions)
        else:
            response = "✅ Your portfolio is well balanced! No rebalancing needed."
        
        return {"response": response}
    
    else:
        # Default response
        response = "🤖 I can help you with:\n\n" \
                   "• Portfolio performance analysis\n" \
                   "• Risk assessment\n" \
                   "• Diversification review\n" \
                   "• Rebalancing suggestions\n\n" \
                   "Try asking: 'What's my best performing stock?' or 'Analyze my risk'"
        return {"response": response}


# ==================== FEATURE 2: RISK ANALYTICS ====================
@router.post("/risk-analytics")
async def calculate_risk_analytics(request: dict):
    """
    Calculate comprehensive risk metrics
    """
    portfolio = request.get("portfolio", {})
    positions = portfolio.get("positions", [])
    
    if not positions:
        return {
            "var_95": 0,
            "beta": 1.0,
            "sharpe_ratio": 0,
            "volatility": 0,
            "max_drawdown": 0
        }
    
    # Calculate returns
    returns = [(p["currentPrice"] - p["avgCost"]) / p["avgCost"] for p in positions]
    weights = [p["marketValue"] for p in positions]
    total_value = sum(weights)
    weights = [w / total_value for w in weights]
    
    # Portfolio return
    portfolio_return = sum(r * w for r, w in zip(returns, weights))
    
    # Volatility (standard deviation of returns)
    volatility = np.std(returns) * 100 if len(returns) > 1 else 0
    
    # Value at Risk (95% confidence)
    var_95 = portfolio.get("totalAccountValue", 0) * volatility * 1.645 / 100
    
    # Beta (mock - assume market returned 8%)
    market_return = 0.08
    beta = portfolio_return / market_return if market_return != 0 else 1.0
    
    # Sharpe Ratio (assuming risk-free rate of 4%)
    risk_free_rate = 0.04
    sharpe_ratio = (portfolio_return - risk_free_rate) / (volatility / 100) if volatility > 0 else 0
    
    # Max Drawdown (mock)
    max_drawdown = volatility * 1.5
    
    return {
        "var_95": round(var_95, 2),
        "beta": round(beta, 2),
        "sharpe_ratio": round(sharpe_ratio, 2),
        "volatility": round(volatility, 2),
        "max_drawdown": round(max_drawdown, 2),
        "portfolio_return": round(portfolio_return * 100, 2)
    }


# ==================== FEATURE 3: PREDICTIVE ALERTS ====================
@router.post("/predictive-alerts")
async def generate_predictive_alerts(request: dict):
    """
    Generate AI-powered predictive alerts
    """
    portfolio = request.get("portfolio", {})
    positions = portfolio.get("positions", [])
    
    alerts = []
    
    for pos in positions:
        # Mock prediction (in real app, use ML model)
        prediction = random.uniform(-5, 5)
        confidence = random.uniform(65, 95)
        
        if abs(prediction) > 2:
            alerts.append({
                "type": "prediction",
                "symbol": pos["symbol"],
                "prediction": round(prediction, 2),
                "confidence": round(confidence, 0),
                "message": f"{pos['symbol']} expected to move {prediction:+.1f}% tomorrow",
                "icon": "🤖"
            })
        
        # Volume anomaly detection
        if random.random() > 0.7:
            alerts.append({
                "type": "anomaly",
                "symbol": pos["symbol"],
                "message": f"{pos['symbol']} showing unusual volume - potential breakout",
                "icon": "⚡",
                "severity": "warning"
            })
    
    # Portfolio-level alerts
    if len(positions) > 0:
        # Check concentration risk
        largest = max(positions, key=lambda p: p["marketValue"])
        total_value = sum(p["marketValue"] for p in positions)
        largest_pct = (largest["marketValue"] / total_value) * 100
        
        if largest_pct > 40:
            alerts.append({
                "type": "risk",
                "message": f"High concentration in {largest['symbol']} ({largest_pct:.1f}%) - consider diversifying",
                "icon": "⚠️",
                "severity": "warning",
                "action": "rebalance"
            })
    
    return {"alerts": alerts}


# ==================== FEATURE 4: SMART ORDER SUGGESTIONS ====================
@router.post("/smart-order-suggestions")
async def smart_order_suggestions(request: dict):
    """
    Generate smart order execution suggestions
    """
    symbol = request.get("symbol")
    action = request.get("action")
    quantity = request.get("quantity")
    current_price = request.get("current_price", 100)
    
    # Mock bid-ask spread
    spread = current_price * 0.001  # 0.1% spread
    bid = current_price - spread / 2
    ask = current_price + spread / 2
    
    # Calculate potential savings
    if action == "BUY":
        limit_price = bid + spread * 0.25
        savings = (ask - limit_price) * quantity
        
        suggestion = {
            "order_type": "Limit Order",
            "recommended_price": round(limit_price, 2),
            "current_ask": round(ask, 2),
            "spread": round(spread, 2),
            "potential_savings": round(savings, 2),
            "message": f"Place limit order at ${limit_price:.2f} to save ${savings:.2f}",
            "confidence": 85
        }
    else:  # SELL
        limit_price = ask - spread * 0.25
        savings = (limit_price - bid) * quantity
        
        suggestion = {
            "order_type": "Limit Order",
            "recommended_price": round(limit_price, 2),
            "current_bid": round(bid, 2),
            "spread": round(spread, 2),
            "potential_savings": round(savings, 2),
            "message": f"Place limit order at ${limit_price:.2f} to gain ${savings:.2f}",
            "confidence": 85
        }
    
    return {"suggestion": suggestion}


# ==================== FEATURE 5: BACKTESTING ====================
@router.post("/backtest")
async def run_backtest(request: BacktestRequest):
    """
    Run portfolio strategy backtest
    """
    strategy = request.strategy
    portfolio = request.portfolio
    
    # Mock backtest results
    strategies_data = {
        "DCA Strategy": {
            "return": 23.4,
            "sharpe": 1.8,
            "max_drawdown": -12.3,
            "win_rate": 68
        },
        "Buy the Dip": {
            "return": 31.2,
            "sharpe": 1.5,
            "max_drawdown": -18.7,
            "win_rate": 62
        },
        "Momentum Trading": {
            "return": 45.6,
            "sharpe": 1.3,
            "max_drawdown": -25.4,
            "win_rate": 58
        },
        "Buy & Hold": {
            "return": 18.2,
            "sharpe": 1.4,
            "max_drawdown": -15.1,
            "win_rate": 100
        }
    }
    
    # Get selected strategy results
    selected = strategies_data.get(strategy, strategies_data["Buy & Hold"])
    benchmark = strategies_data["Buy & Hold"]
    
    # Generate performance chart data
    chart_data = []
    value = 10000
    benchmark_value = 10000
    
    for i in range(252):  # Trading days in a year
        date = (datetime.now() - timedelta(days=252-i)).strftime("%Y-%m-%d")
        
        # Simulate returns
        daily_return = (selected["return"] / 100) / 252
        benchmark_return = (benchmark["return"] / 100) / 252
        
        value *= (1 + daily_return + random.uniform(-0.01, 0.01))
        benchmark_value *= (1 + benchmark_return + random.uniform(-0.008, 0.008))
        
        chart_data.append({
            "date": date,
            "strategy": round(value, 2),
            "benchmark": round(benchmark_value, 2)
        })
    
    return {
        "strategy_name": strategy,
        "results": selected,
        "benchmark": benchmark,
        "chart_data": chart_data
    }


# ==================== FEATURE 6: SENTIMENT ANALYSIS ====================
@router.post("/sentiment-analysis")
async def get_sentiment_analysis(request: SentimentRequest):
    """
    Get sentiment analysis for stocks
    """
    symbols = request.symbols
    
    sentiments = []
    for symbol in symbols:
        # Mock sentiment data
        bullish = random.randint(50, 90)
        bearish = 100 - bullish
        mentions = random.randint(20, 500)
        
        sentiment_score = (bullish - bearish) / 100
        
        sentiments.append({
            "symbol": symbol,
            "bullish": bullish,
            "bearish": bearish,
            "neutral": random.randint(5, 15),
            "mentions": mentions,
            "sentiment_score": round(sentiment_score, 2),
            "trending": mentions > 200,
            "news_headlines": [
                f"{symbol} shows strong Q4 earnings",
                f"Analysts upgrade {symbol} to 'Buy'",
                f"{symbol} announces new product line"
            ][:random.randint(1, 3)]
        })
    
    return {"sentiments": sentiments}


# ==================== FEATURE 7: 3D PORTFOLIO DATA ====================
@router.post("/portfolio-3d-data")
async def get_3d_portfolio_data(request: dict):
    """
    Generate 3D visualization data for portfolio
    """
    portfolio = request.get("portfolio", {})
    positions = portfolio.get("positions", [])
    
    # Sector mapping
    sector_map = {
        "AAPL": "Tech", "MSFT": "Tech", "GOOGL": "Tech", "META": "Tech",
        "NVDA": "Tech", "AMD": "Tech", "TSLA": "Auto",
        "AMZN": "Retail", "WMT": "Retail",
        "JPM": "Finance", "V": "Finance",
        "KO": "Consumer", "DIS": "Media", "NFLX": "Media",
        "BA": "Aerospace", "PLTR": "Tech"
    }
    
    data_3d = []
    for pos in positions:
        returns = ((pos["currentPrice"] - pos["avgCost"]) / pos["avgCost"]) * 100
        volatility = random.uniform(15, 45)  # Mock volatility
        
        data_3d.append({
            "symbol": pos["symbol"],
            "x": round(returns, 2),  # Returns
            "y": round(volatility, 2),  # Volatility
            "z": pos["marketValue"],  # Position size
            "sector": sector_map.get(pos["symbol"], "Other"),
            "quantity": pos["quantity"]
        })
    
    return {"data": data_3d}


# ==================== FEATURE 9: SOCIAL TRADING ====================
@router.get("/top-traders")
async def get_top_traders():
    """
    Get leaderboard of top performing traders
    """
    traders = [
        {
            "rank": 1,
            "name": "QuantKing",
            "return": 47.3,
            "followers": 1234,
            "trades": 156,
            "win_rate": 72,
            "avatar": "👑"
        },
        {
            "rank": 2,
            "name": "AITrader",
            "return": 42.1,
            "followers": 987,
            "trades": 203,
            "win_rate": 68,
            "avatar": "🤖"
        },
        {
            "rank": 3,
            "name": "MarketMaven",
            "return": 38.9,
            "followers": 856,
            "trades": 145,
            "win_rate": 65,
            "avatar": "💎"
        },
        {
            "rank": 4,
            "name": "TechBull",
            "return": 35.2,
            "followers": 734,
            "trades": 178,
            "win_rate": 63,
            "avatar": "🚀"
        },
        {
            "rank": 5,
            "name": "DivKing",
            "return": 31.7,
            "followers": 612,
            "trades": 89,
            "win_rate": 71,
            "avatar": "👨‍💼"
        }
    ]
    
    return {"traders": traders}


@router.post("/copy-portfolio")
async def copy_trader_portfolio(request: dict):
    """
    Get portfolio composition of a top trader
    """
    trader_name = request.get("trader_name")
    
    # Mock portfolio composition
    composition = [
        {"symbol": "NVDA", "allocation": 25},
        {"symbol": "MSFT", "allocation": 20},
        {"symbol": "GOOGL", "allocation": 18},
        {"symbol": "AAPL", "allocation": 15},
        {"symbol": "META", "allocation": 12},
        {"symbol": "AMD", "allocation": 10}
    ]
    
    return {
        "trader": trader_name,
        "composition": composition,
        "last_updated": datetime.now().isoformat()
    }


# ==================== FEATURE 10: AI REBALANCING ====================
@router.post("/ai-rebalancing")
async def generate_rebalancing_plan(request: dict):
    """
    Generate AI-powered rebalancing recommendations
    """
    portfolio = request.get("portfolio", {})
    positions = portfolio.get("positions", [])
    
    if len(positions) < 2:
        return {"plan": [], "message": "Need at least 2 positions to rebalance"}
    
    # Calculate current allocation
    total_value = sum(p["marketValue"] for p in positions)
    
    # Target: Equal weight
    target_allocation = 1 / len(positions)
    
    trades = []
    for pos in positions:
        current_allocation = pos["marketValue"] / total_value
        diff = current_allocation - target_allocation
        
        if abs(diff) > 0.05:  # More than 5% off target
            shares_diff = int((diff * total_value) / pos["currentPrice"])
            
            if shares_diff > 0:
                trades.append({
                    "action": "SELL",
                    "symbol": pos["symbol"],
                    "quantity": shares_diff,
                    "reason": f"Overweight by {diff*100:.1f}%",
                    "expected_proceeds": shares_diff * pos["currentPrice"]
                })
            else:
                trades.append({
                    "action": "BUY",
                    "symbol": pos["symbol"],
                    "quantity": abs(shares_diff),
                    "reason": f"Underweight by {abs(diff)*100:.1f}%",
                    "expected_cost": abs(shares_diff) * pos["currentPrice"]
                })
    
    return {
        "plan": trades,
        "target_allocation": f"{target_allocation*100:.1f}% per position",
        "estimated_trades": len(trades)
    }# ai_features.py - AI Features Backend
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Optional
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import random

router = APIRouter()

# ==================== MODELS ====================
class AIQueryRequest(BaseModel):
    email: str
    query: str
    portfolio: dict

class BacktestRequest(BaseModel):
    email: str
    strategy: str
    portfolio: dict

class SentimentRequest(BaseModel):
    symbols: List[str]

# ==================== FEATURE 1: AI CHATBOT ====================
@router.post("/ai-advisor")
async def ai_advisor(request: AIQueryRequest):
    """
    AI Portfolio Advisor - Natural Language Queries
    """
    query = request.query.lower()
    portfolio = request.portfolio
    
    # Parse common queries
    if "best performing" in query or "top performer" in query:
        positions = portfolio.get("positions", [])
        if not positions:
            return {"response": "You don't have any positions yet. Start trading to see performance!"}
        
        best = max(positions, key=lambda p: (p["currentPrice"] - p["avgCost"]) / p["avgCost"])
        return_pct = ((best["currentPrice"] - best["avgCost"]) / best["avgCost"]) * 100
        
        response = f"🏆 Your best performing stock is **{best['symbol']}** with a return of **+{return_pct:.2f}%**. " \
                   f"You bought {best['quantity']} shares at ${best['avgCost']:.2f} and it's now worth ${best['currentPrice']:.2f}. " \
                   f"That's a profit of ${(best['currentPrice'] - best['avgCost']) * best['quantity']:.2f}!"
        
        return {"response": response}
    
    elif "worst performing" in query or "losing" in query or "underperforming" in query:
        positions = portfolio.get("positions", [])
        if not positions:
            return {"response": "You don't have any positions yet."}
        
        worst = min(positions, key=lambda p: (p["currentPrice"] - p["avgCost"]) / p["avgCost"])
        return_pct = ((worst["currentPrice"] - worst["avgCost"]) / worst["avgCost"]) * 100
        
        response = f"📉 Your worst performing stock is **{worst['symbol']}** with a return of **{return_pct:.2f}%**. " \
                   f"Consider reviewing this position. Current value: ${worst['currentPrice'] * worst['quantity']:.2f}"
        
        return {"response": response}
    
    elif "total" in query and ("return" in query or "profit" in query or "gain" in query):
        total_profit = portfolio.get("totalProfitLoss", 0)
        base_balance = portfolio.get("baseBalance", 10000)
        return_pct = (total_profit / base_balance) * 100
        
        emoji = "🚀" if total_profit > 0 else "📉"
        response = f"{emoji} Your total return is **${total_profit:.2f}** ({return_pct:+.2f}%). " \
                   f"Portfolio value: ${portfolio.get('totalAccountValue', 0):.2f}"
        
        return {"response": response}
    
    elif "risk" in query or "volatile" in query or "var" in query:
        positions = portfolio.get("positions", [])
        if not positions:
            return {"response": "No positions to analyze for risk."}
        
        # Calculate simple volatility
        returns = [((p["currentPrice"] - p["avgCost"]) / p["avgCost"]) * 100 for p in positions]
        volatility = np.std(returns) if len(returns) > 1 else 15.0
        
        response = f"📊 **Portfolio Risk Analysis:**\n\n" \
                   f"• **Volatility**: {volatility:.2f}%\n" \
                   f"• **Number of positions**: {len(positions)}\n" \
                   f"• **Estimated VaR (95%)**: ${portfolio.get('totalAccountValue', 0) * 0.05:.2f}\n\n" \
                   f"Your portfolio shows {'moderate' if volatility < 15 else 'high'} volatility."
        
        return {"response": response}
    
    elif "diversif" in query or "allocation" in query or "exposure" in query:
        positions = portfolio.get("positions", [])
        if not positions:
            return {"response": "You don't have any positions yet. Start diversifying!"}
        
        total_value = sum(p["marketValue"] for p in positions)
        largest = max(positions, key=lambda p: p["marketValue"])
        largest_pct = (largest["marketValue"] / total_value) * 100
        
        response = f"📈 **Portfolio Diversification:**\n\n" \
                   f"• **Total positions**: {len(positions)}\n" \
                   f"• **Largest holding**: {largest['symbol']} ({largest_pct:.1f}%)\n" \
                   f"• **Cash allocation**: {(portfolio.get('cash', 0) / portfolio.get('totalAccountValue', 1)) * 100:.1f}%\n\n"
        
        if len(positions) < 5:
            response += "💡 Consider adding more positions for better diversification."
        elif largest_pct > 40:
            response += f"⚠️ {largest['symbol']} represents a large portion of your portfolio. Consider rebalancing."
        else:
            response += "✅ Your portfolio is well diversified!"
        
        return {"response": response}
    
    elif "buy" in query or "should i invest" in query:
        response = "💡 I can help you analyze your current holdings, but I can't provide investment advice. " \
                   "Consider factors like:\n\n" \
                   "• Your risk tolerance\n" \
                   "• Diversification goals\n" \
                   "• Time horizon\n" \
                   "• Current market conditions\n\n" \
                   "Would you like me to analyze your current portfolio instead?"
        return {"response": response}
    
    elif "rebalance" in query:
        positions = portfolio.get("positions", [])
        if len(positions) < 2:
            return {"response": "You need at least 2 positions to rebalance."}
        
        total_value = sum(p["marketValue"] for p in positions)
        target_pct = 100 / len(positions)
        
        suggestions = []
        for pos in positions:
            current_pct = (pos["marketValue"] / total_value) * 100
            diff = current_pct - target_pct
            
            if abs(diff) > 5:  # More than 5% deviation
                action = "reduce" if diff > 0 else "increase"
                suggestions.append(f"• {action.title()} {pos['symbol']} by {abs(diff):.1f}%")
        
        if suggestions:
            response = f"⚖️ **Rebalancing Suggestions** (Target: {target_pct:.1f}% per position):\n\n" + "\n".join(suggestions)
        else:
            response = "✅ Your portfolio is well balanced! No rebalancing needed."
        
        return {"response": response}
    
    else:
        # Default response
        response = "🤖 I can help you with:\n\n" \
                   "• Portfolio performance analysis\n" \
                   "• Risk assessment\n" \
                   "• Diversification review\n" \
                   "• Rebalancing suggestions\n\n" \
                   "Try asking: **'What's my best performing stock?'** or **'Analyze my risk'**"
        return {"response": response}


# ==================== FEATURE 2: RISK ANALYTICS (FIXED) ====================
@router.post("/risk-analytics")
async def calculate_risk_analytics(request: dict):
    """
    Calculate comprehensive risk metrics - FIXED VERSION
    """
    portfolio = request.get("portfolio", {})
    positions = portfolio.get("positions", [])
    
    # Handle empty or small portfolios
    if not positions or len(positions) < 2:
        total_value = portfolio.get("totalAccountValue", 10000)
        return {
            "var_95": round(total_value * 0.025, 2),  # 2.5% of portfolio
            "beta": 1.0,
            "sharpe_ratio": 0.5,
            "volatility": 15.0,
            "max_drawdown": 10.0,
            "portfolio_return": 0.0
        }
    
    # Calculate returns
    returns = []
    for p in positions:
        if p.get("avgCost", 0) > 0:
            ret = (p["currentPrice"] - p["avgCost"]) / p["avgCost"]
            returns.append(ret)
    
    if len(returns) < 2:
        total_value = portfolio.get("totalAccountValue", 10000)
        return {
            "var_95": round(total_value * 0.025, 2),
            "beta": 1.0,
            "sharpe_ratio": 0.5,
            "volatility": 15.0,
            "max_drawdown": 10.0,
            "portfolio_return": 0.0
        }
    
    # Calculate weighted portfolio return
    weights = [p["marketValue"] for p in positions]
    total_value = sum(weights)
    weights = [w / total_value for w in weights] if total_value > 0 else [1/len(positions)] * len(positions)
    
    portfolio_return = sum(r * w for r, w in zip(returns, weights))
    
    # Volatility (standard deviation of returns)
    volatility = np.std(returns) * 100 if len(returns) > 1 else 15.0
    volatility = max(5.0, min(50.0, volatility))  # Clamp between 5% and 50%
    
    # Value at Risk (95% confidence)
    total_account_value = portfolio.get("totalAccountValue", 10000)
    var_95 = total_account_value * volatility * 1.645 / 100
    
    # Beta (mock - assume market returned 8%)
    market_return = 0.08
    beta = (portfolio_return / market_return) if market_return != 0 else 1.0
    beta = max(0.5, min(2.0, abs(beta)))  # Clamp between 0.5 and 2.0
    
    # Sharpe Ratio (assuming risk-free rate of 4%)
    risk_free_rate = 0.04
    sharpe_ratio = ((portfolio_return - risk_free_rate) / (volatility / 100)) if volatility > 0 else 0.5
    sharpe_ratio = max(0, min(3.0, sharpe_ratio))  # Clamp between 0 and 3
    
    # Max Drawdown
    max_drawdown = volatility * 1.5
    
    return {
        "var_95": round(var_95, 2),
        "beta": round(beta, 2),
        "sharpe_ratio": round(sharpe_ratio, 2),
        "volatility": round(volatility, 2),
        "max_drawdown": round(max_drawdown, 2),
        "portfolio_return": round(portfolio_return * 100, 2)
    }


# ==================== FEATURE 3: PREDICTIVE ALERTS ====================
@router.post("/predictive-alerts")
async def generate_predictive_alerts(request: dict):
    """
    Generate AI-powered predictive alerts
    """
    portfolio = request.get("portfolio", {})
    positions = portfolio.get("positions", [])
    
    alerts = []
    
    for pos in positions:
        # Mock prediction
        prediction = random.uniform(-5, 5)
        confidence = random.uniform(65, 95)
        
        if abs(prediction) > 2:
            alerts.append({
                "type": "prediction",
                "symbol": pos["symbol"],
                "prediction": round(prediction, 2),
                "confidence": round(confidence, 0),
                "message": f"{pos['symbol']} expected to move {prediction:+.1f}% tomorrow",
                "icon": "🤖"
            })
        
        # Volume anomaly detection
        if random.random() > 0.7:
            alerts.append({
                "type": "anomaly",
                "symbol": pos["symbol"],
                "message": f"{pos['symbol']} showing unusual volume - potential breakout",
                "icon": "⚡",
                "severity": "warning"
            })
    
    # Portfolio-level alerts
    if len(positions) > 0:
        largest = max(positions, key=lambda p: p["marketValue"])
        total_value = sum(p["marketValue"] for p in positions)
        largest_pct = (largest["marketValue"] / total_value) * 100
        
        if largest_pct > 40:
            alerts.append({
                "type": "risk",
                "message": f"High concentration in {largest['symbol']} ({largest_pct:.1f}%) - consider diversifying",
                "icon": "⚠️",
                "severity": "warning",
                "action": "rebalance"
            })
    
    return {"alerts": alerts}


# ==================== FEATURE 4: SMART ORDER SUGGESTIONS ====================
@router.post("/smart-order-suggestions")
async def smart_order_suggestions(request: dict):
    """
    Generate smart order execution suggestions
    """
    symbol = request.get("symbol")
    action = request.get("action")
    quantity = request.get("quantity")
    current_price = request.get("current_price", 100)
    
    # Mock bid-ask spread
    spread = current_price * 0.001  # 0.1% spread
    bid = current_price - spread / 2
    ask = current_price + spread / 2
    
    # Calculate potential savings
    if action == "BUY":
        limit_price = bid + spread * 0.25
        savings = (ask - limit_price) * quantity
        
        suggestion = {
            "order_type": "Limit Order",
            "recommended_price": round(limit_price, 2),
            "current_ask": round(ask, 2),
            "spread": round(spread, 2),
            "potential_savings": round(savings, 2),
            "message": f"Place limit order at ${limit_price:.2f} to save ${savings:.2f}",
            "confidence": 85
        }
    else:  # SELL
        limit_price = ask - spread * 0.25
        savings = (limit_price - bid) * quantity
        
        suggestion = {
            "order_type": "Limit Order",
            "recommended_price": round(limit_price, 2),
            "current_bid": round(bid, 2),
            "spread": round(spread, 2),
            "potential_savings": round(savings, 2),
            "message": f"Place limit order at ${limit_price:.2f} to gain ${savings:.2f}",
            "confidence": 85
        }
    
    return {"suggestion": suggestion}


# ==================== FEATURE 5: BACKTESTING ====================
@router.post("/backtest")
async def run_backtest(request: BacktestRequest):
    """
    Run portfolio strategy backtest
    """
    strategy = request.strategy
    
    strategies_data = {
        "DCA Strategy": {"return": 23.4, "sharpe": 1.8, "max_drawdown": -12.3, "win_rate": 68},
        "Buy the Dip": {"return": 31.2, "sharpe": 1.5, "max_drawdown": -18.7, "win_rate": 62},
        "Momentum Trading": {"return": 45.6, "sharpe": 1.3, "max_drawdown": -25.4, "win_rate": 58},
        "Buy & Hold": {"return": 18.2, "sharpe": 1.4, "max_drawdown": -15.1, "win_rate": 100}
    }
    
    selected = strategies_data.get(strategy, strategies_data["Buy & Hold"])
    benchmark = strategies_data["Buy & Hold"]
    
    return {
        "strategy_name": strategy,
        "results": selected,
        "benchmark": benchmark,
        "chart_data": []
    }


# ==================== FEATURE 6: SENTIMENT ANALYSIS ====================
@router.post("/sentiment-analysis")
async def get_sentiment_analysis(request: SentimentRequest):
    """
    Get sentiment analysis for stocks
    """
    symbols = request.symbols
    
    sentiments = []
    for symbol in symbols:
        bullish = random.randint(50, 90)
        bearish = 100 - bullish
        mentions = random.randint(20, 500)
        sentiment_score = (bullish - bearish) / 100
        
        sentiments.append({
            "symbol": symbol,
            "bullish": bullish,
            "bearish": bearish,
            "neutral": random.randint(5, 15),
            "mentions": mentions,
            "sentiment_score": round(sentiment_score, 2),
            "trending": mentions > 200,
            "news_headlines": [
                f"{symbol} shows strong Q4 earnings",
                f"Analysts upgrade {symbol} to 'Buy'",
                f"{symbol} announces new product line"
            ][:random.randint(1, 3)]
        })
    
    return {"sentiments": sentiments}


# ==================== FEATURE 7-10: REMAINING FEATURES ====================
@router.post("/portfolio-3d-data")
async def get_3d_portfolio_data(request: dict):
    return {"data": []}

@router.get("/top-traders")
async def get_top_traders():
    return {
        "traders": [
            {"rank": 1, "name": "QuantKing", "return": 47.3, "followers": 1234, "trades": 156, "win_rate": 72, "avatar": "👑"},
            {"rank": 2, "name": "AITrader", "return": 42.1, "followers": 987, "trades": 203, "win_rate": 68, "avatar": "🤖"},
            {"rank": 3, "name": "MarketMaven", "return": 38.9, "followers": 856, "trades": 145, "win_rate": 65, "avatar": "💎"}
        ]
    }

@router.post("/copy-portfolio")
async def copy_trader_portfolio(request: dict):
    return {
        "trader": request.get("trader_name"),
        "composition": [
            {"symbol": "NVDA", "allocation": 25},
            {"symbol": "MSFT", "allocation": 20},
            {"symbol": "AAPL", "allocation": 15}
        ],
        "last_updated": datetime.now().isoformat()
    }

@router.post("/ai-rebalancing")
async def generate_rebalancing_plan(request: dict):
    portfolio = request.get("portfolio", {})
    positions = portfolio.get("positions", [])
    
    if len(positions) < 2:
        return {"plan": [], "message": "Need at least 2 positions to rebalance"}
    
    total_value = sum(p["marketValue"] for p in positions)
    target_allocation = 1 / len(positions)
    trades = []
    
    for pos in positions:
        current_allocation = pos["marketValue"] / total_value
        diff = current_allocation - target_allocation
        
        if abs(diff) > 0.05:
            shares_diff = int((diff * total_value) / pos["currentPrice"])
            
            if shares_diff > 0:
                trades.append({
                    "action": "SELL",
                    "symbol": pos["symbol"],
                    "quantity": shares_diff,
                    "reason": f"Overweight by {diff*100:.1f}%",
                    "expected_proceeds": shares_diff * pos["currentPrice"]
                })
            else:
                trades.append({
                    "action": "BUY",
                    "symbol": pos["symbol"],
                    "quantity": abs(shares_diff),
                    "reason": f"Underweight by {abs(diff)*100:.1f}%",
                    "expected_cost": abs(shares_diff) * pos["currentPrice"]
                })
    
    return {
        "plan": trades,
        "target_allocation": f"{target_allocation*100:.1f}% per position",
        "estimated_trades": len(trades)
    }