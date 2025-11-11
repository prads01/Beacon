"""
Firebase Service for Refactoring History Storage.

This service handles all Firebase Firestore operations for storing
and retrieving refactoring history, including original code, refactored
code, scores, and metadata.
"""

import os
import json
from typing import Optional, List, Dict, Any
from datetime import datetime
import firebase_admin
from firebase_admin import credentials, firestore
from google.cloud.firestore_v1 import FieldFilter

from app.utils.logger import get_logger
from app.models.schemas import RefactoringGoalEnum, ComplexityMetrics

logger = get_logger(__name__)


class FirebaseService:
    """Service for storing refactoring history in Firebase Firestore."""

    def __init__(self):
        """Initialize Firebase connection."""
        self.db = None
        self.collection_name = "refactoring_history"
        self._initialize_firebase()

    def _initialize_firebase(self):
        """Initialize Firebase Admin SDK."""
        try:
            # Check if Firebase is already initialized
            if not firebase_admin._apps:
                # Get service account key path from environment
                service_account_path = os.getenv("FIREBASE_SERVICE_ACCOUNT_KEY")

                if not service_account_path:
                    logger.warning(
                        "FIREBASE_SERVICE_ACCOUNT_KEY not set. "
                        "Firebase storage will be disabled. "
                        "Set this in .env to enable cloud storage."
                    )
                    return

                if not os.path.exists(service_account_path):
                    logger.error(f"Firebase service account key not found at: {service_account_path}")
                    return

                # Initialize Firebase app
                cred = credentials.Certificate(service_account_path)
                firebase_admin.initialize_app(cred)

                logger.info("Firebase Admin SDK initialized successfully")

            # Get Firestore client
            self.db = firestore.client()
            logger.info(f"Firestore client connected. Collection: {self.collection_name}")

        except Exception as e:
            logger.error(f"Failed to initialize Firebase: {e}")
            self.db = None

    def is_enabled(self) -> bool:
        """Check if Firebase is properly initialized and enabled."""
        return self.db is not None

    async def store_refactoring(
        self,
        original_code: str,
        refactored_code: str,
        goal: RefactoringGoalEnum,
        changes_made: List[str],
        explanation: str,
        complexity_before: ComplexityMetrics,
        complexity_after: ComplexityMetrics,
        confidence_score: float,
        language: str,
        file_path: Optional[str] = None,
        framework: Optional[str] = None,
        rag_patterns_used: int = 0,
        processing_time_ms: float = 0,
        benchmark_metrics: Optional[Dict[str, Any]] = None
    ) -> Optional[str]:
        """
        Store a refactoring entry in Firebase.

        Args:
            original_code: The original code before refactoring
            refactored_code: The refactored code
            goal: The refactoring goal
            changes_made: List of changes made
            explanation: Explanation of refactoring
            complexity_before: Complexity metrics before refactoring
            complexity_after: Complexity metrics after refactoring
            confidence_score: Confidence score of refactoring (0-1)
            language: Programming language
            file_path: Optional file path
            framework: Optional framework name
            rag_patterns_used: Number of RAG patterns used
            processing_time_ms: Processing time in milliseconds
            benchmark_metrics: Optional benchmark metrics

        Returns:
            Document ID if successful, None otherwise
        """
        if not self.is_enabled():
            logger.debug("Firebase not enabled, skipping storage")
            return None

        try:
            # Prepare document data
            doc_data = {
                "original_code": original_code,
                "refactored_code": refactored_code,
                "goal": goal.value if isinstance(goal, RefactoringGoalEnum) else goal,
                "changes_made": changes_made,
                "explanation": explanation,
                "complexity_before": {
                    "cyclomatic_complexity": complexity_before.cyclomatic_complexity,
                    "cognitive_complexity": complexity_before.cognitive_complexity,
                    "lines_of_code": complexity_before.lines_of_code,
                    "maintainability_index": complexity_before.maintainability_index
                },
                "complexity_after": {
                    "cyclomatic_complexity": complexity_after.cyclomatic_complexity,
                    "cognitive_complexity": complexity_after.cognitive_complexity,
                    "lines_of_code": complexity_after.lines_of_code,
                    "maintainability_index": complexity_after.maintainability_index
                },
                "scores": {
                    "confidence": confidence_score,
                    "complexity_improvement": (
                        complexity_before.cyclomatic_complexity -
                        complexity_after.cyclomatic_complexity
                    ),
                    "maintainability_improvement": (
                        complexity_after.maintainability_index -
                        complexity_before.maintainability_index
                    )
                },
                "metadata": {
                    "language": language,
                    "file_path": file_path,
                    "framework": framework,
                    "rag_patterns_used": rag_patterns_used,
                    "processing_time_ms": processing_time_ms,
                    "created_at": firestore.SERVER_TIMESTAMP,
                    "timestamp": datetime.utcnow().isoformat()
                }
            }

            # Add benchmark metrics if available
            if benchmark_metrics:
                doc_data["benchmark_metrics"] = benchmark_metrics

            # Store in Firestore
            doc_ref = self.db.collection(self.collection_name).document()
            doc_ref.set(doc_data)

            doc_id = doc_ref.id
            logger.info(f"Stored refactoring in Firebase: {doc_id}")

            return doc_id

        except Exception as e:
            logger.error(f"Failed to store refactoring in Firebase: {e}")
            return None

    async def get_refactoring(self, doc_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve a specific refactoring entry by ID.

        Args:
            doc_id: Document ID

        Returns:
            Refactoring data or None if not found
        """
        if not self.is_enabled():
            return None

        try:
            doc_ref = self.db.collection(self.collection_name).document(doc_id)
            doc = doc_ref.get()

            if doc.exists:
                data = doc.to_dict()
                data["id"] = doc.id
                return data
            else:
                logger.warning(f"Refactoring not found: {doc_id}")
                return None

        except Exception as e:
            logger.error(f"Failed to retrieve refactoring {doc_id}: {e}")
            return None

    async def get_all_refactorings(
        self,
        limit: int = 100,
        language: Optional[str] = None,
        goal: Optional[str] = None,
        min_confidence: Optional[float] = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieve all refactoring entries with optional filters.

        Args:
            limit: Maximum number of entries to retrieve
            language: Filter by programming language
            goal: Filter by refactoring goal
            min_confidence: Filter by minimum confidence score

        Returns:
            List of refactoring entries
        """
        if not self.is_enabled():
            return []

        try:
            # Start with base query
            query = self.db.collection(self.collection_name)

            # Apply filters
            if language:
                query = query.where(
                    filter=FieldFilter("metadata.language", "==", language)
                )

            if goal:
                query = query.where(
                    filter=FieldFilter("goal", "==", goal)
                )

            if min_confidence is not None:
                query = query.where(
                    filter=FieldFilter("scores.confidence", ">=", min_confidence)
                )

            # Order by timestamp (newest first) and limit
            query = query.order_by("metadata.timestamp", direction=firestore.Query.DESCENDING)
            query = query.limit(limit)

            # Execute query
            docs = query.stream()

            # Convert to list of dictionaries
            results = []
            for doc in docs:
                data = doc.to_dict()
                data["id"] = doc.id
                results.append(data)

            logger.info(f"Retrieved {len(results)} refactoring entries from Firebase")
            return results

        except Exception as e:
            logger.error(f"Failed to retrieve refactorings: {e}")
            return []

    async def get_refactorings_by_file(
        self,
        file_path: str,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """
        Retrieve refactoring history for a specific file.

        Args:
            file_path: File path to filter by
            limit: Maximum number of entries

        Returns:
            List of refactoring entries for the file
        """
        if not self.is_enabled():
            return []

        try:
            query = self.db.collection(self.collection_name)
            query = query.where(
                filter=FieldFilter("metadata.file_path", "==", file_path)
            )
            query = query.order_by("metadata.timestamp", direction=firestore.Query.DESCENDING)
            query = query.limit(limit)

            docs = query.stream()

            results = []
            for doc in docs:
                data = doc.to_dict()
                data["id"] = doc.id
                results.append(data)

            logger.info(f"Retrieved {len(results)} refactorings for file: {file_path}")
            return results

        except Exception as e:
            logger.error(f"Failed to retrieve refactorings for file {file_path}: {e}")
            return []

    async def get_statistics(self) -> Dict[str, Any]:
        """
        Get overall statistics from stored refactorings.

        Returns:
            Statistics dictionary
        """
        if not self.is_enabled():
            return {
                "total_refactorings": 0,
                "average_confidence": 0,
                "languages": {},
                "goals": {},
                "enabled": False
            }

        try:
            # Get all documents (limited for performance)
            docs = self.db.collection(self.collection_name).limit(1000).stream()

            total = 0
            confidence_sum = 0
            languages = {}
            goals = {}

            for doc in docs:
                data = doc.to_dict()
                total += 1

                # Aggregate confidence
                confidence = data.get("scores", {}).get("confidence", 0)
                confidence_sum += confidence

                # Count languages
                lang = data.get("metadata", {}).get("language", "unknown")
                languages[lang] = languages.get(lang, 0) + 1

                # Count goals
                goal = data.get("goal", "unknown")
                goals[goal] = goals.get(goal, 0) + 1

            return {
                "total_refactorings": total,
                "average_confidence": confidence_sum / total if total > 0 else 0,
                "languages": languages,
                "goals": goals,
                "enabled": True
            }

        except Exception as e:
            logger.error(f"Failed to get statistics: {e}")
            return {
                "total_refactorings": 0,
                "average_confidence": 0,
                "languages": {},
                "goals": {},
                "enabled": True,
                "error": str(e)
            }

    async def delete_refactoring(self, doc_id: str) -> bool:
        """
        Delete a refactoring entry.

        Args:
            doc_id: Document ID to delete

        Returns:
            True if successful, False otherwise
        """
        if not self.is_enabled():
            return False

        try:
            self.db.collection(self.collection_name).document(doc_id).delete()
            logger.info(f"Deleted refactoring: {doc_id}")
            return True

        except Exception as e:
            logger.error(f"Failed to delete refactoring {doc_id}: {e}")
            return False

    async def search_by_code_similarity(
        self,
        code_snippet: str,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Search for refactorings with similar code.

        Note: This is a basic implementation using text matching.
        For better similarity search, consider using the RAG service.

        Args:
            code_snippet: Code snippet to search for
            limit: Maximum results

        Returns:
            List of similar refactoring entries
        """
        if not self.is_enabled():
            return []

        try:
            # Get recent refactorings and filter in memory
            # (Firestore doesn't support full-text search natively)
            query = self.db.collection(self.collection_name)
            query = query.order_by("metadata.timestamp", direction=firestore.Query.DESCENDING)
            query = query.limit(100)  # Search in last 100

            docs = query.stream()

            results = []
            search_lower = code_snippet.lower()

            for doc in docs:
                data = doc.to_dict()
                original = data.get("original_code", "").lower()

                # Simple containment check
                if search_lower in original or original in search_lower:
                    data["id"] = doc.id
                    results.append(data)

                    if len(results) >= limit:
                        break

            logger.info(f"Found {len(results)} similar refactorings")
            return results

        except Exception as e:
            logger.error(f"Failed to search refactorings: {e}")
            return []


# Singleton instance
_firebase_service_instance = None


def get_firebase_service() -> FirebaseService:
    """Get or create Firebase service singleton instance."""
    global _firebase_service_instance
    if _firebase_service_instance is None:
        _firebase_service_instance = FirebaseService()
    return _firebase_service_instance
