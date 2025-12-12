"""
Customer model
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Float
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.core.database import Base


class Customer(Base):
    __tablename__ = "customers"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    name = Column(String, nullable=False, index=True)
    email = Column(String, nullable=True)
    phone = Column(String, nullable=True, index=True)
    
    # Address
    address = Column(Text, nullable=True)
    city = Column(String, nullable=True)
    state = Column(String, nullable=True)
    pincode = Column(String, nullable=True)
    
    # Business info
    company_name = Column(String, nullable=True)
    gst_number = Column(String, nullable=True)
    
    # Marketing preferences
    marketing_consent = Column(Boolean, default=False)
    whatsapp_consent = Column(Boolean, default=False)
    sms_consent = Column(Boolean, default=False)
    email_consent = Column(Boolean, default=False)
    
    # Customer analytics
    total_purchases = Column(Float, default=0.0)
    total_orders = Column(Integer, default=0)
    last_purchase_date = Column(DateTime(timezone=True), nullable=True)
    
    # Status
    is_active = Column(Boolean, default=True)
    
    # Language preference
    language_preference = Column(String, default="en")
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="customers")
    invoices = relationship("Invoice", back_populates="customer")


class CustomerInteraction(Base):
    __tablename__ = "customer_interactions"
    
    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    
    interaction_type = Column(String, nullable=False)  # chatbot, call, email, sms, whatsapp
    message = Column(Text, nullable=True)
    sentiment = Column(String, nullable=True)  # positive, negative, neutral
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
