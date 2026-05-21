import { useEffect, useState } from "react";
import { api } from "./api";
import "./App.css";

import StatCard from "./components/StatCard";
import EmailTable from "./components/EmailTable";
import AgentPanel from "./components/AgentPanel";
import AnalyticsPanel from "./components/AnalyticsPanel";

export default function App() {
  const [stats, setStats] = useState({});
  const [emails, setEmails] = useState([]);
  const [categoryData, setCategoryData] = useState([]);
  const [sentimentData, setSentimentData] = useState([]);

  const [selectedEmail, setSelectedEmail] = useState(null);
  const [agentTrace, setAgentTrace] = useState(null);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function loadDashboard() {
    try {
      setLoading(true);
      setError("");

      const [statsRes, emailsRes, categoryRes, sentimentRes] =
        await Promise.all([
          api.getStats(),
          api.getEmails(),
          api.getCategoryBreakdown(),
          api.getSentimentTrend()
        ]);

      setStats(statsRes.data);
      setEmails(emailsRes.data);
      setCategoryData(categoryRes.data);
      setSentimentData(sentimentRes.data);
    } catch (err) {
      console.error(err);
      setError("Could not connect to backend. Make sure FastAPI is running on port 8000.");
    } finally {
      setLoading(false);
    }
  }

  async function handleDryRun(email) {
    try {
      setSelectedEmail(email);
      setAgentTrace(null);

      const res = await api.dryRunAgent(email.id);
      setAgentTrace(res.data);
    } catch (err) {
      console.error(err);
      alert("Agent dry-run failed. Check backend terminal.");
    }
  }

  useEffect(() => {
    loadDashboard();
  }, []);

  if (loading) {
    return (
      <div className="page">
        <h1>Loading SenAI CRM Dashboard...</h1>
      </div>
    );
  }

  return (
    <div className="page">
      <header className="hero">
        <div>
          <h1>SenAI Agentic CRM Dashboard</h1>
          <p>
            AI-powered inbox for email triage, RAG retrieval,
            escalation handling, and agent reasoning.
          </p>
        </div>

        <button onClick={loadDashboard}>Refresh</button>
      </header>

      {error && <div className="error-box">{error}</div>}

      <div className="stats-grid">
        <StatCard title="Total Emails" value={stats.total} />
        <StatCard title="Pending" value={stats.pending} />
        <StatCard title="Escalated" value={stats.escalated} />
        <StatCard title="Critical" value={stats.critical} />
        <StatCard title="Spam" value={stats.spam} />
        <StatCard title="Replied" value={stats.replied} />
      </div>

      <EmailTable emails={emails} onDryRun={handleDryRun} />

      <AgentPanel selectedEmail={selectedEmail} agentTrace={agentTrace} />

      <AnalyticsPanel
        categoryData={categoryData}
        sentimentData={sentimentData}
      />
    </div>
  );
}