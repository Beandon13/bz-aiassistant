import chromadb
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Optional

class VectorStore:
    def __init__(self, persist_dir: str, model_name: str, device: str = "cpu"):
        self.client = chromadb.PersistentClient(path=persist_dir)
        self.embedding_model = SentenceTransformer(model_name, device=device)
        self.collection = self.client.get_or_create_collection(
            name="memories",
            metadata={"hnsw:space": "cosine"}
        )

    def add_memory(self, memory_id: int, content: str, metadata: Dict):
        embedding = self.embedding_model.encode(content).tolist()
        self.collection.add(
            ids=[str(memory_id)],
            embeddings=[embedding],
            documents=[content],
            metadatas=[metadata]
        )

    def search(self, query: str, n_results: int = 10,
               folder_filter: Optional[str] = None) -> List[Dict]:
        query_embedding = self.embedding_model.encode(query).tolist()
        where_clause = {"folder": folder_filter} if folder_filter else None

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=where_clause
        )

        return self._format_results(results)

    def delete_memory(self, memory_id: int):
        self.collection.delete(ids=[str(memory_id)])

    def _format_results(self, results) -> List[Dict]:
        formatted = []
        if results['ids'] and results['ids'][0]:
            for i, mem_id in enumerate(results['ids'][0]):
                formatted.append({
                    'id': int(mem_id),
                    'content': results['documents'][0][i],
                    'metadata': results['metadatas'][0][i],
                    'distance': results['distances'][0][i]
                })
        return formatted
