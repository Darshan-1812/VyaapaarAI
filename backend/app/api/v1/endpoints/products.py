"""
Product and inventory endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import List
from datetime import datetime

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.product import Product, InventoryTransaction
from pydantic import BaseModel

router = APIRouter()


class ProductCreate(BaseModel):
    name: str
    description: str | None = None
    sku: str | None = None
    price: float
    cost_price: float | None = None
    tax_rate: float = 0.0
    quantity: int = 0
    reorder_point: int = 10
    category: str | None = None
    name_hi: str | None = None
    name_mr: str | None = None


class ProductUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    price: float | None = None
    quantity: int | None = None
    reorder_point: int | None = None
    is_active: bool | None = None


class ProductResponse(BaseModel):
    id: int
    name: str
    sku: str | None
    price: float
    quantity: int
    reorder_point: int
    category: str | None
    is_active: bool
    
    class Config:
        from_attributes = True


class InventoryAdjustment(BaseModel):
    product_id: int
    quantity: int
    transaction_type: str  # purchase, sale, adjustment
    notes: str | None = None


@router.post("/", response_model=ProductResponse)
async def create_product(
    product: ProductCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new product"""
    
    db_product = Product(
        user_id=current_user.id,
        **product.model_dump()
    )
    
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    
    return db_product


@router.get("/", response_model=List[ProductResponse])
async def list_products(
    skip: int = 0,
    limit: int = 100,
    search: str | None = None,
    category: str | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all products for current user"""
    
    query = db.query(Product).filter(Product.user_id == current_user.id)
    
    if search:
        query = query.filter(
            or_(
                Product.name.ilike(f"%{search}%"),
                Product.sku.ilike(f"%{search}%")
            )
        )
    
    if category:
        query = query.filter(Product.category == category)
    
    products = query.offset(skip).limit(limit).all()
    return products


@router.get("/low-stock", response_model=List[ProductResponse])
async def get_low_stock_products(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get products with low stock"""
    
    from sqlalchemy import and_
    
    products = db.query(Product).filter(
        and_(
            Product.user_id == current_user.id,
            Product.quantity <= Product.reorder_point,
            Product.is_active == True
        )
    ).all()
    
    return products


@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get product by ID"""
    
    product = db.query(Product).filter(
        Product.id == product_id,
        Product.user_id == current_user.id
    ).first()
    
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    return product


@router.put("/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: int,
    product_update: ProductUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a product"""
    
    product = db.query(Product).filter(
        Product.id == product_id,
        Product.user_id == current_user.id
    ).first()
    
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    for field, value in product_update.model_dump(exclude_unset=True).items():
        setattr(product, field, value)
    
    db.commit()
    db.refresh(product)
    
    return product


@router.delete("/{product_id}")
async def delete_product(
    product_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a product"""
    
    product = db.query(Product).filter(
        Product.id == product_id,
        Product.user_id == current_user.id
    ).first()
    
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    db.delete(product)
    db.commit()
    
    return {"message": "Product deleted successfully"}


@router.post("/inventory/adjust")
async def adjust_inventory(
    adjustment: InventoryAdjustment,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Adjust inventory levels"""
    
    product = db.query(Product).filter(
        Product.id == adjustment.product_id,
        Product.user_id == current_user.id
    ).first()
    
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Update quantity
    if adjustment.transaction_type == "purchase":
        product.quantity += adjustment.quantity
    elif adjustment.transaction_type == "sale":
        product.quantity -= adjustment.quantity
    elif adjustment.transaction_type == "adjustment":
        product.quantity = adjustment.quantity
    
    # Record transaction
    transaction = InventoryTransaction(
        product_id=product.id,
        transaction_type=adjustment.transaction_type,
        quantity=adjustment.quantity,
        notes=adjustment.notes
    )
    
    db.add(transaction)
    db.commit()
    db.refresh(product)
    
    return {
        "message": "Inventory adjusted successfully",
        "product_id": product.id,
        "new_quantity": product.quantity
    }
