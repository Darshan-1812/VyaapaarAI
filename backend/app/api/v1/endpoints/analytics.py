"""
Analytics and predictive insights endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from typing import List, Dict
from datetime import datetime, date, timedelta
import pandas as pd
from prophet import Prophet

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.analytics import DailySummary, SalesForecast, BusinessMetrics
from app.models.invoice import Invoice, InvoiceStatus
from app.models.product import Product
from pydantic import BaseModel

router = APIRouter()


class DailySummaryResponse(BaseModel):
    summary_date: date
    total_sales: float
    total_orders: int
    total_revenue: float
    total_profit: float
    
    class Config:
        from_attributes = True


class ForecastResponse(BaseModel):
    forecast_date: date
    predicted_sales: float
    confidence_lower: float | None
    confidence_upper: float | None


class PeakHoursResponse(BaseModel):
    hour: int
    sales_count: int
    total_revenue: float


async def calculate_daily_summary(user_id: int, summary_date: date, db: Session) -> Dict:
    """Calculate daily business summary"""
    
    # Get all invoices for the day
    invoices = db.query(Invoice).filter(
        and_(
            Invoice.user_id == user_id,
            func.date(Invoice.invoice_date) == summary_date,
            Invoice.status == InvoiceStatus.PAID
        )
    ).all()
    
    total_sales = sum(inv.total_amount for inv in invoices)
    total_orders = len(invoices)
    total_revenue = sum(inv.subtotal for inv in invoices)
    total_tax = sum(inv.tax_amount for inv in invoices)
    
    # Calculate profit (simplified: revenue - cost)
    # In production, track actual costs
    total_profit = total_revenue * 0.3  # Assume 30% profit margin
    
    return {
        "summary_date": summary_date,
        "total_sales": total_sales,
        "total_orders": total_orders,
        "total_revenue": total_revenue,
        "total_tax": total_tax,
        "total_profit": total_profit
    }


async def generate_sales_forecast(user_id: int, db: Session, days: int = 30) -> List[Dict]:
    """Generate sales forecast using Prophet"""
    
    try:
        # Get historical data (last 12 months)
        end_date = date.today()
        start_date = end_date - timedelta(days=365)
        
        summaries = db.query(DailySummary).filter(
            and_(
                DailySummary.user_id == user_id,
                DailySummary.summary_date >= start_date,
                DailySummary.summary_date <= end_date
            )
        ).all()
        
        if len(summaries) < 30:  # Need minimum data
            return []
        
        # Prepare data for Prophet
        df = pd.DataFrame([{
            'ds': s.summary_date,
            'y': s.total_sales
        } for s in summaries])
        
        # Train model
        model = Prophet(
            daily_seasonality=True,
            weekly_seasonality=True,
            yearly_seasonality=False
        )
        model.fit(df)
        
        # Make forecast
        future = model.make_future_dataframe(periods=days)
        forecast = model.predict(future)
        
        # Get only future predictions
        future_forecast = forecast.tail(days)
        
        forecasts = []
        for _, row in future_forecast.iterrows():
            forecasts.append({
                'forecast_date': row['ds'].date(),
                'predicted_sales': max(0, row['yhat']),
                'confidence_lower': max(0, row['yhat_lower']),
                'confidence_upper': max(0, row['yhat_upper'])
            })
        
        return forecasts
        
    except Exception as e:
        print(f"Forecast generation failed: {e}")
        return []


@router.get("/daily-summary", response_model=DailySummaryResponse)
async def get_daily_summary(
    summary_date: date | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get daily business summary"""
    
    if not summary_date:
        summary_date = date.today() - timedelta(days=1)  # Yesterday
    
    # Check if summary exists
    summary = db.query(DailySummary).filter(
        and_(
            DailySummary.user_id == current_user.id,
            DailySummary.summary_date == summary_date
        )
    ).first()
    
    if not summary:
        # Generate summary
        summary_data = await calculate_daily_summary(current_user.id, summary_date, db)
        
        summary = DailySummary(
            user_id=current_user.id,
            **summary_data
        )
        db.add(summary)
        db.commit()
        db.refresh(summary)
    
    return summary


