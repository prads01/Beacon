"""
Vector store for RAG using ChromaDB.

This module provides a wrapper around ChromaDB for storing and
retrieving code patterns using vector embeddings.
"""

import os
from typing import List, Dict, Any, Optional
import chromadb
from chromadb.config import Settings
from app.utils.logger import get_logger

logger = get_logger(__name__)


class VectorStore:
    """
    Vector database for storing and retrieving code patterns.

    Uses ChromaDB with sentence transformers for embedding generation
    and similarity search.
    """

    def __init__(self):
        """Initialize ChromaDB client and collection."""
        try:
            # Get configuration from environment
            persist_dir = os.getenv("CHROMA_PERSIST_DIRECTORY", "./chroma_db")
            collection_name = os.getenv("CHROMA_COLLECTION_NAME", "code_patterns")

            # Initialize ChromaDB client
            self.client = chromadb.Client(
                Settings(
                    persist_directory=persist_dir,
                    anonymized_telemetry=False
                )
            )

            # Get or create collection
            self.collection = self.client.get_or_create_collection(
                name=collection_name,
                metadata={"description": "Code patterns and best practices for refactoring"}
            )

            logger.info(f"Vector store initialized with collection: {collection_name}")

        except Exception as e:
            logger.error(f"Failed to initialize vector store: {e}")
            raise

    def add_documents(
        self,
        documents: List[str],
        metadatas: Optional[List[Dict[str, Any]]] = None,
        ids: Optional[List[str]] = None
    ) -> bool:
        """
        Add documents to the vector store.

        Args:
            documents: List of document texts
            metadatas: Optional list of metadata dictionaries
            ids: Optional list of document IDs (generated if not provided)

        Returns:
            True if documents were added successfully
        """
        try:
            # Generate IDs if not provided
            if ids is None:
                import uuid
                ids = [str(uuid.uuid4()) for _ in documents]

            # Add documents to collection
            self.collection.add(
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )

            logger.info(f"Added {len(documents)} documents to vector store")
            return True

        except Exception as e:
            logger.error(f"Error adding documents: {e}")
            return False

    def search(
        self,
        query_text: str,
        n_results: int = 5,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Search for similar documents using semantic similarity.

        Args:
            query_text: Query text to search for
            n_results: Number of results to return
            filter_metadata: Optional metadata filters

        Returns:
            Dictionary with search results
        """
        try:
            # Build query parameters
            query_params = {
                "query_texts": [query_text],
                "n_results": n_results
            }

            # Add metadata filter if provided
            if filter_metadata:
                # Convert filter to ChromaDB format
                # Note: ChromaDB uses specific filter syntax
                where_filter = {}
                for key, value in filter_metadata.items():
                    where_filter[key] = {"$eq": value}

                query_params["where"] = where_filter

            # Perform search
            results = self.collection.query(**query_params)

            logger.info(f"Search returned {len(results.get('documents', [[]])[0])} results")
            return results

        except Exception as e:
            logger.error(f"Error searching vector store: {e}")
            return {"documents": [[]], "metadatas": [[]], "distances": [[]]}

    def get_document(self, doc_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve a specific document by ID.

        Args:
            doc_id: Document ID

        Returns:
            Document data or None if not found
        """
        try:
            result = self.collection.get(ids=[doc_id])

            if result and result['documents']:
                return {
                    "id": doc_id,
                    "document": result['documents'][0],
                    "metadata": result['metadatas'][0] if result['metadatas'] else {}
                }

            return None

        except Exception as e:
            logger.error(f"Error retrieving document: {e}")
            return None

    def delete_documents(self, ids: List[str]) -> bool:
        """
        Delete documents by IDs.

        Args:
            ids: List of document IDs to delete

        Returns:
            True if deletion succeeded
        """
        try:
            self.collection.delete(ids=ids)
            logger.info(f"Deleted {len(ids)} documents")
            return True

        except Exception as e:
            logger.error(f"Error deleting documents: {e}")
            return False

    def get_collection_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the collection.

        Returns:
            Dictionary with collection statistics
        """
        try:
            count = self.collection.count()

            return {
                "total_documents": count,
                "collection_name": self.collection.name,
                "metadata": self.collection.metadata
            }

        except Exception as e:
            logger.error(f"Error getting collection stats: {e}")
            return {
                "total_documents": 0,
                "collection_name": "unknown",
                "metadata": {}
            }

    def reset_collection(self) -> bool:
        """
        Reset the collection (delete all documents).

        WARNING: This deletes all stored documents.

        Returns:
            True if reset succeeded
        """
        try:
            # Delete and recreate collection
            self.client.delete_collection(self.collection.name)
            self.collection = self.client.create_collection(
                name=self.collection.name,
                metadata={"description": "Code patterns and best practices for refactoring"}
            )

            logger.warning("Vector store collection reset (all documents deleted)")
            return True

        except Exception as e:
            logger.error(f"Error resetting collection: {e}")
            return False
