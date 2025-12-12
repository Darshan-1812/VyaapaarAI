"""
API v1 router
"""
from fastapi import APIRouter

from app.api.v1.endpoints import auth, users, products, invoices, customers, marketing, analytics, chatbot, ocr, dashboard

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(users.router, prefix="/users", tags=["Users"])
api_router.include_router(products.router, prefix="/products", tags=["Products & Inventory"])
api_router.include_router(invoices.router, prefix="/invoices", tags=["Invoices"])
api_router.include_router(customers.router, prefix="/customers", tags=["Customers"])
api_router.include_router(marketing.router, prefix="/marketing", tags=["Marketing"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["Analytics"])
api_router.include_router(chatbot.router, prefix="/chatbot", tags=["AI Chatbot"])
api_router.include_router(ocr.router, prefix="/ocr", tags=["OCR"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["Dashboard"])
