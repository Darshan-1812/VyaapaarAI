"""
Product model for inventory management
"""
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.core.database import Base


class Product(Base):
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    name = Column(String, nullable=False, index=True)
    description = Column(Text, nullable=True)
    sku = Column(String, unique=True, index=True, nullable=True)
    barcode = Column(String, nullable=True)
    
    # Pricing
    price = Column(Float, nullable=False)
    cost_price = Column(Float, nullable=True)
    tax_rate = Column(Float, default=0.0)  # GST or other tax
    
    # Inventory
    quantity = Column(Integer, default=0)
    reorder_point = Column(Integer, default=10)  # Low stock threshold
    unit = Column(String, default="piece")  # piece, kg, liter, etc.
    
    # Category
    category = Column(String, nullable=True, index=True)
    
    # Status
    is_active = Column(Boolean, default=True)
    
    # Multi-language support
    name_hi = Column(String, nullable=True)  # Hindi name
    name_mr = Column(String, nullable=True)  # Marathi name
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", back_populates="products")
    invoice_items = relationship("InvoiceItem", back_populates="product")


class InventoryTransaction(Base):
    __tablename__ = "inventory_transactions"
    
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    
    transaction_type = Column(String, nullable=False)  # purchase, sale, adjustment
    quantity = Column(Integer, nullable=False)
    notes = Column(Text, nullable=True)
    
    # OCR tracking
    receipt_image_url = Column(String, nullable=True)
    ocr_confidence = Column(Float, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
