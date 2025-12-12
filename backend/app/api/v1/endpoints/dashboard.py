"""
Dashboard endpoints with voice command support
"""
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from datetime import datetime, date, timedelta
import speech_recognition as sr
from gtts import gTTS
import io
import os
import tempfile

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.invoice import Invoice, InvoiceStatus
from app.models.product import Product
from app.models.customer import Customer
from app.models.analytics import DailySummary
from pydantic import BaseModel

router = APIRouter()


class VoiceQueryRequest(BaseModel):
    query: str
    language: str = "hi"


class DashboardMetrics(BaseModel):
    total_sales_today: float
    total_orders_today: int
    total_profit_today: float
    low_stock_count: int
    total_customers: int
    sales_growth: float


async def process_voice_query(audio_bytes: bytes, language: str = "hi") -> str:
    """Convert audio to text using speech recognition"""
    
    try:
        recognizer = sr.Recognizer()
        
        # Save audio to temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as temp_audio:
            temp_audio.write(audio_bytes)
            temp_path = temp_audio.name
        
        # Load audio
        with sr.AudioFile(temp_path) as source:
            audio = recognizer.record(source)
        
        # Recognize speech
        lang_codes = {
            "en": "en-IN",
            "hi": "hi-IN",
            "mr": "mr-IN"
        }
        
        text = recognizer.recognize_google(
            audio,
            language=lang_codes.get(language, "hi-IN")
        )
        
        # Clean up
        os.unlink(temp_path)
        
        return text
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Voice recognition failed: {str(e)}")


async def text_to_speech(text: str, language: str = "hi") -> bytes:
    """Convert text to speech"""
    
    try:
        tts = gTTS(text=text, lang=language)
        
        # Save to bytes
        audio_buffer = io.BytesIO()
        tts.write_to_fp(audio_buffer)
        audio_buffer.seek(0)
        
        return audio_buffer.read()
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"TTS failed: {str(e)}")


async def process_dashboard_query(query: str, user_id: int, db: Session, language: str = "hi") -> str:
    """Process natural language query and return answer"""
    
    query_lower = query.lower()
    today = date.today()
    yesterday = today - timedelta(days=1)
    
    # Hindi to English keyword mapping
    hindi_keywords = {
        "आज": "today",
        "कल": "yesterday",
        "बिक्री": "sales",
        "ऑर्डर": "orders",
        "लाभ": "profit",
        "ग्राहक": "customers",
        "स्टॉक": "stock",
        "महीना": "month",
        "हफ्ता": "week"
    }
    
    # Normalize query
    for hindi, english in hindi_keywords.items():
        if hindi in query_lower:
            query_lower += f" {english}"
    
    # Today's sales
    if any(word in query_lower for word in ["sales", "बिक्री"]) and any(word in query_lower for word in ["today", "आज"]):
        invoices = db.query(Invoice).filter(
            and_(
                Invoice.user_id == user_id,
                func.date(Invoice.invoice_date) == today,
                Invoice.status == InvoiceStatus.PAID
            )
        ).all()
        
        total = sum(inv.total_amount for inv in invoices)
        
        if language == "hi":
            return f"आज की कुल बिक्री ₹{total:.2f} है। कुल {len(invoices)} ऑर्डर हैं।"
        else:
            return f"Today's total sales is ₹{total:.2f} with {len(invoices)} orders."
    
    # Yesterday's sales
    elif any(word in query_lower for word in ["yesterday", "कल"]):
        summary = db.query(DailySummary).filter(
            and_(
                DailySummary.user_id == user_id,
                DailySummary.summary_date == yesterday
            )
        ).first()
        
        if summary:
            if language == "hi":
                return f"कल की कुल बिक्री ₹{summary.total_sales:.2f} थी। कुल {summary.total_orders} ऑर्डर थे।"
            else:
                return f"Yesterday's total sales was ₹{summary.total_sales:.2f} with {summary.total_orders} orders."
        else:
            if language == "hi":
                return "कल की बिक्री की जानकारी उपलब्ध नहीं है।"
            else:
                return "Yesterday's sales data is not available."
    
    # Monthly profit
    elif any(word in query_lower for word in ["profit", "लाभ", "month", "महीना"]):
        start_date = today.replace(day=1)
        
        summaries = db.query(DailySummary).filter(
            and_(
                DailySummary.user_id == user_id,
                DailySummary.summary_date >= start_date
            )
        ).all()
        
        total_profit = sum(s.total_profit for s in summaries)
        
        if language == "hi":
            return f"इस महीने का कुल लाभ ₹{total_profit:.2f} है।"
        else:
            return f"This month's total profit is ₹{total_profit:.2f}."
    
    # Low stock
    elif any(word in query_lower for word in ["stock", "स्टॉक", "low", "कम"]):
        low_stock = db.query(Product).filter(
            and_(
                Product.user_id == user_id,
                Product.quantity <= Product.reorder_point,
                Product.is_active == True
            )
        ).count()
        
        if language == "hi":
            return f"कुल {low_stock} उत्पादों का स्टॉक कम है।"
        else:
            return f"Total {low_stock} products have low stock."
    
    # Total customers
    elif any(word in query_lower for word in ["customer", "ग्राहक"]):
        count = db.query(Customer).filter(Customer.user_id == user_id).count()
        
        if language == "hi":
            return f"कुल {count} ग्राहक हैं।"
        else:
            return f"Total {count} customers."
    
    else:
        if language == "hi":
            return "मुझे समझ नहीं आया। कृपया फिर से पूछें।"
        else:
            return "I didn't understand. Please ask again."


