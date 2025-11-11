"""
Continuous Refactoring Service

This service runs continuously and links all functionalities:
1. RAG Pipeline (chunking, indexing, retrieval)
2. Claude API (analysis, refactoring)
3. ReAct Loop (intelligent decision making)
4. Auto-indexing (learning from code)
5. Benchmarking (performance tracking)

The refactor runs automatically whenever code is submitted.
"""

import asyncio
from typing import Dict, Any, Optional, List
from datetime import datetime

from app.services.claude_service import ClaudeService
from app.services.rag_service import RAGService
from app.services.code_analyzer import CodeAnalyzer
from app.services.refactor_engine import RefactorEngine, ReActRefactorer
from app.services.benchmark_runner import BenchmarkRunner
from app.services.firebase_service import get_firebase_service
from app.models.schemas import (
    RefactoringGoalEnum,
    CodeContext,
    BenchmarkMetrics
)
from app.utils.logger import get_logger

logger = get_logger(__name__)


class ContinuousRefactorService:
    """
    Unified service that coordinates all refactoring functionalities.

    Links together:
    - Claude API for intelligent refactoring
    - RAG pipeline for pattern retrieval and learning
    - ReAct loop for reasoning
    - Auto-indexing for continuous improvement
    - Benchmarking for validation
    """

    def __init__(self):
        """Initialize all services."""
        logger.info("Initializing Continuous Refactor Service...")

        # Initialize core services
        self.claude_service = ClaudeService()
        self.rag_service = RAGService()
        self.code_analyzer = CodeAnalyzer()
        self.refactor_engine = RefactorEngine()
        self.benchmark_runner = BenchmarkRunner()

        # Initialize Firebase service for history storage
        self.firebase_service = get_firebase_service()

        # Initialize ReAct refactorer (links Claude + RAG)
        self.react_refactorer = ReActRefactorer(
            claude_service=self.claude_service,
            rag_service=self.rag_service,
            max_iterations=3
        )

        # Track refactoring history (in-memory)
        self.refactoring_history: List[Dict[str, Any]] = []

        logger.info("✅ All services initialized and linked")
        if self.firebase_service.is_enabled():
            logger.info("✅ Firebase storage enabled")
        else:
            logger.warning("⚠️  Firebase storage disabled - set FIREBASE_SERVICE_ACCOUNT_KEY in .env")

    async def process_code(
        self,
        code: str,
        goal: RefactoringGoalEnum,
        context: Optional[CodeContext] = None,
        auto_index: bool = True,
        auto_benchmark: bool = False,
        preserve_functionality: bool = True,
        apply_best_practices: bool = True
    ) -> Dict[str, Any]:
        """
        Process code through the complete refactoring pipeline.

        This is the main entry point that links everything together:
        1. Analyze code complexity
        2. Retrieve similar patterns from RAG
        3. Run ReAct loop (Claude decides + refactors)
        4. Validate refactored code
        5. Auto-index for future use (background)
        6. Optionally benchmark performance

        Args:
            code: Source code to refactor
            goal: Refactoring goal
            context: Code context (language, file, framework)
            auto_index: Automatically index code chunks
            auto_benchmark: Benchmark before/after performance
            preserve_functionality: Ensure functionality is preserved
            apply_best_practices: Apply language best practices

        Returns:
            Complete refactoring result with all metrics
        """
        start_time = datetime.now()
        language = context.language.value if context else "python"

        logger.info(f"🚀 Starting continuous refactoring: {goal.value} for {language}")

        result = {
            "original_code": code,
            "refactored_code": code,
            "goal": goal.value,
            "language": language,
            "changes_made": [],
            "explanation": "",
            "confidence_score": 0.0,
            "complexity_before": None,
            "complexity_after": None,
            "benchmark_metrics": None,
            "indexed_chunks": 0,
            "rag_patterns_used": 0,
            "reasoning_steps": [],
            "processing_time_ms": 0
        }

        try:
            # ═══════════════════════════════════════════════════════════
            # STEP 1: Analyze Original Code
            # ═══════════════════════════════════════════════════════════
            logger.info("📊 Step 1: Analyzing code complexity...")

            complexity_before = self.code_analyzer.calculate_complexity(
                code=code,
                language=language
            )
            result["complexity_before"] = complexity_before

            logger.info(f"   Complexity: {complexity_before.cyclomatic_complexity}")

            # ═══════════════════════════════════════════════════════════
            # STEP 2: Retrieve Similar Patterns from RAG
            # ═══════════════════════════════════════════════════════════
            logger.info("🔍 Step 2: Retrieving similar patterns from RAG...")

            relevant_patterns = await self.rag_service.retrieve_patterns(
                code=code,
                goal=goal,
                language=language,
                top_k=5
            )
            result["rag_patterns_used"] = len(relevant_patterns)

            logger.info(f"   Retrieved {len(relevant_patterns)} relevant patterns")

            # ═══════════════════════════════════════════════════════════
            # STEP 3: Run ReAct Loop (Claude Decides + Refactors)
            # ═══════════════════════════════════════════════════════════
            logger.info("🤖 Step 3: Running ReAct refactoring loop...")

            refactoring_result = await self.react_refactorer.run(
                code=code,
                goal=goal,
                context=context,
                preserve_functionality=preserve_functionality,
                apply_best_practices=apply_best_practices
            )

            # Extract results
            result["refactored_code"] = refactoring_result.get("refactored_code", code)
            result["changes_made"] = refactoring_result.get("changes_made", [])
            result["explanation"] = refactoring_result.get("explanation", "")
            result["confidence_score"] = refactoring_result.get("confidence_score", 0.0)
            result["reasoning_steps"] = refactoring_result.get("reasoning_steps", [])

            logger.info(f"   Confidence: {result['confidence_score']:.0%}")
            logger.info(f"   Changes: {len(result['changes_made'])}")

            # ═══════════════════════════════════════════════════════════
            # STEP 4: Analyze Refactored Code
            # ═══════════════════════════════════════════════════════════
            logger.info("📊 Step 4: Analyzing refactored code...")

            complexity_after = self.code_analyzer.calculate_complexity(
                code=result["refactored_code"],
                language=language
            )
            result["complexity_after"] = complexity_after

            complexity_improvement = (
                complexity_before.cyclomatic_complexity -
                complexity_after.cyclomatic_complexity
            )
            logger.info(f"   Complexity improvement: {complexity_improvement}")

            # ═══════════════════════════════════════════════════════════
            # STEP 5: Validate Refactoring
            # ═══════════════════════════════════════════════════════════
            logger.info("✅ Step 5: Validating refactored code...")

            validation = self.refactor_engine.validate_refactoring(
                original_code=code,
                refactored_code=result["refactored_code"],
                language=language,
                preserve_functionality=preserve_functionality
            )

            if not validation["is_valid"]:
                logger.warning(f"   ⚠️  Validation failed: {validation['errors']}")
                # Revert to original if validation fails
                result["refactored_code"] = code
                result["changes_made"].append("⚠️  Validation failed, kept original code")
                result["confidence_score"] = 0.0
            else:
                logger.info("   ✅ Validation passed")

            result["validation"] = validation

            # ═══════════════════════════════════════════════════════════
            # STEP 6: Auto-Index Code Chunks (Background)
            # ═══════════════════════════════════════════════════════════
            if auto_index:
                logger.info("💾 Step 6: Auto-indexing code chunks...")

                # Index both original and refactored code
                index_tasks = []

                # Index original code
                index_tasks.append(
                    self.rag_service.auto_index_code(
                        code=code,
                        language=language,
                        file_path=context.file_path if context else None,
                        goal=goal
                    )
                )

                # If refactored is different, index it too
                if result["refactored_code"] != code:
                    index_tasks.append(
                        self.rag_service.auto_index_code(
                            code=result["refactored_code"],
                            language=language,
                            file_path=f"{context.file_path}.refactored" if context else None,
                            goal=goal
                        )
                    )

                # Run indexing
                index_results = await asyncio.gather(*index_tasks, return_exceptions=True)

                total_chunks = sum(
                    r.get("chunks_count", 0)
                    for r in index_results
                    if isinstance(r, dict)
                )
                result["indexed_chunks"] = total_chunks

                logger.info(f"   Indexed {total_chunks} code chunks")

            # ═══════════════════════════════════════════════════════════
            # STEP 7: Benchmark Performance (Optional)
            # ═══════════════════════════════════════════════════════════
            if auto_benchmark and result["refactored_code"] != code:
                logger.info("⚡ Step 7: Benchmarking performance...")

                try:
                    metrics = await self.benchmark_runner.run_benchmark(
                        original_code=code,
                        refactored_code=result["refactored_code"],
                        language=language,
                        iterations=100
                    )
                    result["benchmark_metrics"] = metrics

                    time_improvement = metrics.executionTime.get("improvement", 0)
                    logger.info(f"   Performance improvement: {time_improvement:.1f}%")

                except Exception as e:
                    logger.warning(f"   Benchmarking failed: {e}")
                    result["benchmark_metrics"] = None

            # ═══════════════════════════════════════════════════════════
            # STEP 8: Record History
            # ═══════════════════════════════════════════════════════════
            processing_time = (datetime.now() - start_time).total_seconds() * 1000
            result["processing_time_ms"] = processing_time

            self.refactoring_history.append({
                "timestamp": start_time.isoformat(),
                "goal": goal.value,
                "language": language,
                "confidence": result["confidence_score"],
                "complexity_improvement": complexity_improvement,
                "processing_time_ms": processing_time
            })

            # ═══════════════════════════════════════════════════════════
            # STEP 9: Store in Firebase (Cloud Storage)
            # ═══════════════════════════════════════════════════════════
            logger.info("☁️  Step 9: Storing in Firebase...")

            try:
                doc_id = await self.firebase_service.store_refactoring(
                    original_code=code,
                    refactored_code=result["refactored_code"],
                    goal=goal,
                    changes_made=result["changes_made"],
                    explanation=result["explanation"],
                    complexity_before=complexity_before,
                    complexity_after=result["complexity_after"],
                    confidence_score=result["confidence_score"],
                    language=language,
                    file_path=context.file_path if context else None,
                    framework=context.framework if context else None,
                    rag_patterns_used=result.get("rag_patterns_used", 0),
                    processing_time_ms=processing_time,
                    benchmark_metrics=result.get("benchmark_metrics")
                )

                if doc_id:
                    result["firebase_doc_id"] = doc_id
                    logger.info(f"   ✅ Stored in Firebase: {doc_id}")
                else:
                    logger.debug("   Firebase storage skipped (not enabled)")

            except Exception as e:
                logger.warning(f"   Failed to store in Firebase: {e}")
                result["firebase_error"] = str(e)

            logger.info(f"✅ Refactoring complete in {processing_time:.0f}ms")

            return result

        except Exception as e:
            logger.error(f"❌ Error in continuous refactoring: {e}", exc_info=True)
            result["error"] = str(e)
            return result

    async def analyze_and_suggest(
        self,
        code: str,
        context: Optional[CodeContext] = None
    ) -> Dict[str, Any]:
        """
        Analyze code and suggest if refactoring is needed.

        This runs lightweight analysis to determine if refactoring
        would be beneficial without actually refactoring.

        Args:
            code: Source code to analyze
            context: Code context

        Returns:
            Analysis with refactoring suggestions
        """
        language = context.language.value if context else "python"

        logger.info(f"🔍 Analyzing code for refactoring suggestions...")

        # Analyze complexity
        complexity = self.code_analyzer.calculate_complexity(code, language)
        issues = self.code_analyzer.detect_issues(code, language)

        # Get AI suggestions
        suggestions = await self.claude_service.get_analysis_suggestions(
            code=code,
            complexity=complexity,
            issues=issues,
            context=context
        )

        # Determine if refactoring is recommended
        should_refactor = (
            complexity.cyclomatic_complexity > 5 or
            complexity.cognitive_complexity > 7 or
            len(issues) > 3
        )

        return {
            "should_refactor": should_refactor,
            "complexity": complexity,
            "issues": issues,
            "suggestions": suggestions,
            "recommended_goals": self._determine_goals(complexity, issues)
        }

    def _determine_goals(
        self,
        complexity: Any,
        issues: List[Any]
    ) -> List[str]:
        """Determine recommended refactoring goals based on analysis."""
        goals = []

        # Check complexity
        if complexity.cyclomatic_complexity > 10:
            goals.append("maintainability")

        if complexity.cyclomatic_complexity > 5:
            goals.append("readability")

        # Check issues
        for issue in issues:
            if issue.type == "performance":
                goals.append("performance")
            elif issue.type == "security":
                goals.append("security")

        # Default
        if not goals:
            goals.append("best_practices")

        return list(set(goals))  # Remove duplicates

    async def batch_process(
        self,
        code_files: List[Dict[str, str]],
        goal: RefactoringGoalEnum
    ) -> List[Dict[str, Any]]:
        """
        Process multiple code files in batch.

        Args:
            code_files: List of dicts with 'code' and 'file_path'
            goal: Refactoring goal

        Returns:
            List of refactoring results
        """
        logger.info(f"📦 Batch processing {len(code_files)} files...")

        tasks = [
            self.process_code(
                code=file_data["code"],
                goal=goal,
                context=CodeContext(
                    language=file_data.get("language", "python"),
                    file_path=file_data.get("file_path")
                )
            )
            for file_data in code_files
        ]

        results = await asyncio.gather(*tasks, return_exceptions=True)

        logger.info(f"✅ Batch processing complete")
        return results

    def get_statistics(self) -> Dict[str, Any]:
        """Get refactoring statistics."""
        if not self.refactoring_history:
            return {
                "total_refactorings": 0,
                "average_confidence": 0.0,
                "average_processing_time_ms": 0.0,
                "goals_distribution": {}
            }

        total = len(self.refactoring_history)
        avg_confidence = sum(r["confidence"] for r in self.refactoring_history) / total
        avg_time = sum(r["processing_time_ms"] for r in self.refactoring_history) / total

        goals = {}
        for r in self.refactoring_history:
            goal = r["goal"]
            goals[goal] = goals.get(goal, 0) + 1

        return {
            "total_refactorings": total,
            "average_confidence": round(avg_confidence, 3),
            "average_processing_time_ms": round(avg_time, 1),
            "goals_distribution": goals,
            "languages": list(set(r["language"] for r in self.refactoring_history))
        }


# Global instance (singleton)
_continuous_refactor_service: Optional[ContinuousRefactorService] = None


def get_continuous_refactor_service() -> ContinuousRefactorService:
    """Get or create the continuous refactor service singleton."""
    global _continuous_refactor_service

    if _continuous_refactor_service is None:
        _continuous_refactor_service = ContinuousRefactorService()

    return _continuous_refactor_service
