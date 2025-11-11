"""
Code refactoring router.

This module provides endpoints for AI-powered code refactoring
with various goals and strategies.
"""

from fastapi import APIRouter, HTTPException, status, BackgroundTasks
import time
import psutil
from app.models.schemas import (
    RefactorRequest,
    RefactorResponse,
    ErrorResponse
)
from app.services.claude_service import ClaudeService
from app.services.code_analyzer import CodeAnalyzer
from app.services.refactor_engine import RefactorEngine, ReActRefactorer
from app.services.rag_service import RAGService
from app.services.benchmark import benchmark_async_call
from app.services.rag_pipeline import RAGPipeline
from app.utils.logger import get_logger

router = APIRouter()
logger = get_logger(__name__)

# Initialize services
claude_service = ClaudeService()
code_analyzer = CodeAnalyzer()
refactor_engine = RefactorEngine()
rag_service = RAGService()
rag_pipeline = RAGPipeline()
react_refactorer = ReActRefactorer(claude_service=claude_service, rag_service=rag_service)

# Module start time for simple uptime
START_TIME = time.time()


@router.post(
    "/",
    response_model=RefactorResponse,
    responses={
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def refactor_code(request: RefactorRequest, background_tasks: BackgroundTasks):
    """
    Refactor code using AI with specified goal.

    This endpoint analyzes the provided code, retrieves relevant patterns
    from the RAG system, and uses Claude to generate improved code.

    Args:
        request: RefactorRequest with code and refactoring parameters

    Returns:
        RefactorResponse with refactored code and metrics

    Raises:
        HTTPException: If refactoring fails
    """
    try:
        logger.info(f"Refactoring code with goal: {request.goal}")

        # Calculate complexity metrics for original code
        language = request.context.language if request.context else "python"
        complexity_before = code_analyzer.calculate_complexity(
            code=request.code,
            language=language
        )

        # Retrieve relevant code patterns from RAG
        relevant_patterns = []
        try:
            relevant_patterns = await rag_service.retrieve_patterns(
                code=request.code,
                goal=request.goal,
                language=language
            )
            logger.info(f"Retrieved {len(relevant_patterns)} relevant patterns")
        except Exception as e:
            logger.warning(f"RAG retrieval failed: {e}")
            # Continue without RAG patterns

        # Schedule RAG indexing in background to avoid adding latency
        try:
            background_tasks.add_task(rag_pipeline.index_code, request.code, language)
        except Exception:
            logger.debug("Failed to schedule RAG indexing; continuing")

        # Run the ReAct refactorer and capture performance metrics
        try:
            wrapped = benchmark_async_call(react_refactorer.run(
                code=request.code,
                goal=request.goal,
                context=request.context,
                preserve_functionality=request.preserve_functionality,
                apply_best_practices=request.apply_best_practices
            ))

            wrapped_result = await wrapped
            refactoring_result = wrapped_result.get("result")
            perf_metrics = wrapped_result.get("metrics")

        except Exception as e:
            logger.error(f"Refactor execution failed: {e}")
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

        # Calculate complexity metrics for refactored code
        complexity_after = code_analyzer.calculate_complexity(
            code=refactoring_result["refactored_code"],
            language=language
        )

        # Validate refactored code
        validation_result = refactor_engine.validate_refactoring(
            original_code=request.code,
            refactored_code=refactoring_result["refactored_code"],
            language=language,
            preserve_functionality=request.preserve_functionality
        )

        if not validation_result["is_valid"]:
            logger.warning(f"Refactoring validation failed: {validation_result['errors']}")
            # Return original code with warning
            refactoring_result["refactored_code"] = request.code
            refactoring_result["changes_made"].append(
                "WARNING: Refactoring validation failed, returning original code"
            )
            complexity_after = complexity_before

        # Build response
        response = RefactorResponse(
            original_code=request.code,
            refactored_code=refactoring_result["refactored_code"],
            changes_made=refactoring_result["changes_made"],
            explanation=refactoring_result["explanation"],
            complexity_before=complexity_before,
            complexity_after=complexity_after,
            confidence_score=refactoring_result.get("confidence_score", 0.8),
            benchmark_metrics=perf_metrics
        )

        logger.info(f"Refactoring completed with confidence: {response.confidence_score}")
        return response

    except ValueError as e:
        logger.error(f"Validation error in refactor_code: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error in refactor_code: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to refactor code"
        )


@router.post("/preview")
async def preview_refactoring(request: RefactorRequest):
    """
    Preview refactoring changes without full analysis.

    Provides a quick preview of potential changes without running
    full complexity analysis or validation.

    Args:
        request: RefactorRequest with code and parameters

    Returns:
        dict: Preview of refactoring changes

    Raises:
        HTTPException: If preview generation fails
    """
    try:
        logger.info(f"Generating refactoring preview for goal: {request.goal}")

        # Generate quick refactoring preview
        preview = await claude_service.preview_refactoring(
            code=request.code,
            goal=request.goal,
            context=request.context
        )

        return {
            "preview": preview,
            "goal": request.goal,
            "estimated_changes": len(preview.get("suggested_changes", []))
        }

    except Exception as e:
        logger.error(f"Error in preview_refactoring: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate refactoring preview"
        )



@router.get("/health")
async def health():
    """Simple healthcheck returning uptime and memory usage."""
    try:
        uptime = time.time() - START_TIME
        proc = psutil.Process()
        mem = proc.memory_info().rss / (1024 * 1024)
        return {"status": "ok", "uptime_seconds": round(uptime, 2), "memory_mb": round(mem, 3)}
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Health check failed")
