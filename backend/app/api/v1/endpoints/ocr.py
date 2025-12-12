"""
OCR service for receipt scanning and data extraction
"""
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
import pytesseract
from PIL import Image
import io
import re
from typing import Dict, List

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.product import Product, InventoryTransaction
from pydantic import BaseModel

router = APIRouter()


class OCRResult(BaseModel):
    text: str
    confidence: float
    extracted_items: List[Dict]


class ReceiptItem(BaseModel):
    item_name: str
    quantity: float
    price: float
    total: float


async def process_receipt_image(image_bytes: bytes, language: str = "eng") -> str:
    """Process image with Tesseract OCR"""
    try:
        # Open image
        image = Image.open(io.BytesIO(image_bytes))
        
        # Configure language based on user preference
        lang_map = {
            "en": "eng",
            "hi": "hin",
            "mr": "mar"
        }
        tesseract_lang = lang_map.get(language, "eng")
        
        # Perform OCR
        text = pytesseract.image_to_string(image, lang=tesseract_lang)
        
        return text
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"OCR processing failed: {str(e)}")


def parse_receipt_text(text: str) -> List[Dict]:
    """Parse extracted text to identify items, quantities, and prices"""
    items = []
    
    # Simple pattern matching for common receipt formats
    # Pattern: Item name followed by quantity and price
    lines = text.split('\n')
    
    for line in lines:
        # Look for patterns like: "Item Name 2 x 100.00 = 200.00"
        # or "Item Name     100.00"
        line = line.strip()
        
        if not line:
            continue
        
        # Try to find price patterns
        price_match = re.search(r'(\d+\.?\d*)\s*$', line)
        if price_match:
            price = float(price_match.group(1))
            item_name = line[:price_match.start()].strip()
            
            # Try to find quantity
            qty_match = re.search(r'(\d+)\s*x\s*(\d+\.?\d*)', line)
            if qty_match:
                quantity = float(qty_match.group(1))
                unit_price = float(qty_match.group(2))
                item_name = line[:qty_match.start()].strip()
            else:
                quantity = 1.0
                unit_price = price
            
            if item_name and unit_price > 0:
                items.append({
                    "item_name": item_name,
                    "quantity": quantity,
                    "unit_price": unit_price,
                    "total": quantity * unit_price
                })
    
    return items


@router.post("/scan-receipt", response_model=OCRResult)
async def scan_receipt(
    file: UploadFile = File(...),
    language: str = "en",
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Scan and extract data from receipt image"""
    
    # Read file
    contents = await file.read()
    
    # Validate file type
    if not file.content_type or not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    # Process with OCR
    extracted_text = await process_receipt_image(contents, language)
    
    # Parse items
    items = parse_receipt_text(extracted_text)
    
    # Calculate confidence (simplified)
    confidence = 0.95 if items else 0.5
    
    return {
        "text": extracted_text,
        "confidence": confidence,
        "extracted_items": items
    }


@router.post("/update-inventory-from-receipt")
async def update_inventory_from_receipt(
    items: List[ReceiptItem],
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update inventory based on receipt items"""
    
    updated_items = []
    new_items = []
    
    for item in items:
        # Try to find matching product
        product = db.query(Product).filter(
            Product.user_id == current_user.id,
            Product.name.ilike(f"%{item.item_name}%")
        ).first()
        
        if product:
            # Update existing product
            product.quantity += int(item.quantity)
            product.cost_price = item.price
            
            # Record transaction
            transaction = InventoryTransaction(
                product_id=product.id,
                transaction_type="purchase",
                quantity=int(item.quantity),
                notes="Added from receipt scan",
                ocr_confidence=0.95
            )
            db.add(transaction)
            updated_items.append(product.name)
        else:
            # Create new product
            new_product = Product(
                user_id=current_user.id,
                name=item.item_name,
                price=item.price * 1.3,  # Add 30% markup
                cost_price=item.price,
                quantity=int(item.quantity),
                tax_rate=0.0
            )
            db.add(new_product)
            db.flush()
            
            # Record transaction
            transaction = InventoryTransaction(
                product_id=new_product.id,
                transaction_type="purchase",
                quantity=int(item.quantity),
                notes="Created from receipt scan",
                ocr_confidence=0.95
            )
            db.add(transaction)
            new_items.append(new_product.name)
    
    db.commit()
    
    return {
        "message": "Inventory updated successfully",
        "updated_products": updated_items,
        "new_products": new_items,
        "total_items": len(items)
    }
