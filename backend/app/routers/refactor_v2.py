"""
SIMPLIFIED Refactoring Router - Uses Continuous Refactor Service

This version links all functionalities together through a single service:
- Claude API (refactoring)
- RAG Pipeline (pattern retrieval + auto-indexing)
- ReAct Loop (intelligent decision making)
- Benchmarking (performance validation)
- Code Analysis (complexity tracking)

Everything runs automatically for every request.
"""

from fastapi import APIRouter, HTTPException, status
import time
import psutil

from app.models.schemas import (
    RefactorRequest,
    RefactorResponse,
    ErrorResponse
)
from app.services.continuous_refactor import get_continuous_refactor_service
from app.utils.logger import get_logger

router = APIRouter()
logger = get_logger(__name__)

# Get the unified continuous refactor service
# This service links everything together automatically
continuous_refactor = get_continuous_refactor_service()

# Module start time
START_TIME = time.time()


@router.post(
    "/",
    response_model=RefactorResponse,
    responses={
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def refactor_code(request: RefactorRequest):
    """
    Refactor code using the continuous refactoring service.

    This endpoint automatically:
    1. Analyzes code complexity
    2. Retrieves similar patterns from RAG
    3. Runs Claude API with ReAct loop
    4. Validates refactored code
    5. Auto-indexes code chunks (background)
    6. Optionally benchmarks performance

    All functionalities are linked and run automatically!

    Args:
        request: RefactorRequest with code and parameters

    Returns:
        RefactorResponse with refactored code and all metrics

    Raises:
        HTTPException: If refactoring fails
    """
    try:
        logger.info(f"🚀 Starting continuous refactoring: {request.goal}")

        # Use the unified service - it handles everything!
        result = await continuous_refactor.process_code(
            code=request.code,
            goal=request.goal,
            context=request.context,
            auto_index=True,  # ← Auto-indexes code chunks
            auto_benchmark=False,  # ← Set to True for benchmarking
            preserve_functionality=request.preserve_functionality,
            apply_best_practices=request.apply_best_practices
        )

        # Build response
        response = RefactorResponse(
            original_code=result["original_code"],
            refactored_code=result["refactored_code"],
            changes_made=result["changes_made"],
            explanation=result["explanation"],
            complexity_before=result["complexity_before"],
            complexity_after=result["complexity_after"],
            confidence_score=result["confidence_score"],
            benchmark_metrics=result.get("benchmark_metrics")
        )

        logger.info(f"✅ Refactoring complete - Confidence: {result['confidence_score']:.0%}")
        logger.info(f"   Indexed: {result['indexed_chunks']} chunks")
        logger.info(f"   RAG patterns: {result['rag_patterns_used']}")

        return response

    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error in refactor_code: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to refactor code: {str(e)}"
        )


@router.post("/analyze")
async def analyze_code(request: RefactorRequest):
    """
    Analyze code and suggest if refactoring is needed.

    This is a lightweight endpoint that determines if refactoring
    would be beneficial without actually refactoring.

    Returns:
        Analysis with suggestions and recommended goals
    """
    try:
        logger.info("🔍 Analyzing code for refactoring suggestions...")

        result = await continuous_refactor.analyze_and_suggest(
            code=request.code,
            context=request.context
        )

        return {
            "should_refactor": result["should_refactor"],
            "complexity": result["complexity"],
            "issues": result["issues"],
            "suggestions": result["suggestions"],
            "recommended_goals": result["recommended_goals"]
        }

    except Exception as e:
        logger.error(f"Error in analyze_code: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to analyze code: {str(e)}"
        )


@router.get("/stats")
async def get_stats():
    """Get refactoring statistics."""
    try:
        stats = continuous_refactor.get_statistics()
        return stats

    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get statistics"
        )


@router.get("/health")
async def health():
    """Health check with service status."""
    try:
        uptime = time.time() - START_TIME
        proc = psutil.Process()
        mem = proc.memory_info().rss / (1024 * 1024)

        # Check if all services are initialized
        services_status = {
            "claude_api": continuous_refactor.claude_service is not None,
            "rag_service": continuous_refactor.rag_service is not None,
            "code_analyzer": continuous_refactor.code_analyzer is not None,
            "refactor_engine": continuous_refactor.refactor_engine is not None,
            "react_refactorer": continuous_refactor.react_refactorer is not None,
        }

        all_healthy = all(services_status.values())

        return {
            "status": "ok" if all_healthy else "degraded",
            "uptime_seconds": round(uptime, 2),
            "memory_mb": round(mem, 3),
            "services": services_status,
            "refactorings_processed": len(continuous_refactor.refactoring_history)
        }

    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Health check failed"
        )
