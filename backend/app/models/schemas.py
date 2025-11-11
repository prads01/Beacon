"""
Pydantic schemas for request/response validation.

This module defines all the data models used throughout the Beacon API
for validating incoming requests and structuring responses.
"""

from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class LanguageEnum(str, Enum):
    """Supported programming languages."""
    PYTHON = "python"
    JAVASCRIPT = "javascript"
    TYPESCRIPT = "typescript"
    JAVA = "java"
    CPP = "cpp"
    CSHARP = "csharp"


class RefactoringGoalEnum(str, Enum):
    """Available refactoring goals."""
    PERFORMANCE = "performance"
    READABILITY = "readability"
    MAINTAINABILITY = "maintainability"
    SECURITY = "security"
    BEST_PRACTICES = "best_practices"


class CodeContext(BaseModel):
    """
    Context information for code analysis.

    Attributes:
        file_path: Optional path to the source file
        language: Programming language of the code
        dependencies: List of external dependencies
        framework: Framework used (if any)
    """
    file_path: Optional[str] = Field(None, description="Path to the source file")
    language: LanguageEnum = Field(..., description="Programming language")
    dependencies: List[str] = Field(default_factory=list, description="External dependencies")
    framework: Optional[str] = Field(None, description="Framework used")


class ComplexityMetrics(BaseModel):
    """
    Code complexity metrics.

    Attributes:
        cyclomatic_complexity: Cyclomatic complexity score
        cognitive_complexity: Cognitive complexity score
        lines_of_code: Total lines of code
        maintainability_index: Maintainability index (0-100)
    """
    cyclomatic_complexity: float = Field(..., description="Cyclomatic complexity")
    cognitive_complexity: float = Field(..., description="Cognitive complexity")
    lines_of_code: int = Field(..., description="Total lines of code")
    maintainability_index: float = Field(..., ge=0, le=100, description="Maintainability index")


class AnalyzeRequest(BaseModel):
    """
    Request model for code analysis.

    Attributes:
        code: Source code to analyze
        context: Optional context information
        include_suggestions: Whether to include improvement suggestions
    """
    code: str = Field(..., min_length=1, description="Source code to analyze")
    context: Optional[CodeContext] = Field(None, description="Code context")
    include_suggestions: bool = Field(True, description="Include AI suggestions")

    @validator('code')
    def code_not_empty(cls, v):
        """Validate that code is not just whitespace."""
        if not v.strip():
            raise ValueError('Code cannot be empty or whitespace only')
        return v


class Issue(BaseModel):
    """
    Code issue or smell detected.

    Attributes:
        severity: Severity level (error, warning, info)
        message: Description of the issue
        line_number: Line number where issue occurs
        suggestion: Suggested fix
    """
    severity: str = Field(..., description="Severity level")
    message: str = Field(..., description="Issue description")
    line_number: Optional[int] = Field(None, description="Line number")
    suggestion: Optional[str] = Field(None, description="Suggested fix")


class AnalyzeResponse(BaseModel):
    """
    Response model for code analysis.

    Attributes:
        complexity: Complexity metrics
        issues: List of detected issues
        suggestions: AI-generated suggestions
        security_concerns: Security-related issues
        estimated_refactor_time: Estimated time to refactor (minutes)
    """
    complexity: ComplexityMetrics = Field(..., description="Complexity metrics")
    issues: List[Issue] = Field(default_factory=list, description="Detected issues")
    suggestions: List[str] = Field(default_factory=list, description="AI suggestions")
    security_concerns: List[Issue] = Field(default_factory=list, description="Security issues")
    estimated_refactor_time: int = Field(..., description="Estimated refactor time in minutes")


class RefactorRequest(BaseModel):
    """
    Request model for code refactoring.

    Attributes:
        code: Original source code
        goal: Refactoring goal
        context: Optional context information
        preserve_functionality: Whether to preserve exact functionality
        apply_best_practices: Apply language-specific best practices
    """
    code: str = Field(..., min_length=1, description="Original source code")
    goal: RefactoringGoalEnum = Field(..., description="Refactoring goal")
    context: Optional[CodeContext] = Field(None, description="Code context")
    preserve_functionality: bool = Field(True, description="Preserve functionality")
    apply_best_practices: bool = Field(True, description="Apply best practices")

    @validator('code')
    def code_not_empty(cls, v):
        """Validate that code is not just whitespace."""
        if not v.strip():
            raise ValueError('Code cannot be empty or whitespace only')
        return v


