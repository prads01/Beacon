"""
Enhanced RAG service with function-level chunking and auto-indexing.

This replaces the basic RAG service with:
1. Function-level code chunking (preserves context)
2. Automatic indexing when code is submitted
3. Claude API determines when to refactor
"""

from typing import List, Dict, Any, Optional
from app.database.vector_store import VectorStore
from app.models.schemas import RefactoringGoalEnum
from app.services.rag_chunker import RAGChunker, CodeChunk
from app.utils.logger import get_logger

logger = get_logger(__name__)


class EnhancedRAGService:
    """
    Enhanced RAG service with intelligent code chunking.

    Features:
    - Function-level chunking with context (docstrings, types, imports)
    - Auto-indexes submitted code for future reference
    - Retrieves relevant function examples for refactoring
    - Preserves function context for better Claude API decisions
    """

    def __init__(self):
        """Initialize enhanced RAG service."""
        try:
            self.vector_store = VectorStore()
            self.chunker = RAGChunker()
            self.auto_index_enabled = True
            logger.info("Enhanced RAG service initialized with function-level chunking")
        except Exception as e:
            logger.error(f"Failed to initialize enhanced RAG service: {e}")
            self.vector_store = None
            self.chunker = None

    async def auto_index_code(
        self,
        code: str,
        language: str = "python",
        file_path: Optional[str] = None,
        goal: Optional[RefactoringGoalEnum] = None
    ) -> Dict[str, Any]:
        """
        Automatically index code when it's submitted.

        This is called whenever new code enters the system.
        Chunks the code into functions and stores them for future retrieval.

        Args:
            code: Source code to index
            language: Programming language
            file_path: Optional file path
            goal: Optional refactoring goal to tag chunks

        Returns:
            Dictionary with indexing results
        """
        if not self.vector_store or not self.chunker:
            logger.warning("RAG service not available, skipping auto-indexing")
            return {"indexed": False, "chunks_count": 0}

        if not self.auto_index_enabled:
            return {"indexed": False, "reason": "auto-indexing disabled"}

        try:
            # Chunk the code into functions
            chunks = self.chunker.chunk_code(
                code=code,
                language=language,
                file_path=file_path,
                include_context=True
            )

            if not chunks:
                logger.info("No chunks extracted from code")
                return {"indexed": False, "chunks_count": 0}

            # Index each chunk
            indexed_count = 0
            for chunk in chunks:
                # Build searchable text
                searchable_text = self.chunker.build_searchable_text(chunk)

                # Prepare metadata
                metadata = {
                    "chunk_type": chunk.chunk_type,
                    "name": chunk.name,
                    "language": chunk.language,
                    "start_line": chunk.start_line,
                    "end_line": chunk.end_line,
                    "file_path": file_path or "unknown",
                    **chunk.metadata
                }

                # Add goal if provided
                if goal:
                    metadata["goal"] = goal.value

                # Add to vector store
                try:
                    self.vector_store.add_documents(
                        documents=[searchable_text],
                        metadatas=[metadata]
                    )
                    indexed_count += 1
                except Exception as e:
                    logger.warning(f"Failed to index chunk {chunk.name}: {e}")

            logger.info(f"Auto-indexed {indexed_count}/{len(chunks)} code chunks")

            return {
                "indexed": True,
                "chunks_count": indexed_count,
                "chunk_types": {
                    "functions": sum(1 for c in chunks if c.chunk_type == "function"),
                    "classes": sum(1 for c in chunks if c.chunk_type == "class"),
                    "snippets": sum(1 for c in chunks if c.chunk_type == "snippet")
                }
            }

        except Exception as e:
            logger.error(f"Error during auto-indexing: {e}")
            return {"indexed": False, "error": str(e)}

    async def retrieve_similar_functions(
        self,
        code: str,
        goal: RefactoringGoalEnum,
        language: str = "python",
        top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Retrieve similar functions for refactoring context.

        Finds functions similar to the input code that have been
        successfully refactored or are good examples.

        Args:
            code: Source code to find similar functions for
            goal: Refactoring goal
            language: Programming language
            top_k: Number of similar functions to retrieve

        Returns:
            List of similar function chunks with context
        """
        if not self.vector_store:
            return []

        try:
            # Build search query
            query = self._build_function_query(code, goal, language)

            # Search for similar functions
            results = self.vector_store.search(
                query_text=query,
                n_results=top_k,
                filter_metadata={
                    "language": language,
                    "chunk_type": "function"  # Only retrieve functions
                }
            )

            # Format results with function context
            similar_functions = self._format_function_results(results)

            logger.info(f"Retrieved {len(similar_functions)} similar functions for {goal.value}")
            return similar_functions

        except Exception as e:
            logger.error(f"Error retrieving similar functions: {e}")
            return []

    async def retrieve_patterns(
        self,
        code: str,
        goal: RefactoringGoalEnum,
        language: str = "python",
        top_k: int = 3
    ) -> List[Dict[str, Any]]:
        """
        Retrieve relevant code patterns for refactoring.

        This is the main method called by ReActRefactorer.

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
            # Build comprehensive query
            query = self._build_query(code, goal, language)

            # Search vector store (searches both patterns and indexed functions)
            results = self.vector_store.search(
                query_text=query,
                n_results=top_k,
                filter_metadata={"language": language}
            )

            # Format results
            patterns = self._format_results(results)

            logger.info(f"Retrieved {len(patterns)} patterns for {goal.value}")
            return patterns

        except Exception as e:
            logger.error(f"Error retrieving patterns: {e}")
            return []

    async def get_function_context(
        self,
        function_name: str,
        language: str = "python"
    ) -> Optional[Dict[str, Any]]:
        """
        Get context for a specific function from the index.

        Args:
            function_name: Name of the function
            language: Programming language

        Returns:
            Function context or None if not found
        """
        if not self.vector_store:
            return None

        try:
            results = self.vector_store.search(
                query_text=function_name,
                n_results=1,
                filter_metadata={
                    "language": language,
                    "name": function_name,
                    "chunk_type": "function"
                }
            )

            if results and results.get('documents') and results['documents'][0]:
                formatted = self._format_results(results)
                return formatted[0] if formatted else None

            return None

        except Exception as e:
            logger.error(f"Error getting function context: {e}")
            return None

    def _build_function_query(
        self,
        code: str,
        goal: RefactoringGoalEnum,
        language: str
    ) -> str:
        """Build query for finding similar functions."""
        # Extract function signature or first few lines
        code_snippet = code[:300]

        goal_keywords = {
            RefactoringGoalEnum.PERFORMANCE: "optimized fast efficient performance",
            RefactoringGoalEnum.READABILITY: "clear readable clean well-documented",
            RefactoringGoalEnum.MAINTAINABILITY: "maintainable modular organized structured",
            RefactoringGoalEnum.SECURITY: "secure safe validated sanitized",
            RefactoringGoalEnum.BEST_PRACTICES: "best practices idiomatic standard pattern"
        }

        keywords = goal_keywords.get(goal, "refactored improved")

        query = f"{language} function {keywords} example similar to:\n{code_snippet}"
        return query

    def _build_query(
        self,
        code: str,
        goal: RefactoringGoalEnum,
        language: str
    ) -> str:
        """Build search query from code and goal."""
        code_snippet = code[:500]

        goal_descriptions = {
            RefactoringGoalEnum.PERFORMANCE: "optimize performance improve speed efficiency algorithmic optimization",
            RefactoringGoalEnum.READABILITY: "improve readability clarity clean code documentation naming",
            RefactoringGoalEnum.MAINTAINABILITY: "maintainability modular structure organization separation of concerns",
            RefactoringGoalEnum.SECURITY: "security vulnerabilities safe practices input validation",
            RefactoringGoalEnum.BEST_PRACTICES: "best practices patterns conventions idiomatic code standards"
        }

        goal_keywords = goal_descriptions.get(goal, "refactoring improvement")

        query = f"{language} {goal_keywords} code pattern example:\n{code_snippet}"
        return query

    def _format_function_results(
        self,
        results: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Format function search results."""
        functions = []

        if not results or 'documents' not in results:
            return functions

        documents = results['documents'][0] if results['documents'] else []
        metadatas = results['metadatas'][0] if results.get('metadatas') else []
        distances = results['distances'][0] if results.get('distances') else []

        for i, doc in enumerate(documents):
            metadata = metadatas[i] if i < len(metadatas) else {}

            function_info = {
                "content": doc,
                "name": metadata.get("name", "unknown"),
                "chunk_type": metadata.get("chunk_type", "function"),
                "language": metadata.get("language", "unknown"),
                "docstring": metadata.get("docstring"),
                "parameters": metadata.get("parameters", []),
                "complexity_estimate": metadata.get("complexity_estimate"),
                "file_path": metadata.get("file_path"),
                "relevance_score": 1.0 - (distances[i] if i < len(distances) else 0.5),
                "metadata": metadata
            }
            functions.append(function_info)

        return functions

    def _format_results(
        self,
        results: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Format vector store results into pattern objects."""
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

    def enable_auto_indexing(self):
        """Enable automatic code indexing."""
        self.auto_index_enabled = True
        logger.info("Auto-indexing enabled")

    def disable_auto_indexing(self):
        """Disable automatic code indexing."""
        self.auto_index_enabled = False
        logger.info("Auto-indexing disabled")
