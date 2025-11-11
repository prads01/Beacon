"""
Benchmarking router.

This module provides endpoints for running performance benchmarks
and comparing code execution metrics.
"""

from fastapi import APIRouter, HTTPException, status, BackgroundTasks
from typing import List
from datetime import datetime
import uuid

from app.models.schemas import (
    BenchmarkRequest,
    BenchmarkResult,
    ErrorResponse
)
from app.services.benchmark_runner import BenchmarkRunner
from app.utils.logger import get_logger

router = APIRouter()
logger = get_logger(__name__)

# Initialize benchmark runner
benchmark_runner = BenchmarkRunner()

# In-memory storage for benchmark results (use database in production)
benchmark_results: dict[str, BenchmarkResult] = {}


@router.post(
    "/",
    response_model=BenchmarkResult,
    responses={
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def run_benchmark(request: BenchmarkRequest):
    """
    Run performance benchmark comparing original and refactored code.

    This endpoint executes both code versions multiple times and measures
    execution time, memory usage, and CPU utilization.

    Args:
        request: BenchmarkRequest with code to benchmark

    Returns:
        BenchmarkResult with performance metrics and comparison

    Raises:
        HTTPException: If benchmark execution fails
    """
    try:
        logger.info(f"Starting benchmark with {request.iterations} iterations")

        # Generate unique benchmark ID
        benchmark_id = str(uuid.uuid4())

        # Run benchmark on original code
        original_metrics = await benchmark_runner.run_benchmark(
            code=request.original_code,
            iterations=request.iterations,
            language=request.context.language if request.context else "python",
            test_input=request.test_input
        )

        # Run benchmark on refactored code
        refactored_metrics = await benchmark_runner.run_benchmark(
            code=request.refactored_code,
            iterations=request.iterations,
            language=request.context.language if request.context else "python",
            test_input=request.test_input
        )

        # Calculate comparison metrics
        comparison = benchmark_runner.compare_metrics(
            original=original_metrics,
            refactored=refactored_metrics
        )

        # Create result object
        result = BenchmarkResult(
            id=benchmark_id,
            original_metrics=original_metrics,
            refactored_metrics=refactored_metrics,
            comparison=comparison,
            timestamp=datetime.utcnow(),
            iterations=request.iterations,
            status="completed"
        )

        # Store result
        benchmark_results[benchmark_id] = result

        logger.info(f"Benchmark completed: {benchmark_id}, speedup: {comparison.speedup_factor}x")
        return result

    except ValueError as e:
        logger.error(f"Validation error in run_benchmark: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error in run_benchmark: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to run benchmark"
        )


@router.get(
    "/{benchmark_id}",
    response_model=BenchmarkResult,
    responses={
        404: {"model": ErrorResponse}
    }
)
async def get_benchmark(benchmark_id: str):
    """
    Retrieve a specific benchmark result by ID.

    Args:
        benchmark_id: Unique benchmark identifier

    Returns:
        BenchmarkResult for the specified ID

    Raises:
        HTTPException: If benchmark ID not found
    """
    try:
        logger.info(f"Retrieving benchmark: {benchmark_id}")

        if benchmark_id not in benchmark_results:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Benchmark {benchmark_id} not found"
            )

        return benchmark_results[benchmark_id]

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in get_benchmark: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve benchmark"
        )


@router.get(
    "/",
    response_model=List[BenchmarkResult],
)
async def list_benchmarks(limit: int = 10, offset: int = 0):
    """
    List all benchmark results with pagination.

    Args:
        limit: Maximum number of results to return (default: 10)
        offset: Number of results to skip (default: 0)

    Returns:
        List of BenchmarkResult objects
    """
    try:
        logger.info(f"Listing benchmarks (limit={limit}, offset={offset})")

        # Sort by timestamp (newest first)
        sorted_results = sorted(
            benchmark_results.values(),
            key=lambda x: x.timestamp,
            reverse=True
        )

        # Apply pagination
        paginated_results = sorted_results[offset:offset + limit]

        return paginated_results

    except Exception as e:
        logger.error(f"Error in list_benchmarks: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list benchmarks"
        )


@router.delete("/{benchmark_id}")
async def delete_benchmark(benchmark_id: str):
    """
    Delete a specific benchmark result.

    Args:
        benchmark_id: Unique benchmark identifier

    Returns:
        dict: Deletion confirmation

    Raises:
        HTTPException: If benchmark ID not found
    """
    try:
        logger.info(f"Deleting benchmark: {benchmark_id}")

        if benchmark_id not in benchmark_results:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Benchmark {benchmark_id} not found"
            )

        del benchmark_results[benchmark_id]

        return {"message": f"Benchmark {benchmark_id} deleted successfully"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in delete_benchmark: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete benchmark"
        )
