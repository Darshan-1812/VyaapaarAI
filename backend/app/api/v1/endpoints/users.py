"""
User management endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from pydantic import BaseModel

router = APIRouter()


class UserUpdate(BaseModel):
    full_name: str | None = None
    phone: str | None = None
    business_name: str | None = None
    business_address: str | None = None
    gst_number: str | None = None
    language_preference: str | None = None


class UserResponse(BaseModel):
    id: int
    email: str
    username: str
    full_name: str
    business_name: str | None
    language_preference: str
    
    class Config:
        from_attributes = True


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    """Get current user profile"""
    return current_user


@router.put("/me", response_model=UserResponse)
async def update_me(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update current user profile"""
    
    # Update fields
    for field, value in user_update.model_dump(exclude_unset=True).items():
        setattr(current_user, field, value)
    
    db.commit()
    db.refresh(current_user)
    
    return current_user
