import React from 'react';
import Layout from '../components/Layout';

const Analytics: React.FC = () => {
  return (
    <Layout>
      <div className="page-header">
        <h1>Analytics & Forecasting</h1>
      </div>
      <div className="card">
        <h3>📈 Sales Forecast</h3>
        <p>AI-powered sales predictions for the next 30 days using Prophet ML model</p>
      </div>
      <div className="card">
        <h3>🏆 Top Products</h3>
        <p>Best-selling products and revenue analysis</p>
      </div>
      <div className="card">
        <h3>⏰ Peak Hours</h3>
        <p>Identify your busiest sales hours to optimize operations</p>
      </div>
      <div className="card">
        <h3>⚠️ Low Stock Alerts</h3>
        <p>Products that need reordering</p>
      </div>
    </Layout>
  );
};

export default Analytics;
