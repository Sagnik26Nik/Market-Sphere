import React, { useState, useRef, useEffect } from "react";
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
  const [executionTime, setExecutionTime] = useState(null);
  const [isCached, setIsCached] = useState(false);
  const navigate = useNavigate();
  
  // Use ref to track if query is in progress
  const isExecutingRef = useRef(false);

  // ✅ NEW: Clear results when tool changes
  useEffect(() => {
    console.log(`🔄 Tool changed to: ${toolName}`);
    setResult(null);
    setError(null);
    setExecutionTime(null);
    setIsCached(false);
  }, [toolName]);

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
    // CRITICAL: Prevent multiple simultaneous requests
    if (isExecutingRef.current) {
      console.warn("⚠️ Query already in progress - ignoring duplicate click");
      return;
    }

    // Lock the execution
    isExecutingRef.current = true;
    setLoading(true);
    setError(null);
    setResult(null);
    setExecutionTime(null);
    setIsCached(false);

    // Status messages for user feedback
    const statusMessages = {
      query_stock_data: "📊 Querying stock data from Databricks...",
      analyze_stock_performance: "📈 Analyzing stock performance...",
      compare_stocks: "⚖️ Comparing stocks..."
    };

    console.log(`\n${'='.repeat(60)}`);
    console.log(`>>> 🎯 SINGLE QUERY STARTING`);
    console.log(`>>> Tool: ${toolName}`);
    console.log(statusMessages[toolName]);

    try {
      let params = {};
      
      if (toolName === "query_stock_data") {
        params = { symbol: symbol || null, limit: parseInt(limit) };
      } else if (toolName === "analyze_stock_performance") {
        params = { symbol };
      } else if (toolName === "compare_stocks") {
        params = { symbols: symbols.filter(s => s.trim()) };
      }

      console.log(`>>> Parameters:`, params);

      const startTime = Date.now();

      const response = await fetch("http://localhost:5001/api/ai/query", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          tool_name: toolName,
          params: params,
        }),
      });

      const data = await response.json();
      
      const endTime = Date.now();
      const elapsed = ((endTime - startTime) / 1000).toFixed(2);
      
      console.log(`✅ Query completed in ${elapsed}s`);
      console.log(`Cache status: ${data.cached ? '🟢 HIT' : '🔴 MISS'}`);
      console.log(`${'='.repeat(60)}\n`);
      
      if (data.success) {
        setResult(data.result);
        setExecutionTime(data.execution_time || `${elapsed}s`);
        setIsCached(data.cached || false);
      } else {
        setError(data.error || "Query failed");
      }
    } catch (err) {
      console.error("❌ AI query error:", err);
      setError("Failed to execute query. Make sure the backend is running.");
    } finally {
      setLoading(false);
      // Unlock execution
      isExecutingRef.current = false;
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
        <div className="navbar-logo">MarketSphere AI</div>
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
          <p>Query your Databricks Delta Lake using AI tools with intelligent caching</p>
        </div>

        <div className="query-builder">
          <div className="query-section">
            <h2>Select Analysis Type</h2>
            <div className="tool-selector">
              <button
                className={`tool-button ${toolName === "query_stock_data" ? "active" : ""}`}
                onClick={() => setToolName("query_stock_data")}
                disabled={loading}
              >
                <Search size={20} />
                Query Stock Data
              </button>
              <button
                className={`tool-button ${toolName === "analyze_stock_performance" ? "active" : ""}`}
                onClick={() => setToolName("analyze_stock_performance")}
                disabled={loading}
              >
                <TrendingUp size={20} />
                Analyze Performance
              </button>
              <button
                className={`tool-button ${toolName === "compare_stocks" ? "active" : ""}`}
                onClick={() => setToolName("compare_stocks")}
                disabled={loading}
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
                <label>Symbol (Optional):</label>
                <input
                  type="text"
                  value={symbol}
                  onChange={(e) => setSymbol(e.target.value.toUpperCase())}
                  placeholder="e.g., AAPL"
                  disabled={loading}
                />
                <small style={{ color: '#888', fontSize: '12px', marginTop: '5px' }}>
                  Available: AAPL, MSFT, GOOGL, AMZN, META, NVDA, TSLA, AMD, WMT, KO, DIS, NFLX, JPM, V, BA, PLTR
                </small>
                <label>Limit:</label>
                <input
                  type="number"
                  value={limit}
                  onChange={(e) => setLimit(e.target.value)}
                  min="1"
                  max="100"
                  disabled={loading}
                />
              </div>
            )}

            {toolName === "analyze_stock_performance" && (
              <div className="param-group">
                <label>Symbol:</label>
                <select
                  value={symbol}
                  onChange={(e) => setSymbol(e.target.value)}
                  disabled={loading}
                >
                  
                    <option value="AAPL">AAPL - Apple</option>
                    <option value="MSFT">MSFT - Microsoft</option>
                    <option value="GOOGL">GOOGL - Alphabet</option>
                    <option value="AMZN">AMZN - Amazon</option>
                    <option value="META">META - Meta</option>
                    <option value="NVDA">NVDA - NVIDIA</option>
                    <option value="TSLA">TSLA - Tesla</option>
                    <option value="AMD">AMD - AMD</option>
                  
                  
                    <option value="WMT">WMT - Walmart</option>
                    <option value="KO">KO - Coca-Cola</option>
                    <option value="DIS">DIS - Disney</option>
                    <option value="NFLX">NFLX - Netflix</option>
                  
                  
                    <option value="JPM">JPM - JPMorgan Chase</option>
                    <option value="V">V - Visa</option>
                    <option value="BA">BA - Boeing</option>
                    <option value="PLTR">PLTR - Palantir</option>
                  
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
                  placeholder="e.g., AAPL, MSFT, GOOGL, NVDA"
                  disabled={loading}
                />
                <small style={{ color: '#888', fontSize: '12px', marginTop: '5px' }}>
                  Available: AAPL, MSFT, GOOGL, AMZN, META, NVDA, TSLA, AMD, WMT, KO, DIS, NFLX, JPM, V, BA, PLTR
                </small>
              </div>
            )}

            <button
              className="execute-button"
              onClick={handleQuery}
              disabled={loading}
            >
              {loading ? (
                <>
                  <div className="spinner-container">
                    <div className="spinner"></div>
                  </div>
                  Analyzing... Please wait (first query may take 10-15s)
                </>
              ) : (
                "Execute Query"
              )}
            </button>
            
            {/* Performance info */}
            {executionTime && (
              <div className="performance-info">
                <span className="perf-time">⏱️ Execution time: {executionTime}</span>
                {isCached && (
                  <span className="perf-cache">⚡ Served from cache (15x faster!)</span>
                )}
              </div>
            )}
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
            <div className="results-header">
              <h2>Results</h2>
              {isCached && (
                <span className="cache-badge">⚡ Cached Result</span>
              )}
            </div>
            {renderResult()}
          </div>
        )}
      </main>
    </div>
  );
};

export default AIDashboard;