class BenchmarkMetrics(BaseModel):
    """
    Performance benchmark metrics.

    Attributes:
        execution_time_ms: Execution time in milliseconds
        memory_usage_mb: Memory usage in megabytes
        cpu_usage_percent: CPU usage percentage
        peak_memory_mb: Peak memory usage
    """
    execution_time_ms: float = Field(..., description="Execution time in ms")
    memory_usage_mb: float = Field(..., description="Memory usage in MB")
    cpu_usage_percent: float = Field(..., description="CPU usage %")
    peak_memory_mb: float = Field(..., description="Peak memory in MB")


class RefactorResponse(BaseModel):
    """
    Response model for code refactoring.

    Attributes:
        original_code: Original source code
        refactored_code: Refactored source code
        changes_made: List of changes applied
        explanation: Detailed explanation of changes
        complexity_before: Complexity metrics before refactoring
        complexity_after: Complexity metrics after refactoring
        confidence_score: AI confidence in refactoring (0-1)
    """
    original_code: str = Field(..., description="Original code")
    refactored_code: str = Field(..., description="Refactored code")
    changes_made: List[str] = Field(default_factory=list, description="Changes applied")
    explanation: str = Field(..., description="Explanation of changes")
    complexity_before: ComplexityMetrics = Field(..., description="Metrics before")
    complexity_after: ComplexityMetrics = Field(..., description="Metrics after")
    confidence_score: float = Field(..., ge=0, le=1, description="Confidence score")
    # Optional benchmark metrics collected during the refactoring request
    benchmark_metrics: Optional[BenchmarkMetrics] = Field(
        None, description="Optional performance/resource metrics for the refactoring request"
    )



class BenchmarkRequest(BaseModel):
    """
    Request model for benchmarking code.

    Attributes:
        original_code: Original code to benchmark
        refactored_code: Refactored code to benchmark
        context: Optional context information
        iterations: Number of iterations to run
        test_input: Optional test input data
    """
    original_code: str = Field(..., min_length=1, description="Original code")
    refactored_code: str = Field(..., min_length=1, description="Refactored code")
    context: Optional[CodeContext] = Field(None, description="Code context")
    iterations: int = Field(10, ge=1, le=1000, description="Number of iterations")
    test_input: Optional[Dict[str, Any]] = Field(None, description="Test input data")

    @validator('original_code', 'refactored_code')
    def code_not_empty(cls, v):
        """Validate that code is not just whitespace."""
        if not v.strip():
            raise ValueError('Code cannot be empty or whitespace only')
        return v


class BenchmarkComparison(BaseModel):
    """
    Comparison between original and refactored code performance.

    Attributes:
        speedup_factor: Performance improvement factor
        memory_improvement_percent: Memory improvement percentage
        is_faster: Whether refactored code is faster
        is_more_efficient: Whether refactored code uses less memory
    """
    speedup_factor: float = Field(..., description="Performance improvement factor")
    memory_improvement_percent: float = Field(..., description="Memory improvement %")
    is_faster: bool = Field(..., description="Is refactored code faster")
    is_more_efficient: bool = Field(..., description="Uses less memory")


class BenchmarkResult(BaseModel):
    """
    Complete benchmark result.

    Attributes:
        id: Unique benchmark ID
        original_metrics: Metrics for original code
        refactored_metrics: Metrics for refactored code
        comparison: Performance comparison
        timestamp: When benchmark was run
        iterations: Number of iterations run
        status: Benchmark status
    """
    id: str = Field(..., description="Unique benchmark ID")
    original_metrics: BenchmarkMetrics = Field(..., description="Original code metrics")
    refactored_metrics: BenchmarkMetrics = Field(..., description="Refactored code metrics")
    comparison: BenchmarkComparison = Field(..., description="Performance comparison")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Timestamp")
    iterations: int = Field(..., description="Iterations run")
    status: str = Field("completed", description="Benchmark status")


class ErrorResponse(BaseModel):
    """
    Error response model.

    Attributes:
        error: Error type
        message: Error message
        details: Additional error details
    """
    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Error message")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional details")


class RAGDocument(BaseModel):
    """
    Document for RAG (Retrieval-Augmented Generation).

    Attributes:
        id: Document ID
        content: Document content
        metadata: Document metadata
        embedding: Optional vector embedding
    """
    id: str = Field(..., description="Document ID")
    content: str = Field(..., description="Document content")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Metadata")
    embedding: Optional[List[float]] = Field(None, description="Vector embedding")