@router.get("/metrics", response_model=DashboardMetrics)
async def get_dashboard_metrics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get main dashboard metrics"""
    
    today = date.today()
    yesterday = today - timedelta(days=1)
    
    # Today's sales
    today_invoices = db.query(Invoice).filter(
        and_(
            Invoice.user_id == current_user.id,
            func.date(Invoice.invoice_date) == today,
            Invoice.status == InvoiceStatus.PAID
        )
    ).all()
    
    total_sales_today = sum(inv.total_amount for inv in today_invoices)
    total_orders_today = len(today_invoices)
    total_profit_today = total_sales_today * 0.3  # Simplified
    
    # Yesterday's sales for growth
    yesterday_invoices = db.query(Invoice).filter(
        and_(
            Invoice.user_id == current_user.id,
            func.date(Invoice.invoice_date) == yesterday,
            Invoice.status == InvoiceStatus.PAID
        )
    ).all()
    
    yesterday_sales = sum(inv.total_amount for inv in yesterday_invoices)
    sales_growth = ((total_sales_today - yesterday_sales) / yesterday_sales * 100) if yesterday_sales > 0 else 0
    
    # Low stock count
    low_stock_count = db.query(Product).filter(
        and_(
            Product.user_id == current_user.id,
            Product.quantity <= Product.reorder_point,
            Product.is_active == True
        )
    ).count()
    
    # Total customers
    total_customers = db.query(Customer).filter(
        Customer.user_id == current_user.id
    ).count()
    
    return {
        "total_sales_today": total_sales_today,
        "total_orders_today": total_orders_today,
        "total_profit_today": total_profit_today,
        "low_stock_count": low_stock_count,
        "total_customers": total_customers,
        "sales_growth": sales_growth
    }


@router.post("/voice-query")
async def voice_query(
    audio: UploadFile = File(...),
    language: str = "hi",
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Process voice query and return voice response"""
    
    # Read audio
    audio_bytes = await audio.read()
    
    # Convert speech to text
    query_text = await process_voice_query(audio_bytes, language)
    
    # Process query
    answer = await process_dashboard_query(query_text, current_user.id, db, language)
    
    # Convert answer to speech
    audio_response = await text_to_speech(answer, language)
    
    return {
        "query": query_text,
        "answer": answer,
        "audio": audio_response.hex()  # Return as hex string
    }


@router.post("/text-query")
async def text_query(
    request: VoiceQueryRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Process text query (alternative to voice)"""
    
    answer = await process_dashboard_query(
        request.query,
        current_user.id,
        db,
        request.language
    )
    
    return {
        "query": request.query,
        "answer": answer
    }


@router.get("/sales-trend")
async def get_sales_trend(
    days: int = 7,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get sales trend for visualization"""
    
    end_date = date.today()
    start_date = end_date - timedelta(days=days)
    
    daily_sales = db.query(
        func.date(Invoice.invoice_date).label('date'),
        func.sum(Invoice.total_amount).label('total'),
        func.count(Invoice.id).label('count')
    ).filter(
        and_(
            Invoice.user_id == current_user.id,
            func.date(Invoice.invoice_date) >= start_date,
            Invoice.status == InvoiceStatus.PAID
        )
    ).group_by(func.date(Invoice.invoice_date)).all()
    
    return {
        "trend": [
            {
                "date": str(item.date),
                "total_sales": float(item.total or 0),
                "order_count": item.count
            }
            for item in daily_sales
        ]
    }
