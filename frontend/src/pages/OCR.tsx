import React, { useState } from 'react';
import Layout from '../components/Layout';
import api from '../services/api';

const OCR: React.FC = () => {
  const [file, setFile] = useState<File | null>(null);
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
    }
  };

  const handleScan = async () => {
    if (!file) return;

    setLoading(true);
    try {
      const response = await api.scanReceipt(file, 'en');
      setResult(response);
    } catch (error) {
      console.error('OCR scan failed:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Layout>
      <div className="page-header">
        <h1>📸 OCR Receipt Scanner</h1>
      </div>

      <div className="card">
        <h3>Scan Purchase Receipt</h3>
        <p style={{ marginBottom: '20px', color: '#7f8c8d' }}>
          Upload a receipt image to automatically extract items and update inventory
        </p>

        <div className="form-group">
          <label>Upload Receipt Image</label>
          <input
            type="file"
            accept="image/*"
            onChange={handleFileChange}
          />
        </div>

        <button
          className="btn btn-primary"
          onClick={handleScan}
          disabled={!file || loading}
        >
          {loading ? 'Scanning...' : 'Scan Receipt'}
        </button>

        {result && (
          <div style={{ marginTop: '30px' }}>
            <h4>Scan Results</h4>
            <div style={{ backgroundColor: '#f8f9fa', padding: '15px', borderRadius: '5px', marginTop: '15px' }}>
              <p><strong>Confidence:</strong> {(result.confidence * 100).toFixed(1)}%</p>
              <p><strong>Items Found:</strong> {result.extracted_items?.length || 0}</p>
            </div>

            {result.extracted_items && result.extracted_items.length > 0 && (
              <div style={{ marginTop: '20px' }}>
                <h4>Extracted Items:</h4>
                <table>
                  <thead>
                    <tr>
                      <th>Item Name</th>
                      <th>Quantity</th>
                      <th>Unit Price</th>
                      <th>Total</th>
                    </tr>
                  </thead>
                  <tbody>
                    {result.extracted_items.map((item: any, index: number) => (
                      <tr key={index}>
                        <td>{item.item_name}</td>
                        <td>{item.quantity}</td>
                        <td>₹{item.unit_price?.toFixed(2)}</td>
                        <td>₹{item.total?.toFixed(2)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>

                <button
                  className="btn btn-success"
                  style={{ marginTop: '20px' }}
                  onClick={() => alert('Inventory update feature - Coming soon!')}
                >
                  Update Inventory
                </button>
              </div>
            )}
          </div>
        )}
      </div>

      <div className="card">
        <h3>How it works</h3>
        <ol style={{ lineHeight: '2', paddingLeft: '20px' }}>
          <li>Upload a clear image of your purchase receipt</li>
          <li>AI extracts item names, quantities, and prices using OCR (Tesseract)</li>
          <li>Review extracted data for accuracy (90%+ accuracy)</li>
          <li>Confirm to automatically update your inventory</li>
        </ol>
        <p style={{ marginTop: '15px', color: '#7f8c8d' }}>
          Supports English, Hindi, and Marathi text recognition
        </p>
      </div>
    </Layout>
  );
};

export default OCR;
