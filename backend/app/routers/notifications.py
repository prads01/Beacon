"""
Notifications Router.

Handles user notifications, creation, retrieval, and read status.
"""

import secrets
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional, List, Dict, Any

from app.database.database import get_db
from app.routers.auth import get_current_user_dep
from app.utils.logger import get_logger

router = APIRouter()
logger = get_logger(__name__)


# Request/Response Models
class SendNotificationRequest(BaseModel):
    title: str
    message: str
    type: str = "info"  # info, success, warning, error
    link: Optional[str] = None


class NotificationResponse(BaseModel):
    id: str
    user_id: str
    title: str
    message: str
    type: str
    link: Optional[str]
    is_read: bool
    created_at: str


@router.post("/", response_model=NotificationResponse, status_code=status.HTTP_201_CREATED)
async def send_notification(
    request: SendNotificationRequest,
    current_user: Dict[str, Any] = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """Send a notification to the current user."""
    try:
        notification_id = f"notif_{secrets.token_urlsafe(16)}"

        await db.create_notification({
            'id': notification_id,
            'user_id': current_user['id'],
            'title': request.title,
            'message': request.message,
            'type': request.type,
            'action_url': request.link,
            'is_read': False
        })
        # Fetch back
        notifications = await db.get_notifications(current_user['id'], unread_only=False, limit=1)
        notification = notifications[0] if notifications else {
            'id': notification_id,
            'user_id': current_user['id'],
            'title': request.title,
            'message': request.message,
            'type': request.type,
            'action_url': request.link,
            'is_read': False,
            'created_at': datetime.utcnow().isoformat()
        }

        logger.info(f"Created notification for user: {current_user.username}")

        return NotificationResponse(
            id=notification.get('id'),
            user_id=notification.get('user_id'),
            title=notification.get('title'),
            message=notification.get('message'),
            type=notification.get('type'),
            link=notification.get('action_url'),
            is_read=notification.get('is_read', False),
            created_at=str(notification.get('created_at'))
        )

    except Exception as e:
        logger.error(f"Error creating notification: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create notification"
        )


@router.get("/", response_model=List[NotificationResponse])
async def get_notifications(
    unread_only: bool = False,
    limit: int = 50,
    current_user: Dict[str, Any] = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """Get notifications for the current user."""
    try:
        notifications = await db.get_notifications(current_user['id'], unread_only=unread_only, limit=limit)

        return [
            NotificationResponse(
                id=n.get('id'),
                user_id=n.get('user_id'),
                title=n.get('title'),
                message=n.get('message'),
                type=n.get('type'),
                link=n.get('action_url'),
                is_read=n.get('is_read', False),
                created_at=str(n.get('created_at'))
            )
            for n in notifications
        ]

    except Exception as e:
        logger.error(f"Error fetching notifications: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch notifications"
        )


@router.put("/{notification_id}/read")
async def mark_notification_read(
    notification_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """Mark a notification as read."""
    try:
        # Firestore-backed update
        updated = await db.update_notification(notification_id, {'is_read': True})
        if not updated:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found")

        logger.info(f"Marked notification {notification_id} as read")

        return {"message": "Notification marked as read"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error marking notification as read: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to mark notification as read"
        )


@router.put("/read-all")
async def mark_all_notifications_read(
    current_user: Dict[str, Any] = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """Mark all notifications as read for the current user."""
    try:
        await db.mark_all_notifications_read(current_user['id'])

        logger.info(f"Marked all notifications as read for user: {current_user.username}")

        return {"message": "All notifications marked as read"}

    except Exception as e:
        logger.error(f"Error marking all notifications as read: {e}", exc_info=True)
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to mark all notifications as read"
        )


@router.delete("/{notification_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_notification(
    notification_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """Delete a notification."""
    try:
        ok = await db.delete_notification(notification_id)
        if not ok:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found")

        logger.info(f"Deleted notification: {notification_id}")

        return None

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting notification: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete notification"
        )
