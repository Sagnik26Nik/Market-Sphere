# backend/databricks_reader.py

from databricks import sql
import os
from dotenv import load_dotenv

load_dotenv()

DATABRICKS_HOST = "adb-825267025130787.7.azuredatabricks.net"
DATABRICKS_PATH = "/sql/protocolv1/o/825267025130787/1121-020616-f4n0lqsz"
DATABRICKS_TOKEN = os.getenv("DATABRICKS_TOKEN")

def get_stock_data(symbol=None, limit=100):
    conn = sql.connect(
        server_hostname=DATABRICKS_HOST,
        http_path=DATABRICKS_PATH,
        access_token=DATABRICKS_TOKEN
    )
    cursor = conn.cursor()

    base_query = """
        SELECT * FROM delta.`wasbs://data@pprtradinglake.blob.core.windows.net/clean/stocks_ohlcv`
    """

    if symbol:
        base_query += f" WHERE symbol = '{symbol.upper()}'"

    base_query += f" LIMIT {limit}"

    cursor.execute(base_query)
    rows = cursor.fetchall()

    cursor.close()
    conn.close()

    return rows

def get_test_data():
    conn = sql.connect(
        server_hostname=DATABRICKS_HOST,
        http_path=DATABRICKS_PATH,
        access_token=DATABRICKS_TOKEN
    )
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM delta.`wasbs://data@pprtradinglake.blob.core.windows.net/test_delta`
    """)

    rows = cursor.fetchall()
    cursor.close()
    conn.close()

    return rows
