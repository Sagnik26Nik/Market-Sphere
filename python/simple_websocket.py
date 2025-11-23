# simple_websocket.py - Optimized version with better error handling
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import yfinance as yf
import asyncio
import json
from datetime import datetime
from profit_loss import PaperTrading
import database
from ai_features import router as ai_router

# Disable origin check for WebSocket (development only)
from starlette.websockets import WebSocket as StarletteWebSocket
StarletteWebSocket._validate_origin = lambda self: None

app = FastAPI()

# Allow CORS for all origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize the SQLite database
database.init_db()

# Expanded ticker list - more diversified across sectors
tickers = [
    # Tech Giants
    "AAPL",   # Apple - Consumer Electronics
    "MSFT",   # Microsoft - Software
    "GOOGL",  # Alphabet - Search/Advertising
    "AMZN",   # Amazon - E-commerce/Cloud
    "META",   # Meta - Social Media
    "NVDA",   # NVIDIA - Semiconductors
    "TSLA",   # Tesla - Electric Vehicles
    "AMD",    # AMD - Semiconductors
    
    # Traditional & Consumer
    "WMT",    # Walmart - Retail
    "KO",     # Coca-Cola - Beverages
    "DIS",    # Disney - Entertainment
    "NFLX",   # Netflix - Streaming
    
    # Finance & Other
    "JPM",    # JPMorgan Chase - Banking
    "V",      # Visa - Payments
    "BA",     # Boeing - Aerospace
    "PLTR",   # Palantir - Data Analytics
]

print(f"📊 Tracking {len(tickers)} stocks: {', '.join(tickers)}")

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    print("📡 WebSocket client connected")
    
    try:
        while True:
            prices = {}
            successful_fetches = 0
            
            for symbol in tickers:
                try:
                    ticker_obj = yf.Ticker(symbol)
                    info = ticker_obj.info

                    # Try multiple price sources
                    price = (
                        info.get("currentPrice") or
                        info.get("regularMarketPrice") or
                        info.get("postMarketPrice") or
                        info.get("preMarketPrice") or
                        info.get("previousClose") or
                        0.0
                    )

                    prices[symbol] = {
                        "price": float(price) if price else 0.0,
                        "volume": int(info.get("volume", 0)),
                        "averageVolume": info.get("averageVolume", 0),
                        "previousClose": info.get("previousClose", 0.0),
                        "open": info.get("regularMarketOpen", 0.0),
                        "high": info.get("dayHigh", 0.0),
                        "low": info.get("dayLow", 0.0),
                        "52WeekHigh": info.get("fiftyTwoWeekHigh", 0.0),
                        "52WeekLow": info.get("fiftyTwoWeekLow", 0.0),
                        "marketCap": info.get("marketCap", 0),
                        "peRatio": info.get("trailingPE", None),
                        "currency": info.get("currency", "USD"),
                        "exchange": info.get("exchange", ""),
                        "shortName": info.get("shortName", symbol)
                    }
                    successful_fetches += 1
                    
                except Exception as e:
                    print(f"⚠️ Failed to fetch {symbol}: {str(e)[:50]}")
                    prices[symbol] = {
                        "price": 0.0,
                        "error": "Data unavailable"
                    }
                
                await asyncio.sleep(0.1)  # Small delay between requests
            
            # Update trader prices
            trader.update_prices(prices)
            
            # Send to client
            await websocket.send_text(json.dumps(prices))
            print(f"✅ Sent prices for {successful_fetches}/{len(tickers)} stocks")
            
            # Wait 5 seconds before next update
            await asyncio.sleep(5)
            
    except WebSocketDisconnect:
        print("📡 WebSocket client disconnected")
    except Exception as e:
        print(f"❌ WebSocket error: {e}")
        try:
            await websocket.close()
        except:
            pass

trader = PaperTrading()

class TradeRequest(BaseModel):
    action: str
    symbol: str
    quantity: int
    email: str

