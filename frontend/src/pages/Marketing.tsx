import React, { useState } from 'react';
import Layout from '../components/Layout';
import api from '../services/api';

const Marketing: React.FC = () => {
  const [postPrompt, setPostPrompt] = useState('');
  const [generatedPost, setGeneratedPost] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const handleGeneratePost = async () => {
    if (!postPrompt.trim()) return;
    
    setLoading(true);
    try {
      const response = await api.generateSocialMediaPost({
        platform: 'facebook',
        prompt: postPrompt,
        language: 'en'
      });
      setGeneratedPost(response);
    } catch (error) {
      console.error('Failed to generate post:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Layout>
      <div className="page-header">
        <h1>Smart Marketing</h1>
      </div>

      <div className="card">
        <h3>📱 Social Media Post Generator</h3>
        <p style={{ marginBottom: '15px', color: '#7f8c8d' }}>
          Use AI to generate engaging social media posts with hashtags
        </p>
        
        <div className="form-group">
          <label>Describe your post</label>
          <input
            type="text"
            value={postPrompt}
            onChange={(e) => setPostPrompt(e.target.value)}
            placeholder="e.g., New product launch - organic honey"
          />
        </div>

        <button 
          className="btn btn-primary" 
          onClick={handleGeneratePost}
          disabled={loading}
        >
          {loading ? 'Generating...' : 'Generate Post'}
        </button>

        {generatedPost && (
          <div style={{ marginTop: '20px', padding: '15px', backgroundColor: '#f8f9fa', borderRadius: '5px' }}>
            <h4>Generated Post:</h4>
            <p style={{ marginTop: '10px' }}>{generatedPost.caption}</p>
            <p style={{ color: '#3498db', marginTop: '10px' }}>{generatedPost.hashtags}</p>
          </div>
        )}
      </div>

      <div className="card">
        <h3>💬 WhatsApp Campaigns</h3>
        <p>Send personalized promotional messages to your customers via WhatsApp</p>
        <button className="btn btn-success">Create Campaign</button>
      </div>

      <div className="card">
        <h3>📧 Email Marketing</h3>
        <p>Design and send email campaigns with predefined templates</p>
        <button className="btn btn-success">Create Email Campaign</button>
      </div>

      <div className="card">
        <h3>📊 SMS Marketing</h3>
        <p>Send SMS offers to targeted customer segments</p>
        <button className="btn btn-success">Send SMS Campaign</button>
      </div>
    </Layout>
  );
};

export default Marketing;
