import chromadb
from chromadb.config import Settings
import os
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class ChromaStore:
    def __init__(self, persist_directory: str = None):
        if persist_directory is None:
            persist_directory = os.getenv("CHROMA_DB_DIR", "./chroma_db")

        logger.info(f"Initializing ChromaDB at {persist_directory}")
        # Create directory if it doesn't exist
        os.makedirs(persist_directory, exist_ok=True)

        self.client = chromadb.PersistentClient(path=persist_directory)
        self.collection_name = "testcases_knowledge_base"

        # We handle embeddings manually via embeddings.py before inserting,
        # but you could also pass a custom embedding function here.
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"}
        )

    def add_texts(self, texts: List[str], metadatas: List[Dict[str, Any]], ids: List[str], embeddings: List[List[float]] = None):
        """Add documents to ChromaDB."""
        logger.info(f"Adding {len(texts)} texts to ChromaDB collection {self.collection_name}")
        self.collection.upsert(
            documents=texts,
            metadatas=metadatas,
            ids=ids,
            embeddings=embeddings
        )

    def search(self, query_embeddings: List[List[float]], n_results: int = 5) -> Dict[str, Any]:
        """Search similar documents by embeddings."""
        logger.info(f"Searching ChromaDB collection {self.collection_name}")
        results = self.collection.query(
            query_embeddings=query_embeddings,
            n_results=n_results,
            include=["documents", "metadatas", "distances"]
        )
        return results

# Singleton
_chroma_store_instance = None

def get_chroma_store() -> ChromaStore:
    global _chroma_store_instance
    if _chroma_store_instance is None:
        _chroma_store_instance = ChromaStore()
    return _chroma_store_instance