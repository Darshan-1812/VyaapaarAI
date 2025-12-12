import React from 'react';
import Layout from '../components/Layout';

const Customers: React.FC = () => {
  return (
    <Layout>
      <div className="page-header">
        <h1>Customers</h1>
        <button className="btn btn-primary">Add Customer</button>
      </div>
      <div className="card">
        <h3>Customer Database</h3>
        <p>Manage customer information, purchase history, and marketing preferences</p>
      </div>
    </Layout>
  );
};

export default Customers;