class RAGQuery(BaseModel):
    """
    Query for RAG retrieval.

    Attributes:
        query: Search query
        top_k: Number of results to return
        filter_metadata: Optional metadata filters
    """
    query: str = Field(..., min_length=1, description="Search query")
    top_k: int = Field(5, ge=1, le=50, description="Number of results")
    filter_metadata: Optional[Dict[str, Any]] = Field(None, description="Metadata filters")


class RefactoringScores(BaseModel):
    """
    Scores and metrics for a refactoring.

    Attributes:
        confidence: Confidence score (0-1)
        complexity_improvement: Reduction in cyclomatic complexity
        maintainability_improvement: Increase in maintainability index
    """
    confidence: float = Field(..., ge=0, le=1, description="Confidence score")
    complexity_improvement: float = Field(..., description="Complexity reduction")
    maintainability_improvement: float = Field(..., description="Maintainability increase")


class RefactoringHistoryMetadata(BaseModel):
    """
    Metadata for a refactoring history entry.

    Attributes:
        language: Programming language
        file_path: Optional file path
        framework: Optional framework name
        rag_patterns_used: Number of RAG patterns used
        processing_time_ms: Processing time in milliseconds
        timestamp: ISO timestamp
        created_at: Firestore server timestamp
    """
    language: str = Field(..., description="Programming language")
    file_path: Optional[str] = Field(None, description="File path")
    framework: Optional[str] = Field(None, description="Framework")
    rag_patterns_used: int = Field(0, description="RAG patterns used")
    processing_time_ms: float = Field(0, description="Processing time in ms")
    timestamp: str = Field(..., description="ISO timestamp")
    created_at: Optional[Any] = Field(None, description="Firestore server timestamp")


class RefactoringHistoryEntry(BaseModel):
    """
    Complete refactoring history entry from Firebase.

    Attributes:
        id: Document ID
        original_code: Original code before refactoring
        refactored_code: Code after refactoring
        goal: Refactoring goal
        changes_made: List of changes applied
        explanation: Explanation of refactoring
        complexity_before: Complexity metrics before
        complexity_after: Complexity metrics after
        scores: Refactoring scores
        metadata: Entry metadata
        benchmark_metrics: Optional benchmark data
    """
    id: str = Field(..., description="Document ID")
    original_code: str = Field(..., description="Original code")
    refactored_code: str = Field(..., description="Refactored code")
    goal: str = Field(..., description="Refactoring goal")
    changes_made: List[str] = Field(default_factory=list, description="Changes made")
    explanation: str = Field(..., description="Explanation")
    complexity_before: Dict[str, float] = Field(..., description="Complexity before")
    complexity_after: Dict[str, float] = Field(..., description="Complexity after")
    scores: RefactoringScores = Field(..., description="Scores")
    metadata: RefactoringHistoryMetadata = Field(..., description="Metadata")
    benchmark_metrics: Optional[BenchmarkMetrics] = Field(None, description="Benchmark data")


class HistoryQueryParams(BaseModel):
    """
    Query parameters for retrieving history.

    Attributes:
        limit: Maximum entries to return
        language: Filter by language
        goal: Filter by refactoring goal
        min_confidence: Minimum confidence score
        file_path: Filter by file path
    """
    limit: int = Field(100, ge=1, le=1000, description="Max entries")
    language: Optional[str] = Field(None, description="Filter by language")
    goal: Optional[str] = Field(None, description="Filter by goal")
    min_confidence: Optional[float] = Field(None, ge=0, le=1, description="Min confidence")
    file_path: Optional[str] = Field(None, description="Filter by file path")


class HistoryStatsResponse(BaseModel):
    """
    Statistics response from Firebase history.

    Attributes:
        total_refactorings: Total number of refactorings
        average_confidence: Average confidence score
        languages: Language distribution
        goals: Goal distribution
        enabled: Whether Firebase is enabled
    """
    total_refactorings: int = Field(..., description="Total refactorings")
    average_confidence: float = Field(..., description="Average confidence")
    languages: Dict[str, int] = Field(default_factory=dict, description="Language counts")
    goals: Dict[str, int] = Field(default_factory=dict, description="Goal counts")
    enabled: bool = Field(..., description="Firebase enabled")
