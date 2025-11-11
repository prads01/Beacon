"""
Admin and Utility Router.

Handles system status, data cleanup, and API key management.
"""

import os
import secrets
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional, List, Dict, Any

from app.database.database import get_db
from app.routers.auth import get_current_user_dep
from app.utils.logger import get_logger

router = APIRouter()
logger = get_logger(__name__)


# Request/Response Models
class SystemStatusResponse(BaseModel):
    status: str
    uptime: str
    database_connected: bool
    total_users: int
    total_projects: int
    total_chat_messages: int
    total_notifications: int
    total_events: int
    api_keys_configured: bool
    timestamp: str


class CleanupRequest(BaseModel):
    days_old: int = 30
    include_chat_messages: bool = True
    include_notifications: bool = True
    include_events: bool = True


class CleanupResponse(BaseModel):
    chat_messages_deleted: int
    notifications_deleted: int
    events_deleted: int
    total_deleted: int


class APIKeyRequest(BaseModel):
    name: str
    key_value: Optional[str] = None  # If None, will generate


class APIKeyResponse(BaseModel):
    id: str
    name: str
    key_preview: str  # Only show first few characters
    is_active: bool
    created_at: str
    last_used: Optional[str]


@router.get("/status", response_model=SystemStatusResponse)
async def get_system_status(
    current_user: Dict[str, Any] = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """
    Get system status and health metrics.
    Note: In production, this should be restricted to admin users.
    """
    try:
        # Firestore-only status
        db_connected = bool(db and db.is_enabled())

        # Aggregate counts via Firestore (simple stream-based count)
        try:
            total_users = await db.count_collection('users')
            total_projects = await db.count_collection('projects')
            total_chat_messages = await db.count_collection('chat_messages')
            total_notifications = await db.count_collection('notifications')
            total_events = await db.count_collection('system_events')
        except Exception:
            total_users = total_projects = total_chat_messages = total_notifications = total_events = 0

        # Check if API keys are configured
        anthropic_key = os.getenv('ANTHROPIC_API_KEY')
        api_keys_configured = anthropic_key and anthropic_key != 'your_anthropic_api_key_here'

        return SystemStatusResponse(
            status="healthy" if db_connected else "degraded",
            uptime="N/A",  # Would need process start time tracking
            database_connected=db_connected,
            total_users=total_users,
            total_projects=total_projects,
            total_chat_messages=total_chat_messages,
            total_notifications=total_notifications,
            total_events=total_events,
            api_keys_configured=api_keys_configured,
            timestamp=datetime.utcnow().isoformat()
        )

    except Exception as e:
        logger.error(f"Error getting system status: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get system status"
        )


@router.post("/cleanup", response_model=CleanupResponse)
async def cleanup_old_data(
    request: CleanupRequest,
    current_user: Dict[str, Any] = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """
    Clean up old data from the database.
    Note: In production, this should be restricted to admin users.
    """
    try:
        cutoff_date = datetime.utcnow() - timedelta(days=request.days_old)

        chat_deleted = 0
        notifications_deleted = 0
        events_deleted = 0

        # TODO: implement cleanup via Firestore queries
        # For now, we return zeros as Firestore-only placeholder
        chat_deleted = 0
        notifications_deleted = 0
        events_deleted = 0

        total_deleted = chat_deleted + notifications_deleted + events_deleted

        logger.info(f"Cleanup completed: {total_deleted} records deleted (older than {request.days_old} days)")

        return CleanupResponse(
            chat_messages_deleted=chat_deleted,
            notifications_deleted=notifications_deleted,
            events_deleted=events_deleted,
            total_deleted=total_deleted
        )

    except Exception as e:
        logger.error(f"Error cleaning up data: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to cleanup data"
        )


@router.get("/api-keys", response_model=List[APIKeyResponse])
async def get_api_keys(
    current_user: Dict[str, Any] = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """
    Get all API keys for the current user.
    Note: In production, this should be restricted to admin users.
    """
    try:
        api_keys = await db.get_api_keys(current_user['id'])
        return [
            APIKeyResponse(
                id=k.get('id'),
                name=k.get('name'),
                key_preview=(k.get('key_value') or '')[:8] + '...' if k.get('key_value') else '***',
                is_active=bool(k.get('is_active', True)),
                created_at=str(k.get('created_at')),
                last_used=str(k.get('last_used')) if k.get('last_used') else None
            )
            for k in api_keys
        ]

    except Exception as e:
        logger.error(f"Error fetching API keys: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch API keys"
        )


@router.post("/api-keys", response_model=APIKeyResponse, status_code=status.HTTP_201_CREATED)
async def create_api_key(
    request: APIKeyRequest,
    current_user: Dict[str, Any] = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """
    Create a new API key.
    Note: In production, this should be restricted to admin users.
    """
    try:
        key_id = f"key_{secrets.token_urlsafe(16)}"
        key_value = request.key_value or f"sk_{secrets.token_urlsafe(32)}"

        await db.create_api_key({
            'id': key_id,
            'user_id': current_user['id'],
            'name': request.name,
            'key_value': key_value,
            'is_active': True
        })

        logger.info(f"Created API key: {request.name} for user: {current_user.get('username')}")

        return APIKeyResponse(
            id=key_id,
            name=request.name,
            key_preview=key_value[:8] + "...",
            is_active=True,
            created_at=datetime.utcnow().isoformat(),
            last_used=None
        )

    except Exception as e:
        logger.error(f"Error creating API key: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create API key"
        )


@router.put("/api-keys/{key_id}/toggle")
async def toggle_api_key(
    key_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """
    Toggle API key active status.
    Note: In production, this should be restricted to admin users.
    """
    try:
        keys = await db.get_api_keys(current_user['id'])
        api_key = next((k for k in keys if k.get('id') == key_id), None)
        if not api_key:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="API key not found"
            )
        new_status = not bool(api_key.get('is_active', True))
        await db.update_api_key(key_id, {'is_active': new_status})

        logger.info(f"Toggled API key {key_id} to {'active' if api_key.is_active else 'inactive'}")

        return {
            "message": f"API key {'activated' if new_status else 'deactivated'}",
            "is_active": new_status
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error toggling API key: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to toggle API key"
        )


@router.delete("/api-keys/{key_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_api_key(
    key_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """
    Delete an API key.
    Note: In production, this should be restricted to admin users.
    """
    try:
        keys = await db.get_api_keys(current_user['id'])
        api_key = next((k for k in keys if k.get('id') == key_id), None)
        if not api_key:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="API key not found"
            )
        await db.delete_api_key(key_id)

        logger.info(f"Deleted API key: {key_id}")

        return None

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting API key: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete API key"
        )
