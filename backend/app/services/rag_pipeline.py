"""
RAG pipeline utilities: chunking and indexing code into the VectorStore
and convenient retrieval helpers used by the refactor engine.

This module uses langchain's text splitter to chunk code and the
existing VectorStore wrapper (which uses ChromaDB) to persist code
chunks for retrieval.
"""
from typing import List, Dict, Any, Optional
import os
from app.database.vector_store import VectorStore
from app.utils.logger import get_logger

logger = get_logger(__name__)

try:
    # Local import optional: langchain may be installed in the environment
    from langchain.text_splitter import RecursiveCharacterTextSplitter
except Exception:
    RecursiveCharacterTextSplitter = None


class RAGPipeline:
    """Simple pipeline to chunk code and index/retrieve from VectorStore."""

    def __init__(self, persist_dir: Optional[str] = None):
        self.persist_dir = persist_dir or os.getenv("CHROMA_PERSIST_DIRECTORY", "./data/chroma")
        self.store = VectorStore()

    def index_code(self, code: str, language: str = "python", chunk_size: int = 1000, chunk_overlap: int = 200) -> bool:
        """Chunk the provided code and add it to the vector store.

        Returns True on success.
        """
        try:
            if RecursiveCharacterTextSplitter is None:
                logger.warning("langchain not available: falling back to single-chunk indexing")
                docs = [code]
            else:
                splitter = RecursiveCharacterTextSplitter(
                    chunk_size=chunk_size,
                    chunk_overlap=chunk_overlap,
                    separators=["\n\n", "\n", " ", ""]
                )
                docs = splitter.split_text(code)

            metadatas = [{"language": language, "type": "code_chunk"} for _ in docs]

            return self.store.add_documents(documents=docs, metadatas=metadatas)

        except Exception as e:
            logger.error(f"Error indexing code into RAG pipeline: {e}")
            return False

    def retrieve(self, query: str, top_k: int = 5, language: Optional[str] = None) -> List[Dict[str, Any]]:
        """Retrieve relevant chunks for a query."""
        try:
            filter_metadata = {"language": language} if language else None
            results = self.store.search(query_text=query, n_results=top_k, filter_metadata=filter_metadata)

            documents = results.get("documents", [[]])[0]
            metadatas = results.get("metadatas", [[]])[0]
            distances = results.get("distances", [[]])[0]

            formatted = []
            for i, doc in enumerate(documents):
                formatted.append({
                    "content": doc,
                    "metadata": metadatas[i] if i < len(metadatas) else {},
                    "distance": distances[i] if i < len(distances) else None
                })

            return formatted

        except Exception as e:
            logger.error(f"Error retrieving from RAG pipeline: {e}")
            return []
