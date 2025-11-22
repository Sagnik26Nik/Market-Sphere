from flask import Flask, jsonify, request
import traceback
import sys

print(">>> ai_api.py starting...")
print(">>> Attempting to import MCP bridge...")

try:
    from mcp_subprocess_client import call_mcp
    print(">>> MCP bridge imported successfully.")
except Exception as e:
    print(">>> ERROR importing mcp_subprocess_client:", e)
    traceback.print_exc()
    sys.exit(1)

# Databricks reader import
from databricks_reader import get_stock_data, get_test_data

print(">>> Flask app creation starting...")
app = Flask(__name__)
app.config['WTF_CSRF_ENABLED'] = False
app.config['SESSION_COOKIE_SECURE'] = False
app.config['SESSION_COOKIE_HTTPONLY'] = False
app.config['SESSION_COOKIE_SAMESITE'] = "Lax"
# -------------------------
# AI Query Endpoint
# -------------------------
@app.route("/api/ai_query", methods=["POST"])
def ai_query():
    try:
        body = request.json
        method = body.get("method")
        params = body.get("params", {})
        result = call_mcp(method, params)
        return jsonify(result)
    except Exception as e:
        print(">>> ERROR during MCP call:", e)
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

# -------------------------
# Databricks endpoints
# -------------------------

@app.route("/api/market/test")
def test_data():
    try:
        data = get_test_data()
        return jsonify([dict(row) for row in data])
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/market/<symbol>")
def market_symbol(symbol):
    try:
        data = get_stock_data(symbol.upper())
        return jsonify([dict(row) for row in data])
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/market", methods=["GET"])
def market_all():
    try:
        data = get_stock_data(limit=200)
        return jsonify([dict(row) for row in data])
    except Exception as e:
        return jsonify({"error": str(e)}), 500

print(">>> Starting Flask server on port 5001...")
app.run(port=5001)
