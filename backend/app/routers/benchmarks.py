"""
Benchmarking Router.

Handles benchmark data upload, analysis, and AI-powered insights.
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


# Request/Response Models
class BenchmarkUploadRequest(BaseModel):
    project_id: str
    file_path: str
    function_name: Optional[str] = None
    language: str
    execution_time_before: Optional[float] = None
    execution_time_after: Optional[float] = None
    memory_before: Optional[float] = None
    memory_after: Optional[float] = None
    cpu_usage_before: Optional[float] = None
    cpu_usage_after: Optional[float] = None
    complexity_before: Optional[Dict[str, Any]] = None
    complexity_after: Optional[Dict[str, Any]] = None
    benchmark_type: str = "performance"


class BenchmarkResponse(BaseModel):
    id: str
    project_id: str
    file_path: str
    function_name: Optional[str]
    language: str
    execution_time_before: Optional[float]
    execution_time_after: Optional[float]
    memory_before: Optional[float]
    memory_after: Optional[float]
    performance_improvement: Optional[float]
    created_at: str


class BenchmarkSummaryResponse(BaseModel):
    total_benchmarks: int
    average_improvement: float
    best_improvement: Optional[Dict[str, Any]]
    worst_improvement: Optional[Dict[str, Any]]
    by_language: Dict[str, int]
    by_type: Dict[str, int]


class CompareCodeRequest(BaseModel):
    before_code: str
    after_code: str
    language: str
    context: Optional[str] = None


@router.post("/", response_model=BenchmarkResponse, status_code=status.HTTP_201_CREATED)
async def upload_benchmark_data(
    request: BenchmarkUploadRequest,
    current_user = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """Upload benchmark data for a project."""
    try:
        # Verify project ownership
        project = await db.get_project(request.project_id)
        if not project or project.get('owner_id') != current_user['id']:
            project = None

        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )

        # Calculate performance improvement
        performance_improvement = None
        if request.execution_time_before and request.execution_time_after:
            if request.execution_time_before > 0:
                performance_improvement = (
                    (request.execution_time_before - request.execution_time_after)
                    / request.execution_time_before * 100
                )

        benchmark_id = f"bench_{secrets.token_urlsafe(16)}"

        await db.create_benchmark({
            'id': benchmark_id,
            'project_id': request.project_id,
            'file_path': request.file_path,
            'function_name': request.function_name,
            'language': request.language,
            'execution_time_before': request.execution_time_before,
            'execution_time_after': request.execution_time_after,
            'memory_before': request.memory_before,
            'memory_after': request.memory_after,
            'cpu_usage_before': request.cpu_usage_before,
            'cpu_usage_after': request.cpu_usage_after,
            'performance_improvement': performance_improvement,
            'complexity_before': request.complexity_before,
            'complexity_after': request.complexity_after,
            'benchmark_type': request.benchmark_type
        })

        # TODO: consider incrementing project stats in Firestore transaction
        benchmark = {
            'id': benchmark_id,
            'project_id': request.project_id,
            'file_path': request.file_path,
            'function_name': request.function_name,
            'language': request.language,
            'execution_time_before': request.execution_time_before,
            'execution_time_after': request.execution_time_after,
            'memory_before': request.memory_before,
            'memory_after': request.memory_after,
            'cpu_usage_before': request.cpu_usage_before,
            'cpu_usage_after': request.cpu_usage_after,
            'performance_improvement': performance_improvement,
            'created_at': datetime.utcnow().isoformat()
        }

        project_name = project.get('name') if isinstance(project, dict) else None
        logger.info(f"Uploaded benchmark for {request.file_path} in project {project_name or request.project_id}")

        return BenchmarkResponse(
            id=benchmark['id'],
            project_id=benchmark['project_id'],
            file_path=benchmark['file_path'],
            function_name=benchmark['function_name'],
            language=benchmark['language'],
            execution_time_before=benchmark['execution_time_before'],
            execution_time_after=benchmark['execution_time_after'],
            memory_before=benchmark['memory_before'],
            memory_after=benchmark['memory_after'],
            performance_improvement=benchmark['performance_improvement'],
            created_at=benchmark['created_at']
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading benchmark: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to upload benchmark"
        )


@router.get("/summary", response_model=BenchmarkSummaryResponse)
async def get_benchmark_summary(
    project_id: Optional[str] = None,
    current_user = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """Get benchmark summary statistics."""
    try:
        # Get user's projects
        projects = await db.get_user_projects(current_user['id'])
        project_ids = [p['id'] for p in projects]

        # Filter by specific project if provided
        if project_id and project_id not in project_ids:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )
        benchmarks = await db.get_benchmarks_for_projects(
            [project_id] if project_id else project_ids
        )

        if not benchmarks:
            return BenchmarkSummaryResponse(
                total_benchmarks=0,
                average_improvement=0.0,
                best_improvement=None,
                worst_improvement=None,
                by_language={},
                by_type={}
            )

        # Calculate statistics
        improvements = [b.get('performance_improvement') for b in benchmarks if b.get('performance_improvement') is not None]
        avg_improvement = sum(improvements) / len(improvements) if improvements else 0.0

        # Find best and worst
        best_bench = max(benchmarks, key=lambda b: b.get('performance_improvement') or 0)
        worst_bench = min(benchmarks, key=lambda b: b.get('performance_improvement') or 0)

        best_improvement = {
            "file_path": best_bench.get('file_path'),
            "improvement": best_bench.get('performance_improvement')
        }

        worst_improvement = {
            "file_path": worst_bench.get('file_path'),
            "improvement": worst_bench.get('performance_improvement')
        }

        # Group by language
        by_language = {}
        for bench in benchmarks:
            lang = bench.get('language')
            by_language[lang] = by_language.get(lang, 0) + 1

        # Group by type
        by_type = {}
        for bench in benchmarks:
            btype = bench.get('benchmark_type', 'performance')
            by_type[btype] = by_type.get(btype, 0) + 1

        return BenchmarkSummaryResponse(
            total_benchmarks=len(benchmarks),
            average_improvement=avg_improvement,
            best_improvement=best_improvement,
            worst_improvement=worst_improvement,
            by_language=by_language,
            by_type=by_type
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting benchmark summary: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get benchmark summary"
        )


@router.get("/file/{file_path:path}", response_model=List[BenchmarkResponse])
async def get_file_benchmarks(
    file_path: str,
    project_id: Optional[str] = None,
    current_user = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """Get all benchmarks for a specific file."""
    try:
        # Get user's projects
        projects = await db.get_user_projects(current_user['id'])
        project_ids = [p['id'] for p in projects]
        targets = [project_id] if project_id else project_ids
        benchmarks = await db.get_benchmarks_by_file(targets, file_path)

        return [
            BenchmarkResponse(
                id=b.get('id'),
                project_id=b.get('project_id'),
                file_path=b.get('file_path'),
                function_name=b.get('function_name'),
                language=b.get('language'),
                execution_time_before=b.get('execution_time_before'),
                execution_time_after=b.get('execution_time_after'),
                memory_before=b.get('memory_before'),
                memory_after=b.get('memory_after'),
                performance_improvement=b.get('performance_improvement'),
                created_at=str(b.get('created_at'))
            )
            for b in benchmarks
        ]

    except Exception as e:
        logger.error(f"Error getting file benchmarks: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get file benchmarks"
        )


@router.post("/insights")
async def generate_benchmark_insights(
    project_id: str,
    current_user = Depends(get_current_user_dep),
    db = Depends(get_db)
):
    """Generate AI insights about benchmark data using Claude."""
    try:
        project = await db.get_project(project_id)
        if not project or project.get('owner_id') != current_user['id']:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )

        benchmarks = await db.get_benchmarks_for_projects([project_id])
        if not benchmarks:
            return {
                "insight": "No benchmark data available yet. Start refactoring code to see performance improvements!",
                "stats": {}
            }

        improvements = [
            b.get('performance_improvement')
            for b in benchmarks
            if isinstance(b.get('performance_improvement'), (int, float))
        ]
        avg_improvement = (sum(improvements) / len(improvements)) if improvements else 0.0

        files_benchmarked = len({
            b.get('file_path')
            for b in benchmarks
            if b.get('file_path')
        })

        best_bench = max(
            benchmarks,
            key=lambda b: b.get('performance_improvement') if isinstance(b.get('performance_improvement'), (int, float)) else float('-inf')
        )
        best_file = best_bench.get('file_path') or "unknown"
        best_improvement = best_bench.get('performance_improvement') or 0.0

        top_entries = []
        for bench in sorted(
            benchmarks,
            key=lambda b: b.get('performance_improvement') or 0,
            reverse=True
        )[:10]:
            improvement = bench.get('performance_improvement')
            improvement_str = f"{improvement:.1f}%" if isinstance(improvement, (int, float)) else "N/A"
            top_entries.append(f"- {bench.get('file_path', 'unknown')}: {improvement_str} improvement")

        prompt = f"""
