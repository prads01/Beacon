"""
RAG (Retrieval-Augmented Generation) service for code pattern retrieval.

This module provides functionality for storing and retrieving relevant
code patterns and best practices to enhance refactoring suggestions.
"""

from typing import List, Dict, Any, Optional
from app.database.vector_store import VectorStore
from app.models.schemas import RefactoringGoalEnum
from app.utils.logger import get_logger

logger = get_logger(__name__)


class RAGService:
    """
    Service for retrieving relevant code patterns using RAG.

    Uses vector similarity search to find relevant code examples,
    patterns, and best practices for refactoring.
    """

    def __init__(self):
        """Initialize RAG service with vector store."""
        try:
            self.vector_store = VectorStore()
            logger.info("RAG service initialized")
        except Exception as e:
            logger.error(f"Failed to initialize RAG service: {e}")
            self.vector_store = None

    async def retrieve_patterns(
        self,
        code: str,
        goal: RefactoringGoalEnum,
        language: str = "python",
        top_k: int = 3
    ) -> List[Dict[str, Any]]:
        """
        Retrieve relevant code patterns for refactoring.

        Args:
            code: Source code to analyze
            goal: Refactoring goal
            language: Programming language
            top_k: Number of patterns to retrieve

        Returns:
            List of relevant code patterns with metadata
        """
        if not self.vector_store:
            logger.warning("Vector store not available, returning empty patterns")
            return []

        try:
            # Build query based on code and goal
            query = self._build_query(code, goal, language)

            # Search vector store
            results = self.vector_store.search(
                query_text=query,
                n_results=top_k,
                filter_metadata={"language": language, "goal": goal.value}
            )

            # Format results
            patterns = self._format_results(results)

            logger.info(f"Retrieved {len(patterns)} patterns for {goal.value}")
            return patterns

        except Exception as e:
            logger.error(f"Error retrieving patterns: {e}")
            return []

    async def index_pattern(
        self,
        pattern_code: str,
        description: str,
        language: str,
        goal: RefactoringGoalEnum,
        metadata: Optional[Dict[str, Any]] = None
    ) -> bool:
        """
        Index a code pattern for future retrieval.

        Args:
            pattern_code: Example code pattern
            description: Description of the pattern
            language: Programming language
            goal: Associated refactoring goal
            metadata: Additional metadata

        Returns:
            True if indexing succeeded, False otherwise
        """
        if not self.vector_store:
            logger.warning("Vector store not available, cannot index pattern")
            return False

        try:
            # Combine code and description for better retrieval
            content = f"{description}\n\n```{language}\n{pattern_code}\n```"

            # Prepare metadata
            pattern_metadata = {
                "language": language,
                "goal": goal.value,
                "type": "pattern"
            }

            if metadata:
                pattern_metadata.update(metadata)

            # Add to vector store
            self.vector_store.add_documents(
                documents=[content],
                metadatas=[pattern_metadata]
            )

            logger.info(f"Indexed pattern for {language} / {goal.value}")
            return True

        except Exception as e:
            logger.error(f"Error indexing pattern: {e}")
            return False

    async def index_best_practices(
        self,
        language: str,
        practices: List[Dict[str, str]]
    ) -> int:
        """
        Index multiple best practices for a language.

        Args:
            language: Programming language
            practices: List of best practices with 'title' and 'content'

        Returns:
            Number of practices successfully indexed
        """
        if not self.vector_store:
            return 0

        indexed_count = 0

        for practice in practices:
            try:
                content = f"{practice['title']}\n\n{practice['content']}"
                metadata = {
                    "language": language,
                    "type": "best_practice",
                    "title": practice['title']
                }

                self.vector_store.add_documents(
                    documents=[content],
                    metadatas=[metadata]
                )

                indexed_count += 1

            except Exception as e:
                logger.error(f"Error indexing best practice: {e}")

        logger.info(f"Indexed {indexed_count}/{len(practices)} best practices for {language}")
        return indexed_count

    def _build_query(
        self,
        code: str,
        goal: RefactoringGoalEnum,
        language: str
    ) -> str:
        """
        Build search query from code and goal.

        Args:
            code: Source code
            goal: Refactoring goal
            language: Programming language

        Returns:
            Search query string
        """
        # Extract key features from code for better search
        code_snippet = code[:500]  # First 500 chars

        goal_descriptions = {
            RefactoringGoalEnum.PERFORMANCE: "optimize performance improve speed efficiency",
            RefactoringGoalEnum.READABILITY: "improve readability clarity clean code",
            RefactoringGoalEnum.MAINTAINABILITY: "maintainability modular structure organization",
            RefactoringGoalEnum.SECURITY: "security vulnerabilities safe practices",
            RefactoringGoalEnum.BEST_PRACTICES: "best practices patterns conventions"
        }

        goal_keywords = goal_descriptions.get(goal, "refactoring improvement")

        query = f"{language} {goal_keywords} code pattern example {code_snippet}"

        return query

    def _format_results(self, results: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Format vector store results into pattern objects.

        Args:
            results: Raw results from vector store

        Returns:
            Formatted list of patterns
        """
        patterns = []

        if not results or 'documents' not in results:
            return patterns

        documents = results['documents'][0] if results['documents'] else []
        metadatas = results['metadatas'][0] if results.get('metadatas') else []
        distances = results['distances'][0] if results.get('distances') else []

        for i, doc in enumerate(documents):
            pattern = {
                "content": doc,
                "metadata": metadatas[i] if i < len(metadatas) else {},
                "relevance_score": 1.0 - (distances[i] if i < len(distances) else 0.5)
            }
            patterns.append(pattern)

        return patterns

    async def clear_patterns(self, language: Optional[str] = None) -> bool:
        """
        Clear indexed patterns, optionally filtered by language.

        Args:
            language: Optional language filter

        Returns:
            True if clearing succeeded
        """
        if not self.vector_store:
            return False

        try:
            # TODO: Implement selective deletion in vector store
            # For now, this would require re-initializing the collection
            logger.warning("Pattern clearing not fully implemented")
            return False

        except Exception as e:
            logger.error(f"Error clearing patterns: {e}")
            return False
