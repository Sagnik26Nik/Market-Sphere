# databricks_tools.py
from databricks import sql
import os
from dotenv import load_dotenv

load_dotenv('secrets.env')

DATABRICKS_HOST = os.getenv("DATABRICKS_HOST")
DATABRICKS_PATH = os.getenv("DATABRICKS_HTTP_PATH")
DATABRICKS_TOKEN = os.getenv("DATABRICKS_TOKEN")

def get_databricks_connection():
    """Create Databricks connection"""
    print(f">>> Connecting to Databricks: {DATABRICKS_HOST}")
    return sql.connect(
        server_hostname=DATABRICKS_HOST,
        http_path=DATABRICKS_PATH,
        access_token=DATABRICKS_TOKEN,
        _socket_timeout=30  # 30 second timeout
    )

def query_stock_data(symbol=None, limit=10):
    """Query stock data from Delta Lake"""
    conn = None
    try:
        conn = get_databricks_connection()
        cursor = conn.cursor()
        
        if symbol:
            query = f"""
                SELECT * FROM paper_trading.stocks_ohlcv
                WHERE symbol = '{symbol.upper()}'
                ORDER BY date DESC
                LIMIT {limit}
            """
        else:
            query = f"""
                SELECT * FROM paper_trading.stocks_ohlcv
                ORDER BY date DESC
                LIMIT {limit}
            """
        
        print(f">>> Executing query: {query[:80]}...")
        cursor.execute(query)
        rows = cursor.fetchall()
        
        columns = [desc[0] for desc in cursor.description]
        result = [dict(zip(columns, row)) for row in rows]
        
        print(f">>> Query returned {len(result)} rows")
        cursor.close()
        
        return result
        
    except Exception as e:
        print(f"❌ Query failed: {e}")
        return {"error": str(e)}
    finally:
        if conn:
            conn.close()

def analyze_stock_performance(symbol):
    """Analyze stock performance"""
    conn = None
    try:
        conn = get_databricks_connection()
        cursor = conn.cursor()
        
        query = f"""
            SELECT 
                symbol,
                COUNT(*) as trading_days,
                MIN(low) as min_price,
                MAX(high) as max_price,
                ROUND(AVG(close), 2) as avg_price,
                ROUND(AVG(volume), 0) as avg_volume
            FROM paper_trading.stocks_ohlcv
            WHERE symbol = '{symbol.upper()}'
            GROUP BY symbol
        """
        
        print(f">>> Executing analysis query for {symbol}")
        cursor.execute(query)
        row = cursor.fetchone()
        
        if row:
            columns = [desc[0] for desc in cursor.description]
            result = dict(zip(columns, row))
            print(f">>> Analysis complete for {symbol}")
            cursor.close()
            return result
        else:
            print(f">>> No data found for {symbol}")
            return {"error": f"No data found for {symbol.upper()}"}
        
    except Exception as e:
        print(f"❌ Analysis failed: {e}")
        return {"error": str(e)}
    finally:
        if conn:
            conn.close()

def compare_stocks(symbols):
    """Compare multiple stocks"""
    conn = None
    try:
        conn = get_databricks_connection()
        cursor = conn.cursor()
        
        symbols_str = "','".join([s.upper() for s in symbols])
        
        query = f"""
            SELECT 
                symbol,
                COUNT(*) as trading_days,
                ROUND(MIN(low), 2) as min_price,
                ROUND(MAX(high), 2) as max_price,
                ROUND(AVG(close), 2) as avg_price
            FROM paper_trading.stocks_ohlcv
            WHERE symbol IN ('{symbols_str}')
            GROUP BY symbol
            ORDER BY symbol
        """
        
        print(f">>> Comparing stocks: {symbols}")
        cursor.execute(query)
        rows = cursor.fetchall()
        
        columns = [desc[0] for desc in cursor.description]
        results = [dict(zip(columns, row)) for row in rows]
        
        print(f">>> Comparison complete: {len(results)} stocks")
        cursor.close()
        
        return results
        
    except Exception as e:
        print(f"❌ Comparison failed: {e}")
        return {"error": str(e)}
    finally:
        if conn:
            conn.close()