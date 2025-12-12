# AI-Powered Business Management Platform

## Overview
A comprehensive AI-driven software solution for small businesses and shopkeepers, featuring task automation, AI chatbot, smart marketing, predictive analytics, and voice-enabled dashboard.

## Features
- 🤖 **Task Automation**: Multi-language invoice generation, OCR-based inventory tracking, daily accounting summaries
- 💬 **AI Chatbot**: Multi-lingual customer support, order placement, intelligent upselling
- 📱 **Smart Marketing**: Social media post generation, SMS/WhatsApp campaigns, email marketing
- 📊 **Predictive Analytics**: Sales forecasting, low-stock alerts, peak hours analysis
- 🎯 **AI Dashboard**: Real-time metrics visualization, voice commands in Hindi
- 🌐 **Multi-language Support**: English, Hindi, and Marathi

## Tech Stack
- **Backend**: Python 3.11+ with FastAPI
- **Frontend**: React 18+ with TypeScript
- **Database**: PostgreSQL (primary), MongoDB (logs)
- **AI/ML**: OpenAI GPT-4, Google Vision API (OCR), Whisper (Speech-to-Text)
- **Messaging**: Twilio (SMS/WhatsApp), SendGrid (Email)
- **Deployment**: Docker, AWS/Google Cloud

## Project Structure
```
ai/
├── backend/                 # FastAPI backend application
│   ├── app/
│   │   ├── api/            # API routes
│   │   ├── core/           # Core configuration
│   │   ├── models/         # Database models
│   │   ├── services/       # Business logic services
│   │   └── utils/          # Utility functions
│   ├── tests/              # Backend tests
│   └── requirements.txt
├── frontend/               # React frontend application
│   ├── src/
│   │   ├── components/    # React components
│   │   ├── services/      # API services
│   │   ├── pages/         # Page components
│   │   └── utils/         # Utilities
│   └── package.json
├── ml-services/           # AI/ML microservices
│   ├── ocr-service/       # OCR processing
│   ├── chatbot-service/   # AI chatbot
│   ├── analytics-service/ # Predictive analytics
│   └── voice-service/     # Voice processing
├── docs/                  # Documentation
├── docker/               # Docker configuration
└── scripts/              # Utility scripts
```

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL 14+
- Docker & Docker Compose

### Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

### Frontend Setup
```bash
cd frontend
npm install
npm start
```

### Docker Setup
```bash
docker-compose up -d
```

## Configuration
Create `.env` files in backend and frontend directories:

**backend/.env:**
```
DATABASE_URL=postgresql://user:pass@localhost:5432/business_mgmt
MONGODB_URL=mongodb://localhost:27017
SECRET_KEY=your-secret-key
OPENAI_API_KEY=your-openai-key
GOOGLE_CLOUD_API_KEY=your-google-key
TWILIO_ACCOUNT_SID=your-twilio-sid
TWILIO_AUTH_TOKEN=your-twilio-token
SENDGRID_API_KEY=your-sendgrid-key
```

## API Documentation
Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Contributing
See [CONTRIBUTING.md](docs/CONTRIBUTING.md)

## License
MIT License - see [LICENSE](LICENSE)

## Support
For issues and questions, please open a GitHub issue.
