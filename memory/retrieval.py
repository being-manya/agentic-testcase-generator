from memory.embeddings import get_embedding_model
from memory.chroma_store import get_chroma_store
import uuid
import json
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class RetrievalService:
    def __init__(self):
        self.embedding_model = get_embedding_model()
        self.chroma_store = get_chroma_store()

    def store_data(self, data_type: str, content: str, metadata: Dict[str, Any] = None) -> str:
        """
        Store test cases, requirements, or bug reports.
        data_type: 'requirement', 'test_case', 'bug_report', 'execution_failure'
        """
        doc_id = str(uuid.uuid4())
        if metadata is None:
            metadata = {}
        metadata['type'] = data_type

        embedding = self.embedding_model.embed_query(content)

        self.chroma_store.add_texts(
            texts=[content],
            metadatas=[metadata],
            ids=[doc_id],
            embeddings=[embedding]
        )
        logger.info(f"Stored {data_type} with ID: {doc_id}")
        return doc_id

    def retrieve_similar(self, query: str, n_results: int = 3) -> List[Dict[str, Any]]:
        """Retrieve similar historical test cases or bugs based on the query."""
        query_embedding = self.embedding_model.embed_query(query)
        results = self.chroma_store.search([query_embedding], n_results=n_results)

        formatted_results = []
        if results and results.get('documents') and results['documents'][0]:
            for i in range(len(results['documents'][0])):
                formatted_results.append({
                    "content": results['documents'][0][i],
                    "metadata": results['metadatas'][0][i],
                    "distance": results['distances'][0][i] if 'distances' in results and results['distances'] else None
                })

        return formatted_results

def get_retrieval_service() -> RetrievalService:
    return RetrievalService()