"""
AI Chat Router.

Handles chat messages, command execution, and chat history.
"""

import secrets
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional, List, Dict, Any

from app.database.database import get_db
from app.routers.auth import get_current_user_dep
from app.services.claude_service import ClaudeService
from app.utils.logger import get_logger

router = APIRouter()
logger = get_logger(__name__)

# Initialize Claude service
claude_service = ClaudeService()


class ChatMessageRequest(BaseModel):
    message: str
    project_id: Optional[str] = None
    context: Optional[dict] = None


class ChatMessageResponse(BaseModel):
    id: str
    role: str
    content: str
    created_at: str


@router.post("/", response_model=ChatMessageResponse)
async def process_chat_message(
    request: ChatMessageRequest,
    current_user: Dict[str, Any] = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """Process chat message with AI."""
    try:
        # Store user message in Firestore
        user_msg_id = f"msg_{secrets.token_urlsafe(16)}"
        await db.create_chat_message({
            'id': user_msg_id,
            'user_id': current_user['id'],
            'project_id': request.project_id,
            'role': 'user',
            'content': request.message,
            'context': request.context or {}
        })

        # Generate AI response
        ai_response = await claude_service.generate_text(
            request.message,
            max_tokens=1000
        )

        # Persist AI response
        ai_msg_id = f"msg_{secrets.token_urlsafe(16)}"
        await db.create_chat_message({
            'id': ai_msg_id,
            'user_id': current_user['id'],
            'project_id': request.project_id,
            'role': 'assistant',
            'content': ai_response
        })

        return ChatMessageResponse(
            id=ai_msg_id,
            role="assistant",
            content=ai_response,
            created_at=datetime.utcnow().isoformat()
        )

    except Exception as e:
        logger.error(f"Chat error: {e}", exc_info=True)
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Chat processing failed"
        )


@router.get("/history", response_model=List[ChatMessageResponse])
async def get_chat_history(
    project_id: Optional[str] = None,
    limit: int = 50,
    current_user: Dict[str, Any] = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """Get chat history from Firestore."""
    messages = await db.get_chat_history(current_user['id'], project_id=project_id, limit=limit)
    # Return in chronological order
    messages = list(reversed(messages))
    return [
        ChatMessageResponse(
            id=m.get('id'),
            role=m.get('role', 'assistant'),
            content=m.get('content', ''),
            created_at=str(m.get('created_at'))
        )
        for m in messages
    ]


@router.delete("/history", status_code=status.HTTP_204_NO_CONTENT)
async def clear_chat_history(
    project_id: Optional[str] = None,
    current_user: Dict[str, Any] = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """Clear chat history from Firestore."""
    deleted = await db.clear_chat_history(current_user['id'], project_id=project_id)
    logger.info(f"Cleared {deleted} chat messages for user: {current_user.get('username')}")
    return None
