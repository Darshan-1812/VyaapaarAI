"""
Customer management endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.customer import Customer
from pydantic import BaseModel, EmailStr

router = APIRouter()


class CustomerCreate(BaseModel):
    name: str
    email: EmailStr | None = None
    phone: str | None = None
    address: str | None = None
    city: str | None = None
    state: str | None = None
    pincode: str | None = None
    company_name: str | None = None
    marketing_consent: bool = False
    whatsapp_consent: bool = False
    sms_consent: bool = False
    email_consent: bool = False
    language_preference: str = "en"


class CustomerResponse(BaseModel):
    id: int
    name: str
    email: str | None
    phone: str | None
    total_purchases: float
    total_orders: int
    marketing_consent: bool
    
    class Config:
        from_attributes = True


@router.post("/", response_model=CustomerResponse)
async def create_customer(
    customer: CustomerCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new customer"""
    
    db_customer = Customer(
        user_id=current_user.id,
        **customer.model_dump()
    )
    
    db.add(db_customer)
    db.commit()
    db.refresh(db_customer)
    
    return db_customer


@router.get("/", response_model=List[CustomerResponse])
async def list_customers(
    skip: int = 0,
    limit: int = 100,
    search: str | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all customers"""
    
    query = db.query(Customer).filter(Customer.user_id == current_user.id)
    
    if search:
        from sqlalchemy import or_
        query = query.filter(
            or_(
                Customer.name.ilike(f"%{search}%"),
                Customer.phone.ilike(f"%{search}%"),
                Customer.email.ilike(f"%{search}%")
            )
        )
    
    customers = query.offset(skip).limit(limit).all()
    return customers


@router.get("/top", response_model=List[CustomerResponse])
async def get_top_customers(
    limit: int = 10,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get top customers by purchase value"""
    
    customers = db.query(Customer).filter(
        Customer.user_id == current_user.id
    ).order_by(Customer.total_purchases.desc()).limit(limit).all()
    
    return customers


@router.get("/{customer_id}", response_model=CustomerResponse)
async def get_customer(
    customer_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get customer by ID"""
    
    customer = db.query(Customer).filter(
        Customer.id == customer_id,
        Customer.user_id == current_user.id
    ).first()
    
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    return customer
