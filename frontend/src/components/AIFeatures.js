import React, { useState, useEffect } from "react";
import {
  MessageCircle, X, Send, TrendingUp, TrendingDown, AlertTriangle,
  Brain, BarChart3, Users, Zap, Target, RefreshCw, Copy, Check,
  ChevronDown, ChevronUp, DollarSign, Sparkles, Activity, Shield
} from "lucide-react";
import "./AIFeatures.css";

// This line should be here:
import { marked } from 'marked';

// Configure marked
marked.setOptions({
  breaks: true,
  gfm: true
});
// ==================== FEATURE 1: AI CHATBOT (UPDATED) ====================
export const AIChatbot = ({ user, portfolio }) => {
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      content: "Hi! I'm your AI portfolio advisor. Ask me anything about your investments! 🤖",
      timestamp: new Date()
    }
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSend = async () => {
    if (!input.trim()) return;

    const userMessage = {
      role: "user",
      content: input,
      timestamp: new Date()
    };

    setMessages([...messages, userMessage]);
    setInput("");
    setLoading(true);

    try {
      const response = await fetch("http://127.0.0.1:8000/ai-advisor", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          email: user.email,
          query: input,
          portfolio: portfolio
        })
      });

      const data = await response.json();

      setMessages(prev => [...prev, {
        role: "assistant",
        content: data.response,
        timestamp: new Date()
      }]);
    } catch (error) {
      console.error("AI Chat error:", error);
      setMessages(prev => [...prev, {
        role: "assistant",
        content: "Sorry, I encountered an error. Please try again.",
        timestamp: new Date()
      }]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const quickQuestions = [
    "What's my best performing stock?",
    "Analyze my portfolio risk",
    "Show diversification breakdown",
    "Should I rebalance?"
  ];

  // NEW: Render markdown as HTML
  const renderMarkdown = (text) => {
    const html = marked(text);
    return { __html: html };
  };

  return (
    <>
      <button className="ai-chat-toggle" onClick={() => setIsOpen(!isOpen)}>
        <Brain size={24} />
        <span className="chat-badge">AI</span>
      </button>

      {isOpen && (
        <div className="ai-chat-window">
          <div className="ai-chat-header">
            <div className="chat-header-title">
              <Brain size={20} />
              <span>AI Portfolio Advisor</span>
            </div>
            <button onClick={() => setIsOpen(false)} className="chat-close">
              <X size={20} />
            </button>
          </div>

          <div className="ai-chat-messages">
            {messages.map((msg, idx) => (
              <div key={idx} className={`chat-message ${msg.role}`}>
                <div className="message-avatar">
                  {msg.role === "assistant" ? "🤖" : "👤"}
                </div>
                <div className="message-content">
                  {/* UPDATED: Render markdown */}
                  <div 
                    className="message-text"
                    dangerouslySetInnerHTML={renderMarkdown(msg.content)}
                  />
                  <div className="message-time">
                    {msg.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                  </div>
                </div>
              </div>
            ))}
            {loading && (
              <div className="chat-message assistant">
                <div className="message-avatar">🤖</div>
                <div className="message-content">
                  <div className="typing-indicator">
                    <span></span>
                    <span></span>
                    <span></span>
                  </div>
                </div>
              </div>
            )}
          </div>

          {messages.length === 1 && (
            <div className="quick-questions">
              <p>Quick questions:</p>
              {quickQuestions.map((q, idx) => (
                <button
                  key={idx}
                  className="quick-question"
                  onClick={() => setInput(q)}
                >
                  {q}
                </button>
              ))}
            </div>
          )}

          <div className="ai-chat-input">
            <input
              type="text"
              placeholder="Ask me anything..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyPress={handleKeyPress}
              disabled={loading}
            />
            <button onClick={handleSend} disabled={loading || !input.trim()}>
              <Send size={20} />
            </button>
          </div>
        </div>
      )}
    </>
  );
};

// ==================== FEATURE 2: RISK ANALYTICS DASHBOARD ====================
export const RiskAnalyticsDashboard = ({ portfolio }) => {
  const [riskData, setRiskData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchRiskAnalytics();
  }, [portfolio]);

  const fetchRiskAnalytics = async () => {
    try {
      const response = await fetch("http://127.0.0.1:8000/risk-analytics", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ portfolio })
      });
      const data = await response.json();
      setRiskData(data);
    } catch (error) {
      console.error("Risk analytics error:", error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <div className="risk-loading">Calculating risk metrics...</div>;

  return (
    <section className="risk-analytics-dashboard">
      <div className="section-header">
        <h2><Shield size={24} />Risk Analytics</h2>
        <button className="refresh-button" onClick={fetchRiskAnalytics}>
          <RefreshCw size={16} />
        </button>
      </div>

      <div className="risk-cards-grid">
        <div className="risk-card danger">
          <div className="risk-card-icon">
            <AlertTriangle size={32} />
          </div>
          <div className="risk-card-content">
            <h3>Value at Risk (VaR)</h3>
            <div className="risk-value">${riskData?.var_95?.toFixed(2) || 0}</div>
            <p>Maximum 1-day loss (95% confidence)</p>
          </div>
        </div>

        <div className="risk-card">
          <div className="risk-card-icon">
            <Activity size={32} />
          </div>
          <div className="risk-card-content">
            <h3>Portfolio Beta</h3>
            <div className="risk-value">{riskData?.beta?.toFixed(2) || 1.0}</div>
            <p>{Math.abs((riskData?.beta || 1) - 1) * 100}% {(riskData?.beta || 1) > 1 ? 'more' : 'less'} volatile than market</p>
          </div>
        </div>

        <div className="risk-card success">
          <div className="risk-card-icon">
            <TrendingUp size={32} />
          </div>
          <div className="risk-card-content">
            <h3>Sharpe Ratio</h3>
            <div className="risk-value">{riskData?.sharpe_ratio?.toFixed(2) || 0}</div>
            <p>{riskData?.sharpe_ratio > 1 ? 'Strong' : 'Moderate'} risk-adjusted returns</p>
          </div>
        </div>

        <div className="risk-card">
          <div className="risk-card-icon">
            <BarChart3 size={32} />
          </div>
          <div className="risk-card-content">
            <h3>Volatility</h3>
            <div className="risk-value">{riskData?.volatility?.toFixed(2) || 0}%</div>
            <p>{riskData?.volatility < 15 ? 'Low' : riskData?.volatility < 25 ? 'Moderate' : 'High'} portfolio volatility</p>
          </div>
        </div>
      </div>

      <div className="risk-gauge">
        <h3>Overall Risk Score</h3>
        <div className="gauge-container">
          <div className="gauge-bar">
            <div
              className="gauge-fill"
              style={{
                width: `${Math.min((riskData?.volatility || 0) * 4, 100)}%`,
                backgroundColor: (riskData?.volatility || 0) < 15 ? '#00c853' : (riskData?.volatility || 0) < 25 ? '#ffab00' : '#ff5252'
              }}
            ></div>
          </div>
          <div className="gauge-labels">
            <span>Low</span>
            <span>Moderate</span>
            <span>High</span>
          </div>
        </div>
      </div>
    </section>
  );
};

// ==================== FEATURE 3: PREDICTIVE ALERTS ====================
export const PredictiveAlerts = ({ portfolio }) => {
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchAlerts();
    const interval = setInterval(fetchAlerts, 60000); // Refresh every minute
    return () => clearInterval(interval);
  }, [portfolio]);

  const fetchAlerts = async () => {
    try {
      const response = await fetch("http://127.0.0.1:8000/predictive-alerts", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ portfolio })
      });
      const data = await response.json();
      setAlerts(data.alerts);
    } catch (error) {
      console.error("Alerts error:", error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return null;
  if (alerts.length === 0) return null;

  return (
    <section className="predictive-alerts">
      <div className="alerts-header">
        <h3><Sparkles size={20} />AI Insights & Predictions</h3>
      </div>
      <div className="alerts-container">
        {alerts.slice(0, 3).map((alert, idx) => (
          <div key={idx} className={`alert-card ${alert.type}`}>
            <div className="alert-icon">{alert.icon}</div>
            <div className="alert-content">
              <h4>
                {alert.type === 'prediction' && 'AI Prediction'}
                {alert.type === 'anomaly' && 'Market Anomaly'}
                {alert.type === 'risk' && 'Risk Alert'}
              </h4>
              <p>{alert.message}</p>
              {alert.confidence && (
                <div className="confidence-bar">
                  <span>Confidence: {alert.confidence}%</span>
                  <div className="bar">
                    <div className="fill" style={{ width: `${alert.confidence}%` }}></div>
                  </div>
                </div>
              )}
              {alert.action && (
                <button className="alert-action">Take Action</button>
              )}
            </div>
          </div>
        ))}
      </div>
    </section>
  );
};

// ==================== FEATURE 4: SMART ORDER SUGGESTIONS ====================
export const SmartOrderSuggestions = ({ symbol, action, quantity, currentPrice }) => {
  const [suggestion, setSuggestion] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (symbol && action && quantity && currentPrice) {
      fetchSuggestion();
    }
  }, [symbol, action, quantity, currentPrice]);

  const fetchSuggestion = async () => {
    try {
      const response = await fetch("http://127.0.0.1:8000/smart-order-suggestions", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ symbol, action, quantity, current_price: currentPrice })
      });
      const data = await response.json();
      setSuggestion(data.suggestion);
    } catch (error) {
      console.error("Smart suggestions error:", error);
    } finally {
      setLoading(false);
    }
  };

  if (loading || !suggestion) return null;

  return (
    <div className="smart-suggestion-box">
      <div className="suggestion-header">
        <Zap size={20} />
        <h4>AI Trade Optimization</h4>
      </div>
      <div className="suggestion-content">
        <div className="suggestion-row">
          <span>Current {action === 'BUY' ? 'Ask' : 'Bid'}:</span>
          <span className="value">${action === 'BUY' ? suggestion.current_ask : suggestion.current_bid}</span>
        </div>
        <div className="suggestion-row">
          <span>Bid-Ask Spread:</span>
          <span className="value">${suggestion.spread}</span>
        </div>
        <div className="suggestion-row highlight">
          <span>Recommended Price:</span>
          <span className="value success">${suggestion.recommended_price}</span>
        </div>
        <div className="suggestion-row">
          <span>Potential Savings:</span>
          <span className="value success">+${suggestion.potential_savings}</span>
        </div>
      </div>
      <div className="suggestion-message">
        💡 {suggestion.message}
      </div>
      <div className="confidence-indicator">
        Confidence: {suggestion.confidence}%
      </div>
    </div>
  );
};

