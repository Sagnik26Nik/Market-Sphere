# simple_websocket.py - Simplified version without Spark/Azure
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import yfinance as yf
import asyncio
import json
from datetime import datetime
from profit_loss import PaperTrading
import database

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

tickers = [
    "AAPL", "META", "TSLA", "GOOG", "NFLX", "GOOGL",
    "WMT", "AMD", "AMZN", "MSFT", "NVDA", "DIS", "KO", "PLTR"
]

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            prices = {}
            for symbol in tickers:
                try:
                    ticker_obj = yf.Ticker(symbol)
                    info = ticker_obj.info

                    price = (
                        info.get("postMarketPrice")
                        or info.get("preMarketPrice")
                        or info.get("regularMarketPrice")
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
                except Exception as e:
                    print(f"Failed to fetch {symbol}: {e}")
                    prices[symbol] = {"error": str(e)}
                await asyncio.sleep(0.5)
            await asyncio.sleep(0)
            trader.update_prices(prices)
            await websocket.send_text(json.dumps(prices))
            await asyncio.sleep(5)
    except WebSocketDisconnect:
        print("Client disconnected")
    except Exception as e:
        print("Error:", e)
        await websocket.close()

trader = PaperTrading()

class TradeRequest(BaseModel):
    action: str
    symbol: str
    quantity: int
    email: str

@app.post("/trade")
def execute_trade(trade: TradeRequest):
    print("Received trade payload:", trade.dict())
    
    # If the trade action is SELL, verify that the user has enough shares.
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
            error_message = "Not enough shares to sell"
            print(error_message)
            return {
                "status": "error",
                "message": error_message
            }
    
    elif trade.action.upper() == "BUY":
        portfolio_data = calculate_portfolio(trade.email)
        available_cash = portfolio_data.get("cash", 0)
        
        executed_price = trader.get_price(trade.symbol)
        if not executed_price:
            error_message = "Cannot determine the price for " + trade.symbol
            print(error_message)
            return {
                "status": "error",
                "message": error_message
            }
        
        total_cost = executed_price * trade.quantity
        if available_cash < total_cost:
            error_message = f"Not enough funds to buy. Available funds: ${available_cash:.2f}"
            print(error_message)
            return {
                "status": "error",
                "message": error_message
            }
    
    trader.trade(trade.action, trade.symbol, trade.quantity)
    executed_price = trader.get_price(trade.symbol)
    total = executed_price * trade.quantity if executed_price else 0

    if trade.email:
        trade_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"Inserting trade for {trade.email} at {trade_date}")
        database.add_trade(trade.email, trade.action, trade.symbol, trade.quantity, executed_price, total, trade_date)
    else:
        print("No email provided; not recording trade.")

    return {
        "status": "success",
        "action": trade.action,
        "symbol": trade.symbol,
        "quantity": trade.quantity,
        "price": executed_price,
        "total": total,
        "message": "Trade executed successfully"
    }

class SignupRequest(BaseModel):
    firstName: str
    lastName: str
    email: str
    password: str

@app.post("/signup")
def signup(signup_data: SignupRequest):
    success = database.add_user(signup_data.firstName, signup_data.lastName, signup_data.email, signup_data.password)
    if success:
        return {"status": "success", "message": "User created successfully"}
    else:
        return {"status": "error", "message": "Email already exists"}

class LoginRequest(BaseModel):
    email: str
    password: str

@app.post("/login")
def login(login_data: LoginRequest):
    if database.verify_user(login_data.email, login_data.password):
        return {"status": "success", "message": "Login successful"}
    else:
        return {"status": "error", "message": "Invalid email or password"}

@app.get("/historical")
def get_historical_data(
    ticker: str = Query(..., description="Ticker symbol (e.g. TSLA)"),
    period: str = Query("1M", description="Period (e.g. 1D, 1W, 1M, etc.)")
):
    try:
        print(f"Fetching historical data for ticker: {ticker} and period: {period}")
        
        if period == "1D":
            df_current = yf.Ticker(ticker).history(period="1d", interval="5m", prepost=True)
            if df_current.empty:
                print("No current day data available from yfinance.")
                return []
            pandas_df = df_current.reset_index()[["Datetime", "Close"]]
            pandas_df.rename(columns={"Datetime": "date", "Close": "close"}, inplace=True)
            pandas_df.sort_values("date", inplace=True)
            json_data = pandas_df.to_json(orient="records", date_format="iso")
            data_list = json.loads(json_data)
            return data_list
        
        if period == "1W":
            df_current = yf.Ticker(ticker).history(period="1wk", interval="1h", prepost=True)
            if df_current.empty:
                print("No weekly data available from yfinance.")
                return []
            pandas_df = df_current.reset_index()[["Datetime", "Close"]]
            pandas_df.rename(columns={"Datetime": "date", "Close": "close"}, inplace=True)
            pandas_df.sort_values("date", inplace=True)
            json_data = pandas_df.to_json(orient="records", date_format="iso")
            data_list = json.loads(json_data)
            return data_list
        
        # For other periods, use yfinance directly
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
            return []
        
        pandas_df = df.reset_index()[["Date", "Close"]]
        pandas_df.rename(columns={"Date": "date", "Close": "close"}, inplace=True)
        pandas_df.sort_values("date", inplace=True)
        json_data = pandas_df.to_json(orient="records", date_format="iso")
        data_list = json.loads(json_data)
        return data_list
        
    except Exception as e:
        print("Error in /historical endpoint:", e)
        return {"error": str(e)}

def calculate_portfolio(email: str):
    base_balance = 10000
    cash = base_balance
    positions = {}
    orders = []
    
    try:
        trades = database.get_trades(email)
    except Exception as e:
        print("Error retrieving trades:", e)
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
        portfolio = calculate_portfolio(email)
        return {"status": "success", "portfolio": portfolio}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.websocket("/ws_portfolio")
async def websocket_portfolio_endpoint(websocket: WebSocket, email: str = Query(..., description="User email for portfolio updates")):
    await websocket.accept()
    try:
        while True:
            portfolio = calculate_portfolio(email)
            await websocket.send_text(json.dumps({"portfolio": portfolio}))
            await asyncio.sleep(10)
    except WebSocketDisconnect:
        print(f"Portfolio WebSocket disconnected for {email}")
    except Exception as e:
        print("Error in portfolio WebSocket:", e)
        await websocket.close()

if __name__ == "__main__":
    import uvicorn
    print("Starting simplified WebSocket server on port 8000...")
    uvicorn.run(app, host="0.0.0.0", port=8000)