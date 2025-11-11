"""
Unified Database Connection using Firebase Firestore.

This module replaces SQLite/PostgreSQL with Firebase Firestore
for a cloud-based, scalable database solution.
"""

from app.services.firestore_service import get_firestore_service, FirestoreService
from app.utils.logger import get_logger

logger = get_logger(__name__)


def init_db():
    """
    Initialize Firestore connection.

    Note: Firestore doesn't require table creation like SQL databases.
    Collections are created automatically when first document is added.
    """
    try:
        firestore = get_firestore_service()
        if firestore.is_enabled():
            logger.info("Firestore database initialized successfully")
        else:
            logger.warning("Firestore not enabled - check FIREBASE_SERVICE_ACCOUNT_KEY in .env")
    except Exception as e:
        logger.error(f"Failed to initialize Firestore: {e}")
        raise


def get_db() -> FirestoreService:
    """
    Get Firestore service instance.

    Usage:
        @app.get("/")
        async def route(db: FirestoreService = Depends(get_db)):
            user = await db.get_user(user_id)
            ...

    Returns:
        FirestoreService instance
    """
    return get_firestore_service()
