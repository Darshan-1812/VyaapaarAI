import React, { useState, useEffect } from 'react';
import Layout from '../components/Layout';
import api from '../services/api';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const Dashboard: React.FC = () => {
  const [metrics, setMetrics] = useState<any>(null);
  const [salesTrend, setSalesTrend] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [voiceQuery, setVoiceQuery] = useState('');
  const [voiceAnswer, setVoiceAnswer] = useState('');

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    try {
      const [metricsData, trendData] = await Promise.all([
        api.getDashboardMetrics(),
        api.getSalesTrend(7)
      ]);

      setMetrics(metricsData);
      setSalesTrend(trendData.trend || []);
    } catch (error) {
      console.error('Failed to load dashboard:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleVoiceQuery = async () => {
    if (!voiceQuery.trim()) return;

    try {
      const response = await api.request('/dashboard/text-query', {
        method: 'POST',
        body: JSON.stringify({
          query: voiceQuery,
          language: 'hi'
        })
      });

      setVoiceAnswer(response.answer);
    } catch (error) {
      console.error('Voice query failed:', error);
      setVoiceAnswer('क्षमा करें, क्वेरी प्रोसेस करने में समस्या हुई।');
    }
  };

  if (loading) {
    return (
      <Layout>
        <div className="loading">Loading dashboard...</div>
      </Layout>
    );
  }

  return (
    <Layout>
      <div className="page-header">
        <h1>Dashboard</h1>
        <p>Welcome to your business overview</p>
      </div>

      {/* Stats Grid */}
      <div className="stats-grid">
        <div className="stat-card">
          <h4>Today's Sales</h4>
          <div className="value">₹{metrics?.total_sales_today?.toFixed(2) || '0.00'}</div>
          <div className={`change ${metrics?.sales_growth >= 0 ? '' : 'negative'}`}>
            {metrics?.sales_growth >= 0 ? '+' : ''}{metrics?.sales_growth?.toFixed(1)}% from yesterday
          </div>
        </div>

        <div className="stat-card">
          <h4>Today's Orders</h4>
          <div className="value">{metrics?.total_orders_today || 0}</div>
        </div>

        <div className="stat-card">
          <h4>Today's Profit</h4>
          <div className="value">₹{metrics?.total_profit_today?.toFixed(2) || '0.00'}</div>
        </div>

        <div className="stat-card">
          <h4>Low Stock Items</h4>
          <div className="value">{metrics?.low_stock_count || 0}</div>
          {metrics?.low_stock_count > 0 && (
            <div className="change negative">Needs attention</div>
          )}
        </div>
      </div>

      {/* Sales Trend Chart */}
      <div className="card">
        <h3>Sales Trend (Last 7 Days)</h3>
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={salesTrend}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="date" />
            <YAxis />
            <Tooltip />
            <Legend />
            <Line type="monotone" dataKey="total_sales" stroke="#3498db" name="Sales (₹)" />
            <Line type="monotone" dataKey="order_count" stroke="#27ae60" name="Orders" />
          </LineChart>
        </ResponsiveContainer>
      </div>

      {/* Voice Query */}
      <div className="card">
        <h3>🎤 Voice Query (Hindi)</h3>
        <p style={{ marginBottom: '15px', color: '#7f8c8d' }}>
          Ask questions like: "आज की बिक्री कितनी है?" or "कल की बिक्री कितनी थी?"
        </p>
        <div style={{ display: 'flex', gap: '10px', marginBottom: '15px' }}>
          <input
            type="text"
            value={voiceQuery}
            onChange={(e) => setVoiceQuery(e.target.value)}
            placeholder="अपना सवाल यहाँ लिखें..."
            style={{ flex: 1, padding: '10px', borderRadius: '5px', border: '1px solid #ddd' }}
          />
          <button className="btn btn-primary" onClick={handleVoiceQuery}>
            Ask
          </button>
        </div>
        {voiceAnswer && (
          <div className="alert alert-info">
            <strong>Answer:</strong> {voiceAnswer}
          </div>
        )}
      </div>
    </Layout>
  );
};

export default Dashboard;