@router.get("/summary-range")
async def get_summary_range(
    start_date: date,
    end_date: date,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get business summary for date range"""
    
    summaries = db.query(DailySummary).filter(
        and_(
            DailySummary.user_id == current_user.id,
            DailySummary.summary_date >= start_date,
            DailySummary.summary_date <= end_date
        )
    ).order_by(DailySummary.summary_date).all()
    
    # Calculate totals
    total_sales = sum(s.total_sales for s in summaries)
    total_orders = sum(s.total_orders for s in summaries)
    total_revenue = sum(s.total_revenue for s in summaries)
    total_profit = sum(s.total_profit for s in summaries)
    
    return {
        "start_date": start_date,
        "end_date": end_date,
        "total_sales": total_sales,
        "total_orders": total_orders,
        "total_revenue": total_revenue,
        "total_profit": total_profit,
        "daily_summaries": summaries
    }


@router.get("/forecast", response_model=List[ForecastResponse])
async def get_sales_forecast(
    days: int = 30,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get sales forecast for next N days"""
    
    # Check if recent forecast exists
    recent_forecast = db.query(SalesForecast).filter(
        and_(
            SalesForecast.user_id == current_user.id,
            SalesForecast.forecast_date >= date.today()
        )
    ).order_by(SalesForecast.created_at.desc()).first()
    
    # If forecast is less than 1 day old, use it
    if recent_forecast and recent_forecast.created_at.date() == date.today():
        forecasts = db.query(SalesForecast).filter(
            and_(
                SalesForecast.user_id == current_user.id,
                SalesForecast.forecast_date >= date.today(),
                SalesForecast.forecast_date <= date.today() + timedelta(days=days)
            )
        ).all()
        
        return forecasts
    
    # Generate new forecast
    forecast_data = await generate_sales_forecast(current_user.id, db, days)
    
    if not forecast_data:
        raise HTTPException(
            status_code=400,
            detail="Insufficient historical data for forecast. Need at least 30 days of data."
        )
    
    # Save forecasts
    for f in forecast_data:
        db_forecast = SalesForecast(
            user_id=current_user.id,
            **f,
            forecast_type="daily",
            model_version="prophet_v1"
        )
        db.add(db_forecast)
    
    db.commit()
    
    # Return saved forecasts
    forecasts = db.query(SalesForecast).filter(
        and_(
            SalesForecast.user_id == current_user.id,
            SalesForecast.forecast_date >= date.today(),
            SalesForecast.forecast_date <= date.today() + timedelta(days=days)
        )
    ).order_by(SalesForecast.forecast_date).all()
    
    return forecasts


@router.get("/peak-hours", response_model=List[PeakHoursResponse])
async def get_peak_sales_hours(
    days: int = 30,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get peak sales hours analysis"""
    
    start_date = datetime.now() - timedelta(days=days)
    
    # Query invoices and extract hour
    invoices = db.query(
        func.extract('hour', Invoice.invoice_date).label('hour'),
        func.count(Invoice.id).label('sales_count'),
        func.sum(Invoice.total_amount).label('total_revenue')
    ).filter(
        and_(
            Invoice.user_id == current_user.id,
            Invoice.invoice_date >= start_date,
            Invoice.status == InvoiceStatus.PAID
        )
    ).group_by('hour').order_by('hour').all()
    
    return [
        {
            "hour": int(inv.hour),
            "sales_count": inv.sales_count,
            "total_revenue": float(inv.total_revenue or 0)
        }
        for inv in invoices
    ]


@router.get("/top-products")
async def get_top_products(
    limit: int = 10,
    days: int = 30,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get top-selling products"""
    
    from app.models.invoice import InvoiceItem
    
    start_date = datetime.now() - timedelta(days=days)
    
    # Query top products
    top_products = db.query(
        InvoiceItem.product_id,
        InvoiceItem.product_name,
        func.sum(InvoiceItem.quantity).label('total_quantity'),
        func.sum(InvoiceItem.total).label('total_revenue'),
        func.count(InvoiceItem.id).label('order_count')
    ).join(Invoice).filter(
        and_(
            Invoice.user_id == current_user.id,
            Invoice.invoice_date >= start_date,
            Invoice.status == InvoiceStatus.PAID
        )
    ).group_by(InvoiceItem.product_id, InvoiceItem.product_name).order_by(
        func.sum(InvoiceItem.total).desc()
    ).limit(limit).all()
    
    return {
        "top_products": [
            {
                "product_id": p.product_id,
                "product_name": p.product_name,
                "total_quantity": float(p.total_quantity),
                "total_revenue": float(p.total_revenue),
                "order_count": p.order_count
            }
            for p in top_products
        ]
    }


@router.get("/low-stock-alerts")
async def get_low_stock_alerts(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get products with low stock alerts"""
    
    low_stock_products = db.query(Product).filter(
        and_(
            Product.user_id == current_user.id,
            Product.quantity <= Product.reorder_point,
            Product.is_active == True
        )
    ).all()
    
    return {
        "alert_count": len(low_stock_products),
        "products": [
            {
                "id": p.id,
                "name": p.name,
                "current_stock": p.quantity,
                "reorder_point": p.reorder_point,
                "shortage": p.reorder_point - p.quantity
            }
            for p in low_stock_products
        ]
    }
