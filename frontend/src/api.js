import axios from "axios";

const API_BASE = "http://127.0.0.1:8000";

export const api = {
  getStats: () => axios.get(`${API_BASE}/dashboard/stats`),

  getEmails: () => axios.get(`${API_BASE}/dashboard/emails`),

  getThread: (email) =>
    axios.get(`${API_BASE}/threads/${encodeURIComponent(email)}`),

  getSentimentTrend: () =>
    axios.get(`${API_BASE}/analytics/sentiment-trend`),

  getCategoryBreakdown: () =>
    axios.get(`${API_BASE}/analytics/category-breakdown`),

  dryRunAgent: (emailId) =>
    axios.post(`${API_BASE}/agent/dry-run/${emailId}`),

  ragSearch: (query) =>
    axios.get(`${API_BASE}/rag/search?q=${encodeURIComponent(query)}`)
};