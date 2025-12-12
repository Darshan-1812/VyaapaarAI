import React, { useState } from 'react';
import Layout from '../components/Layout';
import api from '../services/api';

const Chatbot: React.FC = () => {
  const [messages, setMessages] = useState<any[]>([
    {
      role: 'bot',
      content: 'Hello! I\'m your AI assistant. How can I help you today?',
      content_hi: 'नमस्ते! मैं आपका AI सहायक हूँ। आज मैं आपकी कैसे मदद कर सकता हूँ?'
    }
  ]);
  const [input, setInput] = useState('');
  const [language, setLanguage] = useState('en');
  const [loading, setLoading] = useState(false);

  const handleSend = async () => {
    if (!input.trim()) return;

    const userMessage = {
      role: 'user',
      content: input
    };

    setMessages([...messages, userMessage]);
    setInput('');
    setLoading(true);

    try {
      const response = await api.sendChatMessage(input, language);
      
      const botMessage = {
        role: 'bot',
        content: response.response,
        suggested_products: response.suggested_products
      };

      setMessages((prev) => [...prev, botMessage]);
    } catch (error) {
      console.error('Chat failed:', error);
      setMessages((prev) => [...prev, {
        role: 'bot',
        content: 'Sorry, I encountered an error. Please try again.'
      }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Layout>
      <div className="page-header">
        <h1>🤖 AI Chatbot</h1>
        <select 
          value={language}
          onChange={(e) => setLanguage(e.target.value)}
          style={{ padding: '8px', borderRadius: '5px', border: '1px solid #ddd' }}
        >
          <option value="en">English</option>
          <option value="hi">हिन्दी</option>
          <option value="mr">मराठी</option>
        </select>
      </div>

      <div className="card">
        <h3>Customer Support Chatbot</h3>
        <p style={{ marginBottom: '20px', color: '#7f8c8d' }}>
          AI-powered chatbot for customer queries, order taking, and product recommendations
        </p>

        <div style={{
          backgroundColor: '#f8f9fa',
          borderRadius: '8px',
          padding: '20px',
          height: '400px',
          overflowY: 'auto',
          marginBottom: '20px'
        }}>
          {messages.map((msg, index) => (
            <div
              key={index}
              style={{
                marginBottom: '15px',
                textAlign: msg.role === 'user' ? 'right' : 'left'
              }}
            >
              <div
                style={{
                  display: 'inline-block',
                  padding: '10px 15px',
                  borderRadius: '10px',
                  backgroundColor: msg.role === 'user' ? '#3498db' : '#ecf0f1',
                  color: msg.role === 'user' ? 'white' : '#2c3e50',
                  maxWidth: '70%'
                }}
              >
                {language === 'hi' && msg.content_hi ? msg.content_hi : msg.content}
                
                {msg.suggested_products && msg.suggested_products.length > 0 && (
                  <div style={{ marginTop: '10px', paddingTop: '10px', borderTop: '1px solid #ddd' }}>
                    <strong>Recommended products:</strong>
                    {msg.suggested_products.map((product: any) => (
                      <div key={product.id} style={{ marginTop: '5px' }}>
                        • {product.name} - ₹{product.price}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          ))}

          {loading && (
            <div style={{ textAlign: 'left' }}>
              <div style={{
                display: 'inline-block',
                padding: '10px 15px',
                borderRadius: '10px',
                backgroundColor: '#ecf0f1',
                color: '#7f8c8d'
              }}>
                Typing...
              </div>
            </div>
          )}
        </div>

        <div style={{ display: 'flex', gap: '10px' }}>
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && handleSend()}
            placeholder={language === 'hi' ? 'अपना संदेश यहाँ लिखें...' : 'Type your message...'}
            style={{
              flex: 1,
              padding: '12px',
              borderRadius: '5px',
              border: '1px solid #ddd'
            }}
          />
          <button
            className="btn btn-primary"
            onClick={handleSend}
            disabled={loading || !input.trim()}
          >
            Send
          </button>
        </div>
      </div>

      <div className="card">
        <h3>Features</h3>
        <ul style={{ lineHeight: '2', paddingLeft: '20px' }}>
          <li>✅ Multi-lingual support (English, Hindi, Marathi)</li>
          <li>✅ Answer product queries</li>
          <li>✅ Take customer orders</li>
          <li>✅ Intelligent upselling and cross-selling</li>
          <li>✅ 24/7 availability</li>
          <li>✅ Learns from customer interactions</li>
        </ul>
      </div>
    </Layout>
  );
};

export default Chatbot;