@app.post("/trade")
def execute_trade(trade: TradeRequest):
    print(f"\n{'='*60}")
    print(f">>> 💰 TRADE REQUEST")
    print(f">>> Action: {trade.action}")
    print(f">>> Symbol: {trade.symbol}")
    print(f">>> Quantity: {trade.quantity}")
    print(f">>> Email: {trade.email}")
    
    # If the trade action is SELL, verify that the user has enough shares
    if trade.action.upper() == "SELL":
        current_shares = 0
        trades = database.get_trades(trade.email)
        for t in trades:
            if t["symbol"].upper() == trade.symbol.upper():
                if t["action"].upper() == "BUY":
                    current_shares += t["quantity"]
                elif t["action"].upper() == "SELL":
                    current_shares -= t["quantity"]
        
        if current_shares < trade.quantity:
            error_message = f"Not enough shares to sell. You own {current_shares} shares."
            print(f">>> ❌ {error_message}")
            print(f"{'='*60}\n")
            return {
                "status": "error",
                "message": error_message
            }
    
    elif trade.action.upper() == "BUY":
        portfolio_data = calculate_portfolio(trade.email)
        available_cash = portfolio_data.get("cash", 0)
        
        executed_price = trader.get_price(trade.symbol)
        if not executed_price or executed_price == 0:
            error_message = f"Cannot determine the price for {trade.symbol}"
            print(f">>> ❌ {error_message}")
            print(f"{'='*60}\n")
            return {
                "status": "error",
                "message": error_message
            }
        
        total_cost = executed_price * trade.quantity
        if available_cash < total_cost:
            error_message = f"Not enough funds. Need ${total_cost:.2f}, have ${available_cash:.2f}"
            print(f">>> ❌ {error_message}")
            print(f"{'='*60}\n")
            return {
                "status": "error",
                "message": error_message
            }
    
    # Execute trade
    trader.trade(trade.action, trade.symbol, trade.quantity)
    executed_price = trader.get_price(trade.symbol)
    total = executed_price * trade.quantity if executed_price else 0

    if trade.email:
        trade_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        database.add_trade(
            trade.email, 
            trade.action, 
            trade.symbol, 
            trade.quantity, 
            executed_price, 
            total, 
            trade_date
        )
        print(f">>> ✅ Trade executed at ${executed_price:.2f}")
        print(f">>> Total: ${total:.2f}")
    else:
        print(">>> ⚠️ No email provided; not recording trade")
    
    print(f"{'='*60}\n")

    return {
        "status": "success",
        "action": trade.action,
        "symbol": trade.symbol,
        "quantity": trade.quantity,
        "price": executed_price,
        "total": total,
        "message": "Trade executed successfully"
    }

@app.get("/historical")
def get_historical_data(
    ticker: str = Query(..., description="Ticker symbol (e.g. AAPL)"),
    period: str = Query("1M", description="Period (e.g. 1D, 1W, 1M, etc.)")
):
    try:
        print(f"📊 Fetching historical data: {ticker} ({period})")
        
        if period == "1D":
            df = yf.Ticker(ticker).history(period="1d", interval="5m", prepost=True)
            if df.empty:
                print("⚠️ No intraday data available")
                return []
            pandas_df = df.reset_index()[["Datetime", "Close"]]
            pandas_df.rename(columns={"Datetime": "date", "Close": "close"}, inplace=True)
            
        elif period == "1W":
            df = yf.Ticker(ticker).history(period="1wk", interval="1h", prepost=True)
            if df.empty:
                print("⚠️ No weekly data available")
                return []
            pandas_df = df.reset_index()[["Datetime", "Close"]]
            pandas_df.rename(columns={"Datetime": "date", "Close": "close"}, inplace=True)
            
        else:
            # For other periods
            period_map = {
                "1M": "1mo",
                "3M": "3mo",
                "YTD": "ytd",
                "1Y": "1y",
                "5Y": "5y",
                "MAX": "max"
            }
            
            yf_period = period_map.get(period, "1mo")
            df = yf.Ticker(ticker).history(period=yf_period)
            
            if df.empty:
                print("⚠️ No historical data available")
                return []
            
            pandas_df = df.reset_index()[["Date", "Close"]]
            pandas_df.rename(columns={"Date": "date", "Close": "close"}, inplace=True)
        
        pandas_df.sort_values("date", inplace=True)
        json_data = pandas_df.to_json(orient="records", date_format="iso")
        data_list = json.loads(json_data)
        
        print(f"✅ Returned {len(data_list)} data points")
        return data_list
        
    except Exception as e:
        print(f"❌ Error fetching historical data: {e}")
        return {"error": str(e)}