// ==================== FEATURE 5: BACKTESTING SIMULATOR ====================
export const BacktestingSimulator = ({ portfolio }) => {
  const [strategy, setStrategy] = useState("DCA Strategy");
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);

  const strategies = [
    "DCA Strategy",
    "Buy the Dip",
    "Momentum Trading",
    "Buy & Hold"
  ];

  const runBacktest = async () => {
    setLoading(true);
    try {
      const response = await fetch("http://127.0.0.1:8000/backtest", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          email: portfolio.email || "user@example.com",
          strategy,
          portfolio
        })
      });
      const data = await response.json();
      setResults(data);
    } catch (error) {
      console.error("Backtest error:", error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="backtesting-simulator">
      <div className="section-header">
        <h2><BarChart3 size={24} />Strategy Simulator</h2>
      </div>

      <div className="simulator-controls">
        <div className="control-group">
          <label>Select Strategy</label>
          <select value={strategy} onChange={(e) => setStrategy(e.target.value)}>
            {strategies.map(s => (
              <option key={s} value={s}>{s}</option>
            ))}
          </select>
        </div>
        <button className="run-backtest-button" onClick={runBacktest} disabled={loading}>
          {loading ? "Running..." : "Run Backtest"}
        </button>
      </div>

      {results && (
        <div className="backtest-results">
          <div className="results-comparison">
            <div className="result-card strategy">
              <h4>{results.strategy_name}</h4>
              <div className="return-value">{results.results.return > 0 ? '+' : ''}{results.results.return}%</div>
              <div className="result-metrics">
                <div className="metric">
                  <span>Sharpe Ratio:</span>
                  <span>{results.results.sharpe}</span>
                </div>
                <div className="metric">
                  <span>Max Drawdown:</span>
                  <span className="danger">{results.results.max_drawdown}%</span>
                </div>
                <div className="metric">
                  <span>Win Rate:</span>
                  <span>{results.results.win_rate}%</span>
                </div>
              </div>
            </div>

            <div className="vs-divider">VS</div>

            <div className="result-card benchmark">
              <h4>Buy & Hold</h4>
              <div className="return-value">+{results.benchmark.return}%</div>
              <div className="result-metrics">
                <div className="metric">
                  <span>Sharpe Ratio:</span>
                  <span>{results.benchmark.sharpe}</span>
                </div>
                <div className="metric">
                  <span>Max Drawdown:</span>
                  <span className="danger">{results.benchmark.max_drawdown}%</span>
                </div>
                <div className="metric">
                  <span>Win Rate:</span>
                  <span>{results.benchmark.win_rate}%</span>
                </div>
              </div>
            </div>
          </div>

          {results.results.return > results.benchmark.return && (
            <div className="backtest-verdict success">
              ✅ Your strategy outperformed buy & hold by {(results.results.return - results.benchmark.return).toFixed(1)}%!
            </div>
          )}
        </div>
      )}
    </section>
  );
};

