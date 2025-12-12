/**
 * API Service for backend communication
 */

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1';

interface LoginData {
  username: string;
  password: string;
}

interface RegisterData {
  email: string;
  username: string;
  password: string;
  full_name: string;
  business_name?: string;
  language_preference?: string;
}

class ApiService {
  private token: string | null = null;

  constructor() {
    this.token = localStorage.getItem('token');
  }

  setToken(token: string) {
    this.token = token;
    localStorage.setItem('token', token);
  }

  clearToken() {
    this.token = null;
    localStorage.removeItem('token');
  }

  getHeaders(): HeadersInit {
    const headers: HeadersInit = {
      'Content-Type': 'application/json',
    };

    if (this.token) {
      headers['Authorization'] = `Bearer ${this.token}`;
    }

    return headers;
  }

  async request(endpoint: string, options: RequestInit = {}) {
    const url = `${API_URL}${endpoint}`;
    const headers = this.getHeaders();

    const response = await fetch(url, {
      ...options,
      headers: {
        ...headers,
        ...options.headers,
      },
    });

    if (response.status === 401) {
      this.clearToken();
      window.location.href = '/login';
      throw new Error('Unauthorized');
    }

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Request failed');
    }

    return response.json();
  }

  // Auth
  async login(data: LoginData) {
    const formData = new URLSearchParams();
    formData.append('username', data.username);
    formData.append('password', data.password);

    const response = await fetch(`${API_URL}/auth/login`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
      body: formData,
    });

    if (!response.ok) {
      throw new Error('Login failed');
    }

    const result = await response.json();
    this.setToken(result.access_token);
    return result;
  }

  async register(data: RegisterData) {
    return this.request('/auth/register', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async getCurrentUser() {
    return this.request('/users/me');
  }

  // Products
  async getProducts(params?: { search?: string; category?: string }) {
    const query = new URLSearchParams(params as any).toString();
    return this.request(`/products${query ? '?' + query : ''}`);
  }

  async createProduct(data: any) {
    return this.request('/products', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async updateProduct(id: number, data: any) {
    return this.request(`/products/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  }

  async getLowStockProducts() {
    return this.request('/products/low-stock');
  }

  // Invoices
  async getInvoices(params?: { status?: string }) {
    const query = new URLSearchParams(params as any).toString();
    return this.request(`/invoices${query ? '?' + query : ''}`);
  }

  async createInvoice(data: any) {
    return this.request('/invoices', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async getInvoice(id: number) {
    return this.request(`/invoices/${id}`);
  }

  // Customers
  async getCustomers(params?: { search?: string }) {
    const query = new URLSearchParams(params as any).toString();
    return this.request(`/customers${query ? '?' + query : ''}`);
  }

  async createCustomer(data: any) {
    return this.request('/customers', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async getTopCustomers(limit: number = 10) {
    return this.request(`/customers/top?limit=${limit}`);
  }

  // Analytics
  async getDashboardMetrics() {
    return this.request('/dashboard/metrics');
  }

  async getDailySummary(date?: string) {
    return this.request(`/analytics/daily-summary${date ? '?summary_date=' + date : ''}`);
  }

  async getSalesForecast(days: number = 30) {
    return this.request(`/analytics/forecast?days=${days}`);
  }

  async getTopProducts(days: number = 30) {
    return this.request(`/analytics/top-products?days=${days}`);
  }

  async getSalesTrend(days: number = 7) {
    return this.request(`/dashboard/sales-trend?days=${days}`);
  }

  // OCR
  async scanReceipt(file: File, language: string = 'en') {
    const formData = new FormData();
    formData.append('file', file);

    const response = await fetch(`${API_URL}/ocr/scan-receipt?language=${language}`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${this.token}`,
      },
      body: formData,
    });

    if (!response.ok) {
      throw new Error('OCR scan failed');
    }

    return response.json();
  }

  // Chatbot
  async sendChatMessage(message: string, language: string = 'en', customerId?: number) {
    return this.request('/chatbot/chat', {
      method: 'POST',
      body: JSON.stringify({
        message,
        language,
        customer_id: customerId,
      }),
    });
  }

  // Marketing
  async createCampaign(data: any) {
    return this.request('/marketing/campaigns', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async getCampaigns() {
    return this.request('/marketing/campaigns');
  }

  async generateSocialMediaPost(data: any) {
    return this.request('/marketing/social-media/generate', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }
}

export const api = new ApiService();
export default api;