def calculate_portfolio(email: str):
    """Calculate portfolio value and positions"""
    base_balance = 10000
    cash = base_balance
    positions = {}
    orders = []
    
    try:
        trades = database.get_trades(email)
    except Exception as e:
        print(f"⚠️ Error retrieving trades: {e}")
        trades = []
    
    trades.sort(key=lambda x: x.get("date", ""))
    
    for trade in trades:
        orders.append(trade)
        action = trade["action"].upper()
        symbol = trade["symbol"]
        qty = trade["quantity"]
        price = trade["price"]
        total_value = trade["total"]
        
        if action == "BUY":
            cash -= total_value
            if symbol in positions:
                pos = positions[symbol]
                new_total_qty = pos["quantity"] + qty
                new_total_cost = (pos["avgCost"] * pos["quantity"]) + (price * qty)
                pos["quantity"] = new_total_qty
                pos["avgCost"] = new_total_cost / new_total_qty
            else:
                positions[symbol] = {"quantity": qty, "avgCost": price}
                
        elif action == "SELL":
            cash += total_value
            if symbol in positions:
                pos = positions[symbol]
                pos["quantity"] -= qty
                if pos["quantity"] <= 0:
                    del positions[symbol]
                    
    positions_list = []
    total_positions_value = 0
    
    for symbol, pos in positions.items():
        current_price = trader.get_price(symbol) or pos["avgCost"]
        market_value = pos["quantity"] * current_price
        total_positions_value += market_value
        
        positions_list.append({
            "symbol": symbol,
            "quantity": pos["quantity"],
            "avgCost": pos["avgCost"],
            "currentPrice": current_price,
            "marketValue": market_value
        })
    
    total_account_value = cash + total_positions_value
    total_profit_loss = total_account_value - base_balance
    
    portfolio = {
        "baseBalance": base_balance,
        "cash": cash,
        "positions": positions_list,
        "orders": orders,
        "totalPositionsValue": total_positions_value,
        "totalAccountValue": total_account_value,
        "totalProfitLoss": total_profit_loss
    }
    
    return portfolio

@app.get("/portfolio")
def get_portfolio(email: str = Query(..., description="User email for portfolio retrieval")):
    try:
        print(f"📈 Fetching portfolio for {email}")
        portfolio = calculate_portfolio(email)
        print(f"✅ Portfolio loaded: ${portfolio['totalAccountValue']:.2f}")
        return {"status": "success", "portfolio": portfolio}
    except Exception as e:
        print(f"❌ Portfolio error: {e}")
        return {"status": "error", "message": str(e)}

@app.websocket("/ws_portfolio")
async def websocket_portfolio_endpoint(
    websocket: WebSocket, 
    email: str = Query(..., description="User email for portfolio updates")
):
    await websocket.accept()
    print(f"📡 Portfolio WebSocket connected for {email}")
    
    try:
        while True:
            portfolio = calculate_portfolio(email)
            await websocket.send_text(json.dumps({"portfolio": portfolio}))
            await asyncio.sleep(10)
    except WebSocketDisconnect:
        print(f"📡 Portfolio WebSocket disconnected for {email}")
    except Exception as e:
        print(f"❌ Portfolio WebSocket error: {e}")
        try:
            await websocket.close()
        except:
            pass

@app.get("/")
def root():
    return {
        "status": "ok",
        "message": "Market Sphere WebSocket Server",
        "version": "2.0.0",
        "stocks_tracked": len(tickers),
        "endpoints": {
            "websocket": "ws://localhost:8000/ws",
            "portfolio": "/portfolio?email=user@example.com",
            "trade": "/trade (POST)",
            "historical": "/historical?ticker=AAPL&period=1M"
        }
    }

@app.get("/health")
def health():
    return {
        "status": "healthy",
        "stocks": tickers,
        "total_stocks": len(tickers)
    }

app.include_router(ai_router)

if __name__ == "__main__":
    import uvicorn
    print("\n" + "="*60)
    print("🚀 Starting Market Sphere WebSocket Server")
    print("="*60)
    print(f"📊 Tracking {len(tickers)} stocks")
    print(f"🌐 Server: http://0.0.0.0:8000")
    print(f"📡 WebSocket: ws://localhost:8000/ws")
    print(f"📈 Portfolio: http://localhost:8000/portfolio")
    print("="*60 + "\n")
    
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")