// ==================== FEATURE 6: SENTIMENT ANALYSIS ====================
export const SentimentDashboard = ({ portfolio }) => {
  const [sentiments, setSentiments] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (portfolio?.positions) {
      fetchSentiments();
    }
  }, [portfolio]);

  const fetchSentiments = async () => {
    const symbols = portfolio.positions.map(p => p.symbol);
    try {
      const response = await fetch("http://127.0.0.1:8000/sentiment-analysis", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ symbols })
      });
      const data = await response.json();
      setSentiments(data.sentiments);
    } catch (error) {
      console.error("Sentiment error:", error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <div>Loading sentiment data...</div>;

  return (
    <section className="sentiment-dashboard">
      <div className="section-header">
        <h2><MessageCircle size={24} />Market Sentiment</h2>
        <button className="refresh-button" onClick={fetchSentiments}>
          <RefreshCw size={16} />
        </button>
      </div>

      <div className="sentiment-list">
        {sentiments.map((sent, idx) => (
          <div key={idx} className="sentiment-card">
            <div className="sentiment-header">
              <span className="symbol">{sent.symbol}</span>
              {sent.trending && <span className="trending-badge">🔥 Trending</span>}
              <span className="mentions">{sent.mentions} mentions</span>
            </div>

            <div className="sentiment-bar">
              <div className="bullish-bar" style={{ width: `${sent.bullish}%` }}>
                {sent.bullish}% Bullish
              </div>
              <div className="bearish-bar" style={{ width: `${sent.bearish}%` }}>
                {sent.bearish}% Bearish
              </div>
            </div>

            <div className="sentiment-score">
              <span>Sentiment Score:</span>
              <span className={sent.sentiment_score > 0 ? 'positive' : 'negative'}>
                {sent.sentiment_score > 0 ? '+' : ''}{(sent.sentiment_score * 100).toFixed(0)}
              </span>
            </div>

            {sent.news_headlines && sent.news_headlines.length > 0 && (
              <div className="news-headlines">
                <h5>Recent News:</h5>
                <ul>
                  {sent.news_headlines.map((headline, i) => (
                    <li key={i}>{headline}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        ))}
      </div>
    </section>
  );
};

// ==================== FEATURE 9: SOCIAL TRADING ====================
export const SocialTradingLeaderboard = () => {
  const [traders, setTraders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [copiedTrader, setCopiedTrader] = useState(null);

  useEffect(() => {
    fetchTopTraders();
  }, []);

  const fetchTopTraders = async () => {
    try {
      const response = await fetch("http://127.0.0.1:8000/top-traders");
      const data = await response.json();
      setTraders(data.traders);
    } catch (error) {
      console.error("Leaderboard error:", error);
    } finally {
      setLoading(false);
    }
  };

  const copyTrader = async (traderName) => {
    try {
      const response = await fetch("http://127.0.0.1:8000/copy-portfolio", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ trader_name: traderName })
      });
      const data = await response.json();
      setCopiedTrader(data);
    } catch (error) {
      console.error("Copy trader error:", error);
    }
  };

  if (loading) return <div>Loading leaderboard...</div>;

  return (
    <section className="social-trading-leaderboard">
      <div className="section-header">
        <h2><Users size={24} />Top Traders</h2>
      </div>

      <div className="leaderboard-table">
        <table>
          <thead>
            <tr>
              <th>Rank</th>
              <th>Trader</th>
              <th>Return</th>
              <th>Followers</th>
              <th>Win Rate</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            {traders.map((trader, idx) => (
              <tr key={idx}>
                <td>
                  <div className="rank-badge">#{trader.rank}</div>
                </td>
                <td>
                  <div className="trader-info">
                    <span className="avatar">{trader.avatar}</span>
                    <span className="name">{trader.name}</span>
                  </div>
                </td>
                <td className="return-cell">
                  <span className="positive">+{trader.return}%</span>
                </td>
                <td>{trader.followers.toLocaleString()}</td>
                <td>{trader.win_rate}%</td>
                <td>
                  <button
                    className="copy-button"
                    onClick={() => copyTrader(trader.name)}
                  >
                    <Copy size={16} />
                    Copy
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {copiedTrader && (
        <div className="copy-modal-overlay" onClick={() => setCopiedTrader(null)}>
          <div className="copy-modal" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h3>Copy {copiedTrader.trader}'s Portfolio</h3>
              <button onClick={() => setCopiedTrader(null)}>
                <X size={20} />
              </button>
            </div>
            <div className="modal-body">
              <h4>Portfolio Composition:</h4>
              <div className="composition-list">
                {copiedTrader.composition.map((pos, idx) => (
                  <div key={idx} className="composition-item">
                    <span className="symbol">{pos.symbol}</span>
                    <div className="allocation-bar">
                      <div
                        className="allocation-fill"
                        style={{ width: `${pos.allocation}%` }}
                      ></div>
                    </div>
                    <span className="percentage">{pos.allocation}%</span>
                  </div>
                ))}
              </div>
              <button className="execute-copy-button">
                <Check size={16} />
                Execute Copy Trade
              </button>
            </div>
          </div>
        </div>
      )}
    </section>
  );
};

// ==================== FEATURE 10: AI REBALANCING ====================
export const AIRebalancing = ({ portfolio, onExecuteRebalance }) => {
  const [plan, setPlan] = useState(null);
  const [loading, setLoading] = useState(false);
  const [executing, setExecuting] = useState(false);

  const generatePlan = async () => {
    setLoading(true);
    try {
      const response = await fetch("http://127.0.0.1:8000/ai-rebalancing", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ portfolio })
      });
      const data = await response.json();
      setPlan(data);
    } catch (error) {
      console.error("Rebalancing error:", error);
    } finally {
      setLoading(false);
    }
  };

  const executePlan = async () => {
    setExecuting(true);
    // Execute trades one by one
    for (const trade of plan.plan) {
      await onExecuteRebalance(trade);
      await new Promise(resolve => setTimeout(resolve, 1000));
    }
    setExecuting(false);
    setPlan(null);
  };

  return (
    <section className="ai-rebalancing">
      <div className="section-header">
        <h2><Target size={24} />AI-Powered Rebalancing</h2>
      </div>

      {!plan ? (
        <div className="rebalancing-intro">
          <p>Let AI analyze your portfolio and suggest optimal rebalancing trades to maintain target allocation.</p>
          <button
            className="generate-plan-button"
            onClick={generatePlan}
            disabled={loading}
          >
            {loading ? "Analyzing..." : "Generate Rebalancing Plan"}
          </button>
        </div>
      ) : (
        <div className="rebalancing-plan">
          <div className="plan-header">
            <h3>Rebalancing Plan</h3>
            <p>Target: {plan.target_allocation}</p>
          </div>

          {plan.plan.length === 0 ? (
            <div className="no-rebalancing">
              ✅ Your portfolio is well balanced! No trades needed.
            </div>
          ) : (
            <>
              <div className="trade-list">
                {plan.plan.map((trade, idx) => (
                  <div key={idx} className={`trade-item ${trade.action.toLowerCase()}`}>
                    <div className="trade-action">
                      {trade.action === 'BUY' ? <TrendingUp size={20} /> : <TrendingDown size={20} />}
                      <span className="action-label">{trade.action}</span>
                    </div>
                    <div className="trade-details">
                      <span className="quantity">{trade.quantity} shares</span>
                      <span className="symbol">{trade.symbol}</span>
                    </div>
                    <div className="trade-reason">{trade.reason}</div>
                    <div className="trade-amount">
                      ${(trade.expected_proceeds || trade.expected_cost || 0).toFixed(2)}
                    </div>
                  </div>
                ))}
              </div>

              <div className="plan-summary">
                <p>Total trades: {plan.estimated_trades}</p>
                <button
                  className="execute-rebalance-button"
                  onClick={executePlan}
                  disabled={executing}
                >
                  {executing ? "Executing..." : "Execute Rebalancing Plan"}
                </button>
              </div>
            </>
          )}
        </div>
      )}
    </section>
  );
};