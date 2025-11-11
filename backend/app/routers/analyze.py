"""
Code analysis router.

This module provides endpoints for analyzing code quality, complexity,
and generating AI-powered improvement suggestions.
"""

from fastapi import APIRouter, HTTPException, status
from app.models.schemas import (
    AnalyzeRequest,
    AnalyzeResponse,
    ErrorResponse
)
from app.services.code_analyzer import CodeAnalyzer
from app.services.claude_service import ClaudeService
from app.utils.logger import get_logger

router = APIRouter()
logger = get_logger(__name__)

# Initialize services
code_analyzer = CodeAnalyzer()
claude_service = ClaudeService()


@router.post(
    "/",
    response_model=AnalyzeResponse,
    responses={
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def analyze_code(request: AnalyzeRequest):
    """
    Analyze code for complexity, issues, and improvement suggestions.

    This endpoint performs static analysis on the provided code and uses
    AI to generate contextual suggestions for improvement.

    Args:
        request: AnalyzeRequest containing code and context

    Returns:
        AnalyzeResponse with complexity metrics, issues, and suggestions

    Raises:
        HTTPException: If analysis fails
    """
    try:
        logger.info(f"Analyzing code ({len(request.code)} characters)")

        # Perform static code analysis
        complexity_metrics = code_analyzer.calculate_complexity(
            code=request.code,
            language=request.context.language if request.context else "python"
        )

        # Detect code issues and smells
        issues = code_analyzer.detect_issues(
            code=request.code,
            language=request.context.language if request.context else "python"
        )

        # Separate security concerns
        security_concerns = [
            issue for issue in issues
            if issue.severity == "error" or "security" in issue.message.lower()
        ]

        # Get AI suggestions if requested
        suggestions = []
        if request.include_suggestions:
            try:
                ai_suggestions = await claude_service.get_analysis_suggestions(
                    code=request.code,
                    complexity=complexity_metrics,
                    issues=issues,
                    context=request.context
                )
                suggestions = ai_suggestions
            except Exception as e:
                logger.warning(f"Failed to get AI suggestions: {e}")
                suggestions = ["AI suggestions temporarily unavailable"]

        # Estimate refactoring time based on complexity and issues
        estimated_time = code_analyzer.estimate_refactor_time(
            complexity_metrics=complexity_metrics,
            issue_count=len(issues)
        )

        response = AnalyzeResponse(
            complexity=complexity_metrics,
            issues=issues,
            suggestions=suggestions,
            security_concerns=security_concerns,
            estimated_refactor_time=estimated_time
        )

        logger.info(f"Analysis completed: {len(issues)} issues found")
        return response

    except ValueError as e:
        logger.error(f"Validation error in analyze_code: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error in analyze_code: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to analyze code"
        )


@router.post("/quick")
async def quick_analyze(code: str, language: str = "python"):
    """
    Quick code analysis without AI suggestions.

    Provides fast complexity metrics and basic issue detection
    without waiting for AI-powered suggestions.

    Args:
        code: Source code to analyze
        language: Programming language (default: python)

    Returns:
        dict: Quick analysis results

    Raises:
        HTTPException: If analysis fails
    """
    try:
        logger.info(f"Quick analyzing code ({len(code)} characters)")

        complexity_metrics = code_analyzer.calculate_complexity(
            code=code,
            language=language
        )

        issues = code_analyzer.detect_issues(
            code=code,
            language=language
        )

        return {
            "complexity": complexity_metrics,
            "issue_count": len(issues),
            "critical_issues": len([i for i in issues if i.severity == "error"])
        }

    except Exception as e:
        logger.error(f"Error in quick_analyze: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to perform quick analysis"
        )
