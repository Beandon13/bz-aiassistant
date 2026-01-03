from typing import List, Dict, Optional
from .sql_store import SQLStore
from .vector_store import VectorStore

class MemoryManager:
    def __init__(self, sql_store: SQLStore, vector_store: VectorStore):
        self.sql = sql_store
        self.vector = vector_store

    def add_memory(self, folder: str, title: str, content: str,
                   tags: List[str] = None, importance: int = 3,
                   metadata: Dict = None) -> int:
        """Add memory to both SQL and vector store."""
        # Validate folder
        from config import Config
        if folder not in Config.MEMORY_FOLDERS:
            raise ValueError(f"Invalid folder. Must be one of: {Config.MEMORY_FOLDERS}")

        # Add to SQL
        memory_id = self.sql.add_memory(
            folder=folder, title=title, content=content,
            tags=tags, importance=importance, metadata=metadata
        )

        # Add to vector store
        self.vector.add_memory(
            memory_id=memory_id,
            content=content,
            metadata={"folder": folder, "importance": str(importance)}
        )

        return memory_id

    def search(self, query: str, n_results: int = 10,
               folder: Optional[str] = None) -> List[Dict]:
        """Search memories by semantic similarity."""
        results = self.vector.search(query, n_results, folder)

        # Enrich with SQL data
        enriched = []
        for result in results:
            mem_data = self.sql.get_memory(result['id'])
            if mem_data:
                mem_data['similarity'] = 1 - result['distance']
                enriched.append(mem_data)

        return enriched

    def get_memory(self, memory_id: int) -> Optional[Dict]:
        return self.sql.get_memory(memory_id)

    def list_memories(self, folder: Optional[str] = None) -> List[Dict]:
        return self.sql.list_memories(folder)

    def update_memory(self, memory_id: int, **kwargs):
        self.sql.update_memory(memory_id, **kwargs)

    def delete_memory(self, memory_id: int):
        self.vector.delete_memory(memory_id)
        self.sql.delete_memory(memory_id)
