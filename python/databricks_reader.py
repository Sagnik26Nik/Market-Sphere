# databricks_reader.py
from databricks import sql
import os
from dotenv import load_dotenv

load_dotenv('secrets.env')

DATABRICKS_HOST = os.getenv("DATABRICKS_HOST")
DATABRICKS_PATH = os.getenv("DATABRICKS_HTTP_PATH")
DATABRICKS_TOKEN = os.getenv("DATABRICKS_TOKEN")

def _get_connection():
    """Create a new Databricks connection"""
    if not DATABRICKS_TOKEN:
        raise ValueError("DATABRICKS_TOKEN not found in secrets.env")
    
    if not DATABRICKS_HOST:
        raise ValueError("DATABRICKS_HOST not found in secrets.env")
    
    if not DATABRICKS_PATH:
        raise ValueError("DATABRICKS_HTTP_PATH not found in secrets.env")
    
    print(f">>> Connecting to Databricks: {DATABRICKS_HOST}")
    
    return sql.connect(
        server_hostname=DATABRICKS_HOST,
        http_path=DATABRICKS_PATH,
        access_token=DATABRICKS_TOKEN
    )

def get_stock_data(symbol=None, limit=100):
    """Read stock data from Delta Lake via Databricks SQL"""
    conn = None
    try:
        conn = _get_connection()
        cursor = conn.cursor()
        
        # Use the registered table name
        if symbol:
            query = f"""
                SELECT * FROM paper_trading.stocks_ohlcv
                WHERE symbol = '{symbol}'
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
        print(f"❌ Databricks query failed: {e}")
        raise
    finally:
        if conn:
            conn.close()

def get_test_data():
    """Read test data"""
    conn = None
    try:
        conn = _get_connection()
        cursor = conn.cursor()
        
        query = "SELECT * FROM paper_trading.test_delta"
        
        print(f">>> Executing test query: {query}")
        cursor.execute(query)
        
        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        result = [dict(zip(columns, row)) for row in rows]
        
        print(f">>> Test query returned {len(result)} rows")
        
        cursor.close()
        return result
        
    except Exception as e:
        print(f"❌ Test data query failed: {e}")
        raise
    finally:
        if conn:
            conn.close()