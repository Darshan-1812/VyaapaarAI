"""
User model
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum

from app.core.database import Base


class UserRole(str, enum.Enum):
    ADMIN = "admin"
    SHOPKEEPER = "shopkeeper"
    STAFF = "staff"


class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=False)
    phone = Column(String, nullable=True)
    role = Column(Enum(UserRole), default=UserRole.SHOPKEEPER)
    language_preference = Column(String, default="en")  # en, hi, mr
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    business_name = Column(String, nullable=True)
    business_address = Column(String, nullable=True)
    gst_number = Column(String, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    invoices = relationship("Invoice", back_populates="user")
    products = relationship("Product", back_populates="user")
    customers = relationship("Customer", back_populates="user")
