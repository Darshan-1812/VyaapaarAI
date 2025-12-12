"""
Invoice generation and management endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, date

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.invoice import Invoice, InvoiceItem, InvoiceStatus
from app.models.product import Product
from app.models.customer import Customer
from pydantic import BaseModel

router = APIRouter()


class InvoiceItemCreate(BaseModel):
    product_id: int
    quantity: float
    discount: float = 0.0


class InvoiceCreate(BaseModel):
    customer_id: int | None = None
    items: List[InvoiceItemCreate]
    payment_method: str | None = None
    notes: str | None = None
    language: str = "en"


class InvoiceItemResponse(BaseModel):
    id: int
    product_name: str
    quantity: float
    unit_price: float
    tax_rate: float
    discount: float
    total: float
    
    class Config:
        from_attributes = True


class InvoiceResponse(BaseModel):
    id: int
    invoice_number: str
    invoice_date: datetime
    subtotal: float
    tax_amount: float
    discount: float
    total_amount: float
    status: str
    payment_method: str | None
    language: str
    items: List[InvoiceItemResponse]
    
    class Config:
        from_attributes = True


@router.post("/", response_model=InvoiceResponse)
async def create_invoice(
    invoice_data: InvoiceCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new invoice"""
    
    # Generate invoice number
    today = date.today()
    count = db.query(Invoice).filter(
        Invoice.user_id == current_user.id
    ).count()
    invoice_number = f"INV-{today.strftime('%Y%m%d')}-{count + 1:04d}"
    
    # Create invoice
    db_invoice = Invoice(
        user_id=current_user.id,
        customer_id=invoice_data.customer_id,
        invoice_number=invoice_number,
        payment_method=invoice_data.payment_method,
        notes=invoice_data.notes,
        language=invoice_data.language,
        status=InvoiceStatus.DRAFT
    )
    
    db.add(db_invoice)
    db.flush()
    
    # Calculate totals
    subtotal = 0.0
    tax_amount = 0.0
    total_discount = 0.0
    
    # Add items
    for item_data in invoice_data.items:
        product = db.query(Product).filter(
            Product.id == item_data.product_id,
            Product.user_id == current_user.id
        ).first()
        
        if not product:
            raise HTTPException(status_code=404, detail=f"Product {item_data.product_id} not found")
        
        item_subtotal = product.price * item_data.quantity
        item_discount = item_data.discount
        item_tax = (item_subtotal - item_discount) * (product.tax_rate / 100)
        item_total = item_subtotal - item_discount + item_tax
        
        invoice_item = InvoiceItem(
            invoice_id=db_invoice.id,
            product_id=product.id,
            product_name=product.name,
            quantity=item_data.quantity,
            unit_price=product.price,
            tax_rate=product.tax_rate,
            discount=item_discount,
            total=item_total
        )
        
        db.add(invoice_item)
        
        subtotal += item_subtotal
        tax_amount += item_tax
        total_discount += item_discount
        
        # Update product inventory
        product.quantity -= int(item_data.quantity)
    
    # Update invoice totals
    db_invoice.subtotal = subtotal
    db_invoice.tax_amount = tax_amount
    db_invoice.discount = total_discount
    db_invoice.total_amount = subtotal - total_discount + tax_amount
    db_invoice.status = InvoiceStatus.SENT
    
    db.commit()
    db.refresh(db_invoice)
    
    return db_invoice


@router.get("/", response_model=List[InvoiceResponse])
async def list_invoices(
    skip: int = 0,
    limit: int = 100,
    status: str | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all invoices"""
    
    query = db.query(Invoice).filter(Invoice.user_id == current_user.id)
    
    if status:
        query = query.filter(Invoice.status == status)
    
    invoices = query.order_by(Invoice.invoice_date.desc()).offset(skip).limit(limit).all()
    return invoices


@router.get("/{invoice_id}", response_model=InvoiceResponse)
async def get_invoice(
    invoice_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get invoice by ID"""
    
    invoice = db.query(Invoice).filter(
        Invoice.id == invoice_id,
        Invoice.user_id == current_user.id
    ).first()
    
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    
    return invoice


@router.put("/{invoice_id}/status")
async def update_invoice_status(
    invoice_id: int,
    status: InvoiceStatus,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update invoice status"""
    
    invoice = db.query(Invoice).filter(
        Invoice.id == invoice_id,
        Invoice.user_id == current_user.id
    ).first()
    
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    
    invoice.status = status
    db.commit()
    
    return {"message": "Invoice status updated", "status": status}
