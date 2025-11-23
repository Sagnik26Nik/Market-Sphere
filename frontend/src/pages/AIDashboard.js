import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { signOut } from "firebase/auth";
import { auth } from "../firebaseConfig";
import { TrendingUp, BarChart2, Search, AlertCircle } from "lucide-react";
import "../index.css";
import "./ai-dashboard.css";

const AIDashboard = ({ user }) => {
  const [toolName, setToolName] = useState("analyze_stock_performance");
  const [symbol, setSymbol] = useState("AAPL");
  const [symbols, setSymbols] = useState(["AAPL", "MSFT"]);
  const [limit, setLimit] = useState(10);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [isLoggingOut, setIsLoggingOut] = useState(false);
  const navigate = useNavigate();

  const handleLogout = async () => {
    try {
      setIsLoggingOut(true);
      await signOut(auth);
      navigate("/login");
    } catch (error) {
      console.error("Error signing out:", error);
    } finally {
      setIsLoggingOut(false);
    }
  };

  const handleQuery = async () => {
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      let params = {};
      
      if (toolName === "query_stock_data") {
        params = { symbol: symbol || null, limit: parseInt(limit) };
      } else if (toolName === "analyze_stock_performance") {
        params = { symbol };
      } else if (toolName === "compare_stocks") {
        params = { symbols: symbols.filter(s => s.trim()) };
      }

      const response = await fetch("http://localhost:5001/api/ai/query", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          tool_name: toolName,
          params: params,
        }),
      });

      const data = await response.json();
      
      if (data.success) {
        setResult(data.result);
      } else {
        setError(data.error || "Query failed");
      }
    } catch (err) {
      console.error("AI query error:", err);
      setError("Failed to execute query. Make sure the backend is running.");
    } finally {
      setLoading(false);
    }
  };

  const renderResult = () => {
    if (!result) return null;

    if (result.error) {
      return (
        <div className="result-error">
          <AlertCircle size={20} />
          <p>{result.error}</p>
        </div>
      );
    }

    // Handle different result types
    if (Array.isArray(result)) {
      // Stock data or comparison
      return (
        <div className="result-table">
          <table>
            <thead>
              <tr>
                {Object.keys(result[0] || {}).map((key) => (
                  <th key={key}>{key}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {result.map((row, idx) => (
                <tr key={idx}>
                  {Object.values(row).map((val, i) => (
                    <td key={i}>
                      {typeof val === "number" ? val.toFixed(2) : val}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      );
    } else if (typeof result === "object") {
      // Analysis result
      return (
        <div className="result-analysis">
          {Object.entries(result).map(([key, value]) => (
            <div key={key} className="analysis-item">
              <span className="analysis-label">{key.replace(/_/g, " ")}:</span>
              <span className="analysis-value">
                {typeof value === "number" ? value.toLocaleString() : value}
              </span>
            </div>
          ))}
        </div>
      );
    }

    return <pre>{JSON.stringify(result, null, 2)}</pre>;
  };

  return (
    <div className="ai-dashboard-container">
      <nav className="navbar">
        <div className="navbar-logo">Bearhood AI</div>
        <div className="navbar-items">
          <div className="navbar-links">
            <a href="/dashboard" className="nav-link">Dashboard</a>
            <a href="/portfolio" className="nav-link">Portfolio</a>
            <a href="/ai-dashboard" className="nav-link active">AI Analytics</a>
          </div>
          <div className="navbar-user">
            {user && (
              <span className="user-greeting">
                Welcome, {user.email.split("@")[0]}
              </span>
            )}
            <button 
              className="logout-button" 
              onClick={handleLogout}
              disabled={isLoggingOut}
            >
              {isLoggingOut ? "..." : "Logout"}
            </button>
          </div>
        </div>
      </nav>

      <main className="ai-dashboard-main">
        <div className="ai-dashboard-header">
          <h1>AI-Powered Stock Analytics</h1>
          <p>Query your Databricks Delta Lake using natural language AI tools</p>
        </div>

        <div className="query-builder">
          <div className="query-section">
            <h2>Select Analysis Type</h2>
            <div className="tool-selector">
              <button
                className={`tool-button ${toolName === "query_stock_data" ? "active" : ""}`}
                onClick={() => setToolName("query_stock_data")}
              >
                <Search size={20} />
                Query Stock Data
              </button>
              <button
                className={`tool-button ${toolName === "analyze_stock_performance" ? "active" : ""}`}
                onClick={() => setToolName("analyze_stock_performance")}
              >
                <TrendingUp size={20} />
                Analyze Performance
              </button>
              <button
                className={`tool-button ${toolName === "compare_stocks" ? "active" : ""}`}
                onClick={() => setToolName("compare_stocks")}
              >
                <BarChart2 size={20} />
                Compare Stocks
              </button>
            </div>
          </div>

          <div className="query-params">
            <h2>Parameters</h2>
            {toolName === "query_stock_data" && (
              <div className="param-group">
                <label>Symbol (optional):</label>
                <input
                  type="text"
                  value={symbol}
                  onChange={(e) => setSymbol(e.target.value.toUpperCase())}
                  placeholder="e.g., AAPL"
                />
                <label>Limit:</label>
                <input
                  type="number"
                  value={limit}
                  onChange={(e) => setLimit(e.target.value)}
                  min="1"
                  max="100"
                />
              </div>
            )}

            {toolName === "analyze_stock_performance" && (
              <div className="param-group">
                <label>Symbol:</label>
                <select
                  value={symbol}
                  onChange={(e) => setSymbol(e.target.value)}
                >
                  <option value="AAPL">AAPL - Apple</option>
                  <option value="MSFT">MSFT - Microsoft</option>
                  <option value="GOOGL">GOOGL - Google</option>
                  <option value="TSLA">TSLA - Tesla</option>
                  <option value="AMZN">AMZN - Amazon</option>
                </select>
              </div>
            )}

            {toolName === "compare_stocks" && (
              <div className="param-group">
                <label>Symbols (comma-separated):</label>
                <input
                  type="text"
                  value={symbols.join(", ")}
                  onChange={(e) => setSymbols(e.target.value.split(",").map(s => s.trim().toUpperCase()))}
                  placeholder="e.g., AAPL, MSFT, GOOGL"
                />
              </div>
            )}

            <button
              className="execute-button"
              onClick={handleQuery}
              disabled={loading}
            >
              {loading ? "Analyzing..." : "Execute Query"}
            </button>
          </div>
        </div>

        {error && (
          <div className="error-message">
            <AlertCircle size={20} />
            <p>{error}</p>
          </div>
        )}

        {result && (
          <div className="results-section">
            <h2>Results</h2>
            {renderResult()}
          </div>
        )}
      </main>
    </div>
  );
};

export default AIDashboard;