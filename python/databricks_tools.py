# databricks_tools.py - Optimized with connection pooling and better error handling
from databricks import sql
import os
from dotenv import load_dotenv

load_dotenv('secrets.env')

DATABRICKS_HOST = os.getenv("DATABRICKS_HOST")
DATABRICKS_PATH = os.getenv("DATABRICKS_HTTP_PATH")
DATABRICKS_TOKEN = os.getenv("DATABRICKS_TOKEN")

# Global connection pool
_connection = None

def get_databricks_connection():
    """Reuse existing connection instead of creating new ones"""
    global _connection
    
    try:
        # Try to use existing connection
        if _connection is not None:
            try:
                # Test if connection is still alive
                cursor = _connection.cursor()
                cursor.execute("SELECT 1")
                cursor.close()
                print(f">>> ♻️  Reusing existing Databricks connection")
                return _connection
            except Exception as e:
                print(f">>> ⚠️  Connection expired: {str(e)[:50]}")
                _connection = None
        
        # Create new connection
        print(f">>> Creating new Databricks connection to {DATABRICKS_HOST}")
        _connection = sql.connect(
            server_hostname=DATABRICKS_HOST,
            http_path=DATABRICKS_PATH,
            access_token=DATABRICKS_TOKEN,
            _socket_timeout=60,
            _connection_timeout=60
        )
        print(f">>> ✅ Connection established successfully")
        
    except Exception as e:
        print(f">>> ❌ Connection failed: {e}")
        _connection = None
        raise
    
    return _connection

def close_connection():
    """Close the global connection"""
    global _connection
    if _connection:
        try:
            _connection.close()
            print(">>> Connection closed")
        except:
            pass
        _connection = None

def query_stock_data(symbol=None, limit=10):
    """Query stock data from Delta Lake"""
    try:
        print(f"\n{'='*60}")
        print(f">>> 🔍 QUERY_STOCK_DATA called")
        print(f">>> Symbol: {symbol}, Limit: {limit}")
        
        conn = get_databricks_connection()
        cursor = conn.cursor()
        
        if symbol:
            query = f"""
                SELECT * FROM paper_trading.stocks_ohlcv
                WHERE symbol = '{symbol.upper()}'
                ORDER BY date DESC
                LIMIT {limit}
            """
            print(f">>> Querying {symbol.upper()} with limit {limit}")
        else:
            query = f"""
                SELECT * FROM paper_trading.stocks_ohlcv
                ORDER BY date DESC
                LIMIT {limit}
            """
            print(f">>> Querying all stocks with limit {limit}")
        
        print(f">>> Executing query...")
        cursor.execute(query)
        rows = cursor.fetchall()
        
        columns = [desc[0] for desc in cursor.description]
        result = [dict(zip(columns, row)) for row in rows]
        
        print(f">>> ✅ Query returned {len(result)} rows")
        print(f"{'='*60}\n")
        cursor.close()
        
        return result
        
    except Exception as e:
        print(f">>> ❌ Query failed: {e}")
        print(f"{'='*60}\n")
        # Reset connection on error
        global _connection
        _connection = None
        return {"error": str(e)}

def analyze_stock_performance(symbol):
    """Analyze stock performance metrics"""
    try:
        print(f"\n{'='*60}")
        print(f">>> 📈 ANALYZE_STOCK_PERFORMANCE called")
        print(f">>> Symbol: {symbol}")
        
        conn = get_databricks_connection()
        cursor = conn.cursor()
        
        query = f"""
            SELECT 
                symbol,
                COUNT(*) as trading_days,
                ROUND(MIN(low), 2) as min_price,
                ROUND(MAX(high), 2) as max_price,
                ROUND(AVG(close), 2) as avg_price,
                ROUND(AVG(volume), 0) as avg_volume
            FROM paper_trading.stocks_ohlcv
            WHERE symbol = '{symbol.upper()}'
            GROUP BY symbol
        """
        
        print(f">>> Analyzing performance for {symbol.upper()}")
        print(f">>> Executing analysis query...")
        cursor.execute(query)
        row = cursor.fetchone()
        
        if row:
            columns = [desc[0] for desc in cursor.description]
            result = dict(zip(columns, row))
            print(f">>> ✅ Analysis complete: {symbol.upper()}")
            print(f">>> Trading days: {result['trading_days']}")
            print(f">>> Price range: ${result['min_price']} - ${result['max_price']}")
            print(f">>> Avg price: ${result['avg_price']}")
            print(f"{'='*60}\n")
            cursor.close()
            return result
        else:
            print(f">>> ⚠️  No data found for {symbol.upper()}")
            print(f"{'='*60}\n")
            cursor.close()
            return {"error": f"No data found for {symbol.upper()}"}
        
    except Exception as e:
        print(f">>> ❌ Analysis failed: {e}")
        print(f"{'='*60}\n")
        global _connection
        _connection = None
        return {"error": str(e)}

