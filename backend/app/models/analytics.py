"""
Analytics and reporting models
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Date
from sqlalchemy.sql import func

from app.core.database import Base


class DailySummary(Base):
    __tablename__ = "daily_summaries"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    summary_date = Column(Date, nullable=False, index=True)
    
    # Sales metrics
    total_sales = Column(Float, default=0.0)
    total_orders = Column(Integer, default=0)
    total_items_sold = Column(Integer, default=0)
    
    # Financial metrics
    total_revenue = Column(Float, default=0.0)
    total_expenses = Column(Float, default=0.0)
    total_profit = Column(Float, default=0.0)
    total_tax = Column(Float, default=0.0)
    
    # Customer metrics
    new_customers = Column(Integer, default=0)
    returning_customers = Column(Integer, default=0)
    
    # Top performers
    top_product_id = Column(Integer, nullable=True)
    top_product_sales = Column(Float, default=0.0)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class SalesForecast(Base):
    __tablename__ = "sales_forecasts"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=True)
    
    forecast_date = Column(Date, nullable=False)
    forecast_type = Column(String, default="daily")  # daily, weekly, monthly
    
    predicted_sales = Column(Float, nullable=False)
    confidence_lower = Column(Float, nullable=True)
    confidence_upper = Column(Float, nullable=True)
    
    model_version = Column(String, nullable=True)
    accuracy_score = Column(Float, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class BusinessMetrics(Base):
    __tablename__ = "business_metrics"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    metric_name = Column(String, nullable=False)
    metric_value = Column(Float, nullable=False)
    metric_date = Column(Date, nullable=False)
    
    # Context
    category = Column(String, nullable=True)  # sales, inventory, customer, marketing
    metadata = Column(Text, nullable=True)  # JSON string for additional data
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
