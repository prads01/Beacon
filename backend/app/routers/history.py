"""
Refactoring History Router

This router provides endpoints for retrieving refactoring history
stored in Firebase Firestore.
"""

from fastapi import APIRouter, HTTPException, Query, status
from typing import Optional, List

from app.services.firebase_service import get_firebase_service
from app.models.schemas import (
    RefactoringHistoryEntry,
    HistoryStatsResponse,
    ErrorResponse
)
from app.utils.logger import get_logger

router = APIRouter()
logger = get_logger(__name__)

# Get Firebase service instance
firebase_service = get_firebase_service()


@router.get(
    "/",
    response_model=List[RefactoringHistoryEntry],
    responses={
        500: {"model": ErrorResponse},
        503: {"model": ErrorResponse}
    }
)
async def get_history(
    limit: int = Query(100, ge=1, le=1000, description="Maximum entries to return"),
    language: Optional[str] = Query(None, description="Filter by programming language"),
    goal: Optional[str] = Query(None, description="Filter by refactoring goal"),
    min_confidence: Optional[float] = Query(None, ge=0, le=1, description="Minimum confidence score")
):
    """
    Retrieve refactoring history with optional filters.

    Query Parameters:
        - limit: Maximum number of entries (default: 100, max: 1000)
        - language: Filter by programming language (e.g., "python", "javascript")
        - goal: Filter by refactoring goal (e.g., "performance", "readability")
        - min_confidence: Filter by minimum confidence score (0-1)

    Returns:
        List of refactoring history entries
    """
    try:
        if not firebase_service.is_enabled():
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Firebase storage is not enabled. Set FIREBASE_SERVICE_ACCOUNT_KEY in .env"
            )

        logger.info(f"Fetching history: limit={limit}, language={language}, goal={goal}")

        entries = await firebase_service.get_all_refactorings(
            limit=limit,
            language=language,
            goal=goal,
            min_confidence=min_confidence
        )

        return entries

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching history: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve history: {str(e)}"
        )


@router.get(
    "/{doc_id}",
    response_model=RefactoringHistoryEntry,
    responses={
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
        503: {"model": ErrorResponse}
    }
)
async def get_history_entry(doc_id: str):
    """
    Retrieve a specific refactoring entry by ID.

    Args:
        doc_id: Firebase document ID

    Returns:
        Refactoring history entry
    """
    try:
        if not firebase_service.is_enabled():
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Firebase storage is not enabled. Set FIREBASE_SERVICE_ACCOUNT_KEY in .env"
            )

        logger.info(f"Fetching entry: {doc_id}")

        entry = await firebase_service.get_refactoring(doc_id)

        if entry is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Refactoring entry not found: {doc_id}"
            )

        return entry

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching entry {doc_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve entry: {str(e)}"
        )


@router.get(
    "/file/{file_path:path}",
    response_model=List[RefactoringHistoryEntry],
    responses={
        500: {"model": ErrorResponse},
        503: {"model": ErrorResponse}
    }
)
async def get_history_by_file(
    file_path: str,
    limit: int = Query(50, ge=1, le=500, description="Maximum entries to return")
):
    """
    Retrieve refactoring history for a specific file.

    Args:
        file_path: File path to search for
        limit: Maximum number of entries

    Returns:
        List of refactoring entries for the file
    """
    try:
        if not firebase_service.is_enabled():
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Firebase storage is not enabled. Set FIREBASE_SERVICE_ACCOUNT_KEY in .env"
            )

        logger.info(f"Fetching history for file: {file_path}")

        entries = await firebase_service.get_refactorings_by_file(
            file_path=file_path,
            limit=limit
        )

        return entries

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching file history: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve file history: {str(e)}"
        )


@router.get(
    "/stats/overview",
    response_model=HistoryStatsResponse,
    responses={
        500: {"model": ErrorResponse}
    }
)
async def get_history_stats():
    """
    Get overall statistics from refactoring history.

    Returns:
        Statistics including:
        - Total refactorings
        - Average confidence score
        - Language distribution
        - Goal distribution
    """
    try:
        logger.info("Fetching history statistics")

        stats = await firebase_service.get_statistics()

        return stats

    except Exception as e:
        logger.error(f"Error fetching statistics: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve statistics: {str(e)}"
        )


@router.delete(
    "/{doc_id}",
    responses={
        200: {"description": "Entry deleted successfully"},
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
        503: {"model": ErrorResponse}
    }
)
async def delete_history_entry(doc_id: str):
    """
    Delete a specific refactoring entry.

    Args:
        doc_id: Firebase document ID

    Returns:
        Success message
    """
    try:
        if not firebase_service.is_enabled():
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Firebase storage is not enabled. Set FIREBASE_SERVICE_ACCOUNT_KEY in .env"
            )

        logger.info(f"Deleting entry: {doc_id}")

        # Check if entry exists first
        entry = await firebase_service.get_refactoring(doc_id)
        if entry is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Refactoring entry not found: {doc_id}"
            )

        # Delete the entry
        success = await firebase_service.delete_refactoring(doc_id)

        if success:
            return {"message": f"Entry {doc_id} deleted successfully"}
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to delete entry"
            )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting entry {doc_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete entry: {str(e)}"
        )


@router.get(
    "/search/similar",
    response_model=List[RefactoringHistoryEntry],
    responses={
        500: {"model": ErrorResponse},
        503: {"model": ErrorResponse}
    }
)
async def search_similar_code(
    code: str = Query(..., min_length=10, description="Code snippet to search for"),
    limit: int = Query(10, ge=1, le=50, description="Maximum results")
):
    """
    Search for refactorings with similar code.

    Args:
        code: Code snippet to search for
        limit: Maximum number of results

    Returns:
        List of similar refactoring entries
    """
    try:
        if not firebase_service.is_enabled():
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Firebase storage is not enabled. Set FIREBASE_SERVICE_ACCOUNT_KEY in .env"
            )

        logger.info(f"Searching for similar code (length: {len(code)})")

        entries = await firebase_service.search_by_code_similarity(
            code_snippet=code,
            limit=limit
        )

        return entries

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error searching similar code: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to search similar code: {str(e)}"
        )