Analyze this benchmark data and provide actionable insights:

Project: {project.get('name', project_id)}
Total Benchmarks: {len(benchmarks)}
Files Benchmarked: {files_benchmarked}
Average Performance Improvement: {avg_improvement:.1f}%
Best Improvement: {best_file} ({best_improvement:.1f}%)

Benchmark Details:
{chr(10).join(top_entries)}

Provide:
1. Overall assessment of performance improvements
2. Patterns in successful optimizations
3. Recommendations for further improvements
4. Potential bottlenecks to investigate
"""

        insight = await claude_service.generate_text(prompt, max_tokens=600)

        return {
            "project_name": project.get('name', project_id),
            "insight": insight,
            "stats": {
                "total_benchmarks": len(benchmarks),
                "average_improvement": avg_improvement,
                "files_benchmarked": files_benchmarked,
                "best_file": best_file,
                "best_improvement": best_improvement
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating benchmark insights: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate insights"
        )


@router.post("/compare")
async def compare_code_performance(
    request: CompareCodeRequest,
    current_user = Depends(get_current_user_dep)
):
    """Compare code performance using Claude AI analysis."""
    try:
        # Generate comparison using Claude
        prompt = f"""
        Analyze and compare these two code versions for performance:

        BEFORE CODE ({request.language}):
        ```{request.language}
        {request.before_code}
        ```

        AFTER CODE ({request.language}):
        ```{request.language}
        {request.after_code}
        ```

        {f'Context: {request.context}' if request.context else ''}

        Provide:
        1. Performance Analysis: Compare time complexity (Big O)
        2. Memory Analysis: Compare space complexity
        3. Key Improvements: What specific changes improved performance
        4. Estimated Impact: Rough estimate of performance gain
        5. Potential Issues: Any new problems introduced
        """

        analysis = await claude_service.generate_text(prompt, max_tokens=800)

        return {
            "comparison": analysis,
            "language": request.language,
            "analyzed_at": datetime.utcnow().isoformat()
        }

    except Exception as e:
        logger.error(f"Error comparing code: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to compare code"
        )
