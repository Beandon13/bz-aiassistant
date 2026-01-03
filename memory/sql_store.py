import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional

class SQLStore:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                folder TEXT NOT NULL,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                tags TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                source_conversation_id INTEGER,
                importance INTEGER DEFAULT 3,
                metadata TEXT
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                messages TEXT NOT NULL,
                summary TEXT,
                linked_memories TEXT
            )
        """)
        conn.commit()
        conn.close()

    def add_memory(self, folder: str, title: str, content: str,
                   tags: List[str] = None, importance: int = 3,
                   metadata: Dict = None, source_conversation_id: int = None) -> int:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO memories (folder, title, content, tags, importance, metadata, source_conversation_id)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (folder, title, content, ",".join(tags or []), importance,
              json.dumps(metadata or {}), source_conversation_id))
        memory_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return memory_id

    def get_memory(self, memory_id: int) -> Optional[Dict]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM memories WHERE id = ?", (memory_id,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return self._row_to_dict(row)
        return None

    def list_memories(self, folder: str = None) -> List[Dict]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        if folder:
            cursor.execute("SELECT * FROM memories WHERE folder = ?", (folder,))
        else:
            cursor.execute("SELECT * FROM memories ORDER BY created_at DESC")
        rows = cursor.fetchall()
        conn.close()
        return [self._row_to_dict(row) for row in rows]

    def update_memory(self, memory_id: int, **kwargs):
        valid_fields = ['folder', 'title', 'content', 'tags', 'importance', 'metadata']
        updates = [f"{k} = ?" for k in kwargs if k in valid_fields]
        values = [v for k, v in kwargs.items() if k in valid_fields]
        if updates:
            values.append(memory_id)
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(f"UPDATE memories SET {', '.join(updates)}, updated_at = CURRENT_TIMESTAMP WHERE id = ?", values)
            conn.commit()
            conn.close()

    def delete_memory(self, memory_id: int):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM memories WHERE id = ?", (memory_id,))
        conn.commit()
        conn.close()

    def add_conversation(self, messages: List[Dict], summary: str = None) -> int:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO conversations (messages, summary)
            VALUES (?, ?)
        """, (json.dumps(messages), summary))
        conv_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return conv_id

    def _row_to_dict(self, row) -> Dict:
        columns = ['id', 'folder', 'title', 'content', 'tags', 'created_at',
                   'updated_at', 'source_conversation_id', 'importance', 'metadata']
        return dict(zip(columns, row))
