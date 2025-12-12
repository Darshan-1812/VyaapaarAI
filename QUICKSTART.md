# Quick Start Guide

## Prerequisites

Make sure you have installed:
- Python 3.11+
- Node.js 18+
- PostgreSQL 14+
- Docker (optional but recommended)

## Setup Instructions

### 1. Clone and Setup

```bash
cd e:\PROJECT_3rd\ai
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
copy .env.example .env

# Edit .env and add your API keys:
# - OPENAI_API_KEY
# - GOOGLE_CLOUD_API_KEY
# - TWILIO credentials
# - SENDGRID_API_KEY
```

### 3. Database Setup

```bash
# Make sure PostgreSQL is running
# Create database
createdb business_mgmt

# Run migrations (if using Alembic)
alembic upgrade head
```

### 4. Start Backend

```bash
cd backend
python -m uvicorn app.main:app --reload
```

Backend will be available at: http://localhost:8000
API docs at: http://localhost:8000/docs

### 5. Frontend Setup

```bash
# Open new terminal
cd frontend

# Install dependencies
npm install

# Create .env file
copy .env.example .env

# Start frontend
npm start
```

Frontend will be available at: http://localhost:3000

### 6. Using Docker (Alternative)

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## Default Login

After registration, you can login with your credentials.

## Features to Test

1. **Dashboard**: View business metrics and ask voice queries in Hindi
2. **Products**: Add products and manage inventory
3. **OCR Scanner**: Upload receipt images to extract data
4. **Chatbot**: Test multi-language customer support
5. **Marketing**: Generate social media posts with AI
6. **Analytics**: View sales forecasts and trends

## API Endpoints

Full API documentation available at: http://localhost:8000/docs

Key endpoints:
- POST /api/v1/auth/register - Register new user
- POST /api/v1/auth/login - Login
- GET /api/v1/dashboard/metrics - Dashboard data
- POST /api/v1/ocr/scan-receipt - Scan receipts
- POST /api/v1/chatbot/chat - Chat with AI
- POST /api/v1/marketing/campaigns - Create campaign

## Configuration

### Backend (.env)
```
DATABASE_URL=postgresql://user:pass@localhost:5432/business_mgmt
MONGODB_URL=mongodb://localhost:27017
SECRET_KEY=your-secret-key
OPENAI_API_KEY=your-openai-key
GOOGLE_CLOUD_API_KEY=your-google-key
TWILIO_ACCOUNT_SID=your-sid
TWILIO_AUTH_TOKEN=your-token
SENDGRID_API_KEY=your-sendgrid-key
```

### Frontend (.env)
```
REACT_APP_API_URL=http://localhost:8000/api/v1
```

## Troubleshooting

### Backend won't start
- Check if PostgreSQL is running
- Verify database connection in .env
- Install all Python dependencies

### Frontend won't compile
- Delete node_modules and run `npm install` again
- Check Node.js version (should be 18+)

### OCR not working
- Install Tesseract OCR: https://github.com/tesseract-ocr/tesseract
- Add Tesseract to system PATH

### API keys missing
- Get OpenAI API key from: https://platform.openai.com/
- Get Twilio credentials from: https://www.twilio.com/
- Get SendGrid API key from: https://sendgrid.com/

## Next Steps

1. Configure your API keys in backend/.env
2. Customize business settings
3. Add your products
4. Test invoice generation
5. Configure chatbot for your business
6. Start marketing campaigns

## Support

For issues or questions, check:
- API Documentation: http://localhost:8000/docs
- Project README: README.md
