"""
Marketing automation endpoints - SMS, WhatsApp, Email campaigns
"""
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from twilio.rest import Client
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail

from app.core.database import get_db
from app.core.config import settings
from app.core.security import get_current_user
from app.models.user import User
from app.models.customer import Customer
from app.models.marketing import MarketingCampaign, SocialMediaPost, CampaignType, CampaignStatus
from pydantic import BaseModel
import openai

router = APIRouter()

# Initialize clients
twilio_client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN) if settings.TWILIO_ACCOUNT_SID else None
sendgrid_client = SendGridAPIClient(settings.SENDGRID_API_KEY) if settings.SENDGRID_API_KEY else None
openai.api_key = settings.OPENAI_API_KEY


class CampaignCreate(BaseModel):
    name: str
    campaign_type: CampaignType
    message: str
    subject: str | None = None
    image_url: str | None = None
    language: str = "en"
    target_segment: str = "all"
    scheduled_at: datetime | None = None


class SocialMediaPostCreate(BaseModel):
    platform: str
    prompt: str
    language: str = "en"
    scheduled_at: datetime | None = None


class CampaignResponse(BaseModel):
    id: int
    name: str
    campaign_type: str
    status: str
    sent_count: int
    delivered_count: int
    
    class Config:
        from_attributes = True


async def send_sms(to: str, message: str) -> bool:
    """Send SMS via Twilio"""
    try:
        if not twilio_client:
            return False
        
        message = twilio_client.messages.create(
            body=message,
            from_=settings.TWILIO_PHONE_NUMBER,
            to=to
        )
        return message.sid is not None
    except Exception as e:
        print(f"SMS send failed: {e}")
        return False


async def send_whatsapp(to: str, message: str) -> bool:
    """Send WhatsApp message via Twilio"""
    try:
        if not twilio_client:
            return False
        
        message = twilio_client.messages.create(
            body=message,
            from_=f"whatsapp:{settings.TWILIO_WHATSAPP_NUMBER}",
            to=f"whatsapp:{to}"
        )
        return message.sid is not None
    except Exception as e:
        print(f"WhatsApp send failed: {e}")
        return False


async def send_email(to: str, subject: str, content: str) -> bool:
    """Send email via SendGrid"""
    try:
        if not sendgrid_client:
            return False
        
        message = Mail(
            from_email=settings.SENDGRID_FROM_EMAIL,
            to_emails=to,
            subject=subject,
            html_content=content
        )
        
        response = sendgrid_client.send(message)
        return response.status_code == 202
    except Exception as e:
        print(f"Email send failed: {e}")
        return False


async def get_target_customers(
    user_id: int,
    segment: str,
    db: Session
) -> List[Customer]:
    """Get customers based on target segment"""
    
    query = db.query(Customer).filter(Customer.user_id == user_id)
    
    if segment == "all":
        query = query.filter(Customer.marketing_consent == True)
    elif segment == "top_customers":
        query = query.filter(
            Customer.marketing_consent == True
        ).order_by(Customer.total_purchases.desc()).limit(100)
    elif segment == "inactive":
        # Customers who haven't purchased in last 30 days
        from datetime import timedelta
        cutoff = datetime.utcnow() - timedelta(days=30)
        query = query.filter(
            Customer.marketing_consent == True,
            Customer.last_purchase_date < cutoff
        )
    
    return query.all()


async def execute_campaign(campaign_id: int, db: Session):
    """Background task to execute marketing campaign"""
    
    campaign = db.query(MarketingCampaign).filter(
        MarketingCampaign.id == campaign_id
    ).first()
    
    if not campaign:
        return
    
    campaign.status = CampaignStatus.SENDING
    db.commit()
    
    # Get target customers
    customers = await get_target_customers(
        campaign.user_id,
        campaign.target_segment,
        db
    )
    
    sent = 0
    delivered = 0
    failed = 0
    
    for customer in customers:
        try:
            # Personalize message
            personalized_message = campaign.message.replace("{name}", customer.name)
            
            success = False
            
            if campaign.campaign_type == CampaignType.SMS:
                if customer.sms_consent and customer.phone:
                    success = await send_sms(customer.phone, personalized_message)
            
            elif campaign.campaign_type == CampaignType.WHATSAPP:
                if customer.whatsapp_consent and customer.phone:
                    success = await send_whatsapp(customer.phone, personalized_message)
            
            elif campaign.campaign_type == CampaignType.EMAIL:
                if customer.email_consent and customer.email:
                    success = await send_email(
                        customer.email,
                        campaign.subject or "Special Offer",
                        personalized_message
                    )
            
            sent += 1
            if success:
                delivered += 1
            else:
                failed += 1
                
        except Exception as e:
            print(f"Failed to send to customer {customer.id}: {e}")
            failed += 1
    
    # Update campaign stats
    campaign.status = CampaignStatus.SENT
    campaign.sent_count = sent
    campaign.delivered_count = delivered
    campaign.failed_count = failed
    campaign.sent_at = datetime.utcnow()
    db.commit()


@router.post("/campaigns", response_model=CampaignResponse)
async def create_campaign(
    campaign_data: CampaignCreate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create and launch marketing campaign"""
    
    # Create campaign
    db_campaign = MarketingCampaign(
        user_id=current_user.id,
        **campaign_data.model_dump()
    )
    
    db.add(db_campaign)
    db.commit()
    db.refresh(db_campaign)
    
    # Schedule execution
    if campaign_data.scheduled_at:
        db_campaign.status = CampaignStatus.SCHEDULED
        db.commit()
        # TODO: Implement scheduled execution
    else:
        # Execute immediately in background
        background_tasks.add_task(execute_campaign, db_campaign.id, db)
    
    return db_campaign


@router.get("/campaigns", response_model=List[CampaignResponse])
async def list_campaigns(
    skip: int = 0,
    limit: int = 50,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all campaigns"""
    
    campaigns = db.query(MarketingCampaign).filter(
        MarketingCampaign.user_id == current_user.id
    ).order_by(MarketingCampaign.created_at.desc()).offset(skip).limit(limit).all()
    
    return campaigns


@router.post("/social-media/generate")
async def generate_social_media_post(
    post_data: SocialMediaPostCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate social media post caption using AI"""
    
    try:
        # Generate caption with GPT
        system_prompt = f"""You are a social media content creator for {current_user.business_name or 'a business'}.
        Create engaging, professional social media posts in {post_data.language} language.
        Include relevant hashtags."""
        
        response = openai.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": post_data.prompt}
            ],
            temperature=0.8,
            max_tokens=300
        )
        
        caption = response.choices[0].message.content
        
        # Extract hashtags
        import re
        hashtags = ' '.join(re.findall(r'#\w+', caption))
        caption_without_tags = re.sub(r'#\w+\s*', '', caption).strip()
        
        # Save post
        db_post = SocialMediaPost(
            user_id=current_user.id,
            platform=post_data.platform,
            caption=caption_without_tags,
            hashtags=hashtags,
            scheduled_at=post_data.scheduled_at
        )
        
        db.add(db_post)
        db.commit()
        db.refresh(db_post)
        
        return {
            "id": db_post.id,
            "caption": caption_without_tags,
            "hashtags": hashtags,
            "full_post": caption
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Post generation failed: {str(e)}")


@router.get("/social-media/posts")
async def list_social_media_posts(
    skip: int = 0,
    limit: int = 50,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all social media posts"""
    
    posts = db.query(SocialMediaPost).filter(
        SocialMediaPost.user_id == current_user.id
    ).order_by(SocialMediaPost.created_at.desc()).offset(skip).limit(limit).all()
    
    return {"posts": posts}
