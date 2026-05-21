import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  LineChart,
  Line,
  CartesianGrid,
  ResponsiveContainer
} from "recharts";

export default function AnalyticsPanel({ categoryData, sentimentData }) {
  return (
    <div className="analytics-grid">
      <div className="card">
        <h2>Category Breakdown</h2>

        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={categoryData}>
            <XAxis dataKey="category" />
            <YAxis />
            <Tooltip />
            <Bar dataKey="count" />
          </BarChart>
        </ResponsiveContainer>
      </div>

      <div className="card">
        <h2>Sentiment Trend</h2>

        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={sentimentData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="timestamp" hide />
            <YAxis />
            <Tooltip />
            <Line type="monotone" dataKey="sentiment_score" />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}