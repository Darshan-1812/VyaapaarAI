import React from 'react';
import { Link, useLocation } from 'react-router-dom';

interface LayoutProps {
  children: React.ReactNode;
}

const Layout: React.FC<LayoutProps> = ({ children }) => {
  const location = useLocation();

  const handleLogout = () => {
    localStorage.removeItem('token');
    window.location.href = '/login';
  };

  const menuItems = [
    { path: '/dashboard', label: 'Dashboard', icon: '📊' },
    { path: '/products', label: 'Products', icon: '📦' },
    { path: '/invoices', label: 'Invoices', icon: '🧾' },
    { path: '/customers', label: 'Customers', icon: '👥' },
    { path: '/analytics', label: 'Analytics', icon: '📈' },
    { path: '/marketing', label: 'Marketing', icon: '📢' },
    { path: '/chatbot', label: 'Chatbot', icon: '🤖' },
    { path: '/ocr', label: 'OCR Scanner', icon: '📸' },
  ];

  return (
    <div className="layout">
      <div className="sidebar">
        <h2>🏪 Business Platform</h2>
        
        <nav>
          <ul>
            {menuItems.map((item) => (
              <li key={item.path}>
                <Link
                  to={item.path}
                  className={location.pathname === item.path ? 'active' : ''}
                >
                  <span>{item.icon}</span> {item.label}
                </Link>
              </li>
            ))}
          </ul>
        </nav>

        <div style={{ marginTop: 'auto', paddingTop: '30px' }}>
          <button onClick={handleLogout} className="btn btn-danger" style={{width: '100%'}}>
            Logout
          </button>
        </div>
      </div>

      <div className="main-content">
        {children}
      </div>
    </div>
  );
};

export default Layout;