def compare_stocks(symbols):
    """Compare multiple stocks side by side"""
    try:
        print(f"\n{'='*60}")
        print(f">>> ⚖️  COMPARE_STOCKS called")
        print(f">>> Symbols: {symbols}")
        
        conn = get_databricks_connection()
        cursor = conn.cursor()
        
        # Clean and format symbols
        clean_symbols = [s.strip().upper() for s in symbols if s.strip()]
        
        if not clean_symbols:
            print(f">>> ⚠️  No valid symbols provided")
            print(f"{'='*60}\n")
            return {"error": "No valid symbols provided"}
        
        symbols_str = "','".join(clean_symbols)
        
        query = f"""
            SELECT 
                symbol,
                COUNT(*) as trading_days,
                ROUND(MIN(low), 2) as min_price,
                ROUND(MAX(high), 2) as max_price,
                ROUND(AVG(close), 2) as avg_price,
                ROUND(AVG(volume), 0) as avg_volume
            FROM paper_trading.stocks_ohlcv
            WHERE symbol IN ('{symbols_str}')
            GROUP BY symbol
            ORDER BY symbol
        """
        
        print(f">>> Comparing {len(clean_symbols)} stocks: {clean_symbols}")
        print(f">>> Executing comparison query...")
        cursor.execute(query)
        rows = cursor.fetchall()
        
        columns = [desc[0] for desc in cursor.description]
        results = [dict(zip(columns, row)) for row in rows]
        
        print(f">>> ✅ Comparison complete: {len(results)} stocks analyzed")
        for r in results:
            print(f">>>   - {r['symbol']}: {r['trading_days']} days, avg ${r['avg_price']}")
        print(f"{'='*60}\n")
        cursor.close()
        
        return results
        
    except Exception as e:
        print(f">>> ❌ Comparison failed: {e}")
        print(f"{'='*60}\n")
        global _connection
        _connection = None
        return {"error": str(e)}

# Test connection function
def test_connection():
    """Test the Databricks connection"""
    try:
        print(f"\n{'='*60}")
        print(f">>> 🧪 Testing Databricks connection...")
        conn = get_databricks_connection()
        cursor = conn.cursor()
        
        # Simple test query
        cursor.execute("SELECT 1 as test")
        result = cursor.fetchone()
        
        if result and result[0] == 1:
            print(f">>> ✅ Connection test PASSED")
            print(f"{'='*60}\n")
            cursor.close()
            return True
        else:
            print(f">>> ❌ Connection test FAILED - unexpected result")
            print(f"{'='*60}\n")
            cursor.close()
            return False
            
    except Exception as e:
        print(f">>> ❌ Connection test FAILED: {e}")
        print(f"{'='*60}\n")
        return False

# Cleanup function
def cleanup():
    """Cleanup function to close connections on shutdown"""
    global _connection
    if _connection:
        try:
            close_connection()
            print(">>> Databricks connection cleaned up")
        except Exception as e:
            print(f">>> Error during cleanup: {e}")

# If running directly, test the connection
if __name__ == "__main__":
    print("Testing Databricks connection...")
    
    if test_connection():
        print("\n✅ Connection test successful!")
        
        # Test a simple query
        print("\nTesting analyze_stock_performance for AAPL...")
        result = analyze_stock_performance("AAPL")
        print(f"Result: {result}")
    else:
        print("\n❌ Connection test failed!")
    
    # Cleanup
    cleanup()