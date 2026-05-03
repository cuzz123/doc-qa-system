from pydantic import BaseModel
from typing import List, Optional
import sqlite3, json, time
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "data" / "chat_history.db"

def init_db():
    """初始化 SQLite 数据库"""
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("""
        CREATE TABLE IF NOT EXISTS documents (
            id TEXT PRIMARY KEY,
            filename TEXT NOT NULL,
            size INTEGER NOT NULL,
            created_at REAL NOT NULL,
            status TEXT DEFAULT 'pending'
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id TEXT PRIMARY KEY,
            document_id TEXT,
            question TEXT NOT NULL,
            answer TEXT NOT NULL,
            created_at REAL NOT NULL
        )
    """)
    conn.commit()
    conn.close()

class Document(BaseModel):
    id: str
    filename: str
    size: int
    created_at: float
    status: str = "pending"

class ChatHistory(BaseModel):
    question: str
    answer: str
    created_at: float
