# ai_api.py
print(">>> ai_api.py starting...")

from flask import Flask, jsonify, request
from flask_cors import CORS
import os
import sys

# Import MCP bridge
print(">>> Attempting to import MCP bridge...")
try:
    from mcp_bridge import mcp_process, send_mcp_request, cleanup_mcp
    print(">>> MCP bridge imported successfully.")
except ImportError as e:
    print(f">>> MCP bridge import failed: {e}")
    mcp_process = None
    send_mcp_request = None
    cleanup_mcp = None

print(">>> Flask app creation starting...")

# Create Flask app
app = Flask(__name__)
CORS(app)

print(">>> Flask app created successfully.")

# ========== DATABRICKS MARKET DATA ENDPOINTS ==========

@app.route("/api/market/test", methods=["GET"])
def market_test():
    """Get test data from Delta Lake"""
    try:
        from databricks_reader import get_test_data
        
        print(">>> /api/market/test called")
        data = get_test_data()
        return jsonify({
            "success": True,
            "rows": len(data),
            "data": data
        })
    except Exception as e:
        print(f">>> Error in market_test: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/api/market/<symbol>", methods=["GET"])
def market_symbol(symbol):
    """Get stock data for a specific symbol"""
    try:
        from databricks_reader import get_stock_data
        
        print(f">>> /api/market/{symbol} called")
        limit = request.args.get('limit', 100, type=int)
        data = get_stock_data(symbol.upper(), limit)
        return jsonify({
            "success": True,
            "symbol": symbol.upper(),
            "rows": len(data),
            "data": data
        })
    except Exception as e:
        print(f">>> Error in market_symbol: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/api/market", methods=["GET"])
def market_all():
    """Get all stock data"""
    try:
        from databricks_reader import get_stock_data
        
        print(">>> /api/market called")
        limit = request.args.get('limit', 200, type=int)
        data = get_stock_data(limit=limit)
        return jsonify({
            "success": True,
            "rows": len(data),
            "data": data
        })
    except Exception as e:
        print(f">>> Error in market_all: {e}")
        return jsonify({"error": str(e)}), 500


# ========== AI QUERY ENDPOINTS ==========

@app.route("/api/ai/query", methods=["POST"])
def ai_query():
    """AI-powered data queries"""
    try:
        from databricks_tools import query_stock_data, analyze_stock_performance, compare_stocks
        
        data = request.json
        tool_name = data.get("tool_name", "query_stock_data")
        params = data.get("params", {})
        
        print(f">>> AI query received: tool={tool_name}, params={params}")
        
        # Execute the requested tool
        if tool_name == "query_stock_data":
            result = query_stock_data(**params)
        elif tool_name == "analyze_stock_performance":
            result = analyze_stock_performance(**params)
        elif tool_name == "compare_stocks":
            result = compare_stocks(**params)
        else:
            return jsonify({"error": f"Unknown tool: {tool_name}"}), 400
        
        return jsonify({
            "success": True,
            "result": result
        })
    except Exception as e:
        print(f">>> AI query error: {e}")
        return jsonify({"error": str(e)}), 500


# ========== MCP AI ENDPOINTS ==========

@app.route("/api/mcp/query", methods=["POST"])
def mcp_query():
    """Send a query to the MCP Data Lake Agent"""
    if not send_mcp_request:
        return jsonify({
            "error": "MCP bridge not available",
            "help": "Make sure mcp_bridge.py is properly configured"
        }), 503
    
    try:
        data = request.json
        tool_name = data.get("tool_name", "query_stock_data")
        params = data.get("params", {})
        
        print(f">>> MCP query received: tool={tool_name}, params={params}")
        
        # Send request with correct format for FastMCP
        result = send_mcp_request("call_tool", {
            "name": tool_name,
            "arguments": params
        })
        
        return jsonify({
            "success": True,
            "result": result
        })
    except Exception as e:
        print(f">>> MCP query error: {e}")
        return jsonify({"error": str(e)}), 500


# ========== HEALTH CHECK ==========

@app.route("/api/health", methods=["GET"])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "ok",
        "mcp_available": mcp_process is not None,
        "endpoints": {
            "market_test": "/api/market/test",
            "market_symbol": "/api/market/<symbol>",
            "market_all": "/api/market",
            "ai_query": "/api/ai/query",
            "mcp_query": "/api/mcp/query" if send_mcp_request else None
        }
    })


# ========== START SERVER ==========

if __name__ == "__main__":
    print(">>> Starting Flask server on port 5001...")
    try:
        app.run(debug=False, port=5001, host='0.0.0.0')
    except KeyboardInterrupt:
        print("\n>>> Shutting down Flask server...")
        if cleanup_mcp:
            cleanup_mcp()
    except Exception as e:
        print(f">>> Flask server error: {e}")
        if cleanup_mcp:
            cleanup_mcp()