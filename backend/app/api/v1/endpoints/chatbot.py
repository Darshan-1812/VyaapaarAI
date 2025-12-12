"""
AI Chatbot service for customer support and order taking
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict
import openai
from datetime import datetime

from app.core.database import get_db, get_mongo_db
from app.core.config import settings
from app.core.security import get_current_user
from app.models.user import User
from app.models.product import Product
from app.models.customer import Customer, CustomerInteraction
from pydantic import BaseModel

router = APIRouter()

# Configure OpenAI
openai.api_key = settings.OPENAI_API_KEY


class ChatMessage(BaseModel):
    message: str
    language: str = "en"
    customer_id: int | None = None
    session_id: str | None = None


class ChatResponse(BaseModel):
    response: str
    suggested_products: List[Dict] | None = None
    intent: str | None = None


class ChatbotConfig(BaseModel):
    business_name: str
    greeting_message: str
    language: str = "en"
    enable_upselling: bool = True


# System prompts for different languages
SYSTEM_PROMPTS = {
    "en": """You are a helpful customer service chatbot for {business_name}. 
    You can help customers with:
    - Answering questions about products
    - Taking orders
    - Providing product recommendations
    - Suggesting related products (upselling)
    Be friendly, professional, and concise.""",
    
    "hi": """आप {business_name} के लिए एक सहायक ग्राहक सेवा चैटबॉट हैं।
    आप ग्राहकों की मदद कर सकते हैं:
    - उत्पादों के बारे में सवालों के जवाब देना
    - ऑर्डर लेना
    - उत्पाद की सिफारिशें प्रदान करना
    - संबंधित उत्पादों का सुझाव देना
    मित्रवत, पेशेवर और संक्षिप्त रहें।""",
    
    "mr": """तुम्ही {business_name} साठी एक उपयुक्त ग्राहक सेवा चॅटबॉट आहात।
    तुम्ही ग्राहकांना मदत करू शकता:
    - उत्पादनांबद्दल प्रश्नांची उत्तरे देणे
    - ऑर्डर घेणे
    - उत्पादन शिफारसी प्रदान करणे
    - संबंधित उत्पादनांचे सूचन करणे
    मैत्रीपूर्ण, व्यावसायिक आणि संक्षिप्त राहा।"""
}


async def get_product_context(user_id: int, db: Session, limit: int = 10) -> str:
    """Get product catalog context for the chatbot"""
    products = db.query(Product).filter(
        Product.user_id == user_id,
        Product.is_active == True
    ).limit(limit).all()
    
    context = "Available products:\n"
    for p in products:
        context += f"- {p.name}: ₹{p.price} (Stock: {p.quantity})\n"
    
    return context


async def get_customer_history(customer_id: int, db: Session) -> str:
    """Get customer purchase history for personalization"""
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    
    if not customer:
        return ""
    
    history = f"Customer: {customer.name}\n"
    history += f"Total purchases: ₹{customer.total_purchases}\n"
    history += f"Total orders: {customer.total_orders}\n"
    
    return history


async def detect_intent(message: str) -> str:
    """Detect user intent from message"""
    message_lower = message.lower()
    
    if any(word in message_lower for word in ["order", "buy", "purchase", "want"]):
        return "order"
    elif any(word in message_lower for word in ["price", "cost", "how much"]):
        return "inquiry"
    elif any(word in message_lower for word in ["recommend", "suggest", "best"]):
        return "recommendation"
    else:
        return "general"


async def suggest_upsell_products(
    current_products: List[str],
    user_id: int,
    db: Session
) -> List[Dict]:
    """Suggest related products for upselling"""
    # Simple logic: suggest products from same category
    suggested = []
    
    for product_name in current_products:
        product = db.query(Product).filter(
            Product.user_id == user_id,
            Product.name.ilike(f"%{product_name}%")
        ).first()
        
        if product and product.category:
            related = db.query(Product).filter(
                Product.user_id == user_id,
                Product.category == product.category,
                Product.id != product.id,
                Product.is_active == True
            ).limit(2).all()
            
            for r in related:
                suggested.append({
                    "id": r.id,
                    "name": r.name,
                    "price": r.price
                })
    
    return suggested[:3]  # Return top 3


@router.post("/chat", response_model=ChatResponse)
async def chat(
    chat_data: ChatMessage,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Handle chatbot conversation"""
    
    try:
        # Get context
        product_context = await get_product_context(current_user.id, db)
        
        customer_context = ""
        if chat_data.customer_id:
            customer_context = await get_customer_history(chat_data.customer_id, db)
        
        # Prepare system prompt
        system_prompt = SYSTEM_PROMPTS.get(
            chat_data.language,
            SYSTEM_PROMPTS["en"]
        ).format(business_name=current_user.business_name or "our store")
        
        # Create messages
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "system", "content": product_context},
        ]
        
        if customer_context:
            messages.append({"role": "system", "content": customer_context})
        
        messages.append({"role": "user", "content": chat_data.message})
        
        # Call OpenAI
        response = openai.chat.completions.create(
            model="gpt-4",
            messages=messages,
            temperature=0.7,
            max_tokens=500
        )
        
        bot_response = response.choices[0].message.content
        
        # Detect intent
        intent = await detect_intent(chat_data.message)
        
        # Get upsell suggestions if ordering
        suggested_products = None
        if intent == "order":
            # Extract product names mentioned (simplified)
            words = chat_data.message.split()
            suggested_products = await suggest_upsell_products(words, current_user.id, db)
        
        # Log interaction
        if chat_data.customer_id:
            interaction = CustomerInteraction(
                customer_id=chat_data.customer_id,
                interaction_type="chatbot",
                message=f"User: {chat_data.message}\nBot: {bot_response}"
            )
            db.add(interaction)
            db.commit()
        
        # Store in MongoDB for analytics
        mongo_db = get_mongo_db()
        mongo_db.chatbot_conversations.insert_one({
            "user_id": current_user.id,
            "customer_id": chat_data.customer_id,
            "session_id": chat_data.session_id,
            "message": chat_data.message,
            "response": bot_response,
            "intent": intent,
            "language": chat_data.language,
            "timestamp": datetime.utcnow()
        })
        
        return {
            "response": bot_response,
            "suggested_products": suggested_products,
            "intent": intent
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat processing failed: {str(e)}")


@router.get("/conversations")
async def get_conversations(
    customer_id: int | None = None,
    limit: int = 50,
    current_user: User = Depends(get_current_user)
):
    """Get chat conversation history"""
    
    mongo_db = get_mongo_db()
    
    query = {"user_id": current_user.id}
    if customer_id:
        query["customer_id"] = customer_id
    
    conversations = list(
        mongo_db.chatbot_conversations
        .find(query)
        .sort("timestamp", -1)
        .limit(limit)
    )
    
    # Convert ObjectId to string
    for conv in conversations:
        conv["_id"] = str(conv["_id"])
    
    return {"conversations": conversations}


@router.post("/config")
async def configure_chatbot(
    config: ChatbotConfig,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Configure chatbot settings"""
    
    # Store config in MongoDB
    mongo_db = get_mongo_db()
    mongo_db.chatbot_configs.update_one(
        {"user_id": current_user.id},
        {"$set": {
            "business_name": config.business_name,
            "greeting_message": config.greeting_message,
            "language": config.language,
            "enable_upselling": config.enable_upselling,
            "updated_at": datetime.utcnow()
        }},
        upsert=True
    )
    
    return {"message": "Chatbot configured successfully"}
