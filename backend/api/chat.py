"""
AI Chat API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, date, timedelta

from ..database import get_db
from ..schemas import ChatRequest, ChatResponse, ChatMessage, ResponseModel
from ..crud import get_accounts, get_transactions, get_user
from agents.agent_router import AgentRouter

router = APIRouter()

# Initialize agent router
agent_router = AgentRouter()


@router.post("/", response_model=ChatResponse)
async def send_chat_message(
    request: ChatRequest,
    db: Session = Depends(get_db)
):
    """Send message to AI assistant"""
    # Get user context
    user = get_user(db, request.user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Gather tools context
    tools_context = await _gather_tools_context(db, request.user_id)
    
    # Get response from agent
    response = await agent_router.chat(
        user_message=request.message,
        conversation_history=[msg.dict() for msg in request.conversation_history],
        tools_context=tools_context
    )
    
    return ChatResponse(
        message=response["message"],
        agent_used=response.get("agent_name"),
        timestamp=datetime.utcnow(),
        metadata={
            "agent_key": response.get("agent_used"),
            "agent_icon": response.get("agent_icon"),
            "error": response.get("error", False)
        }
    )


@router.get("/welcome", response_model=ResponseModel)
def get_welcome_message():
    """Get AI assistant welcome message"""
    return {
        "success": True,
        "message": agent_router.get_welcome_message(),
        "data": None
    }


@router.get("/agents")
def list_agents():
    """List all available AI agents"""
    return {
        "agents": agent_router.list_agents()
    }


async def _gather_tools_context(db: Session, user_id: int) -> dict:
    """Gather context from database for AI assistant"""
    context = {}
    
    try:
        # Get user accounts
        accounts = get_accounts(db, user_id=user_id, limit=20)
        context["accounts"] = [
            {
                "name": acc.name,
                "balance": acc.balance,
                "currency_code": acc.currency_code,
                "account_type": acc.account_type
            }
            for acc in accounts
        ]
        
        # Get recent transactions
        end_date = date.today()
        start_date = end_date - timedelta(days=30)
        transactions = get_transactions(
            db,
            user_id=user_id,
            start_date=start_date,
            end_date=end_date,
            limit=10
        )
        context["recent_transactions"] = [
            {
                "date": str(txn.date),
                "amount": txn.amount,
                "currency_code": txn.currency_code,
                "description": txn.description,
                "transaction_type": txn.transaction_type
            }
            for txn in transactions
        ]
        
        # Calculate net worth (simplified)
        total_balance = sum(acc.balance for acc in accounts)
        user = get_user(db, user_id)
        context["net_worth"] = {
            "value": total_balance,
            "currency": user.base_currency if user else "USD"
        }
        
    except Exception as e:
        # Don't fail if context gathering fails
        context["error"] = str(e)
    
    return context
