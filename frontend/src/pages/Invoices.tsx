import React from 'react';
import Layout from '../components/Layout';

const Invoices: React.FC = () => {
  return (
    <Layout>
      <div className="page-header">
        <h1>Invoices</h1>
        <button className="btn btn-primary">Create Invoice</button>
      </div>
      <div className="card">
        <h3>Recent Invoices</h3>
        <p>Invoice management functionality - Create multi-language invoices with automatic tax calculation</p>
      </div>
    </Layout>
  );
};

export default Invoices;
