"""
Models package initialization
"""
from app.models.user import User, UserRole
from app.models.product import Product, InventoryTransaction
from app.models.invoice import Invoice, InvoiceItem, InvoiceStatus
from app.models.customer import Customer, CustomerInteraction
from app.models.marketing import MarketingCampaign, SocialMediaPost, CampaignType, CampaignStatus
from app.models.analytics import DailySummary, SalesForecast, BusinessMetrics

__all__ = [
    "User",
    "UserRole",
    "Product",
    "InventoryTransaction",
    "Invoice",
    "InvoiceItem",
    "InvoiceStatus",
    "Customer",
    "CustomerInteraction",
    "MarketingCampaign",
    "SocialMediaPost",
    "CampaignType",
    "CampaignStatus",
    "DailySummary",
    "SalesForecast",
    "BusinessMetrics",
]
