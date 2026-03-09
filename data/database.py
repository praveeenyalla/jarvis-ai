"""
JARVIS AI - Database Layer
SQLite database for persistent memory storage
"""
import sqlite3
from pathlib import Path
from typing import List, Dict, Optional, Any
from datetime import datetime
import json

class Database:
    """Database manager for JARVIS memory"""
    
    def __init__(self, db_path: Path):
        """Initialize database connection"""
        self.db_path = db_path
        self.conn = None
        self.cursor = None
        self.connect()
        self.create_tables()
    
    def connect(self):
        """Establish database connection"""
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.cursor = self.conn.cursor()
    
    def create_tables(self):
        """Create database tables"""
        
        # Conversations table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                user_input TEXT NOT NULL,
                assistant_response TEXT NOT NULL,
                context TEXT,
                metadata TEXT
            )
        ''')
        
        # Knowledge base table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS knowledge (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic TEXT NOT NULL,
                content TEXT NOT NULL,
                source TEXT,
                timestamp TEXT NOT NULL,
                keywords TEXT,
                metadata TEXT
            )
        ''')
        
        # User preferences table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS preferences (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        ''')
        
        # Tasks table
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                description TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL,
                completed_at TEXT,
                result TEXT,
                metadata TEXT
            )
        ''')
        
        self.conn.commit()
    
    def add_conversation(self, user_input: str, assistant_response: str, 
                        context: Optional[str] = None, metadata: Optional[Dict] = None):
        """Add conversation to history"""
        timestamp = datetime.now().isoformat()
        metadata_json = json.dumps(metadata) if metadata else None
        
        self.cursor.execute('''
            INSERT INTO conversations (timestamp, user_input, assistant_response, context, metadata)
            VALUES (?, ?, ?, ?, ?)
        ''', (timestamp, user_input, assistant_response, context, metadata_json))
        self.conn.commit()
    
    def get_recent_conversations(self, limit: int = 10) -> List[Dict]:
        """Get recent conversations"""
        self.cursor.execute('''
            SELECT * FROM conversations 
            ORDER BY timestamp DESC 
            LIMIT ?
        ''', (limit,))
        
        rows = self.cursor.fetchall()
        return [dict(row) for row in rows]

    def get_conversation_count(self) -> int:
        """Get total number of stored conversations"""
        self.cursor.execute("SELECT COUNT(*) AS total FROM conversations")
        row = self.cursor.fetchone()
        return int(row["total"]) if row else 0
    
    def add_knowledge(self, topic: str, content: str, source: Optional[str] = None,
                     keywords: Optional[List[str]] = None, metadata: Optional[Dict] = None):
        """Add knowledge to database"""
        timestamp = datetime.now().isoformat()
        keywords_json = json.dumps(keywords) if keywords else None
        metadata_json = json.dumps(metadata) if metadata else None
        
        self.cursor.execute('''
            INSERT INTO knowledge (topic, content, source, timestamp, keywords, metadata)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (topic, content, source, timestamp, keywords_json, metadata_json))
        self.conn.commit()
    
    def search_knowledge(self, query: str, limit: int = 5) -> List[Dict]:
        """Search knowledge base"""
        self.cursor.execute('''
            SELECT * FROM knowledge 
            WHERE topic LIKE ? OR content LIKE ? OR keywords LIKE ?
            ORDER BY timestamp DESC
            LIMIT ?
        ''', (f'%{query}%', f'%{query}%', f'%{query}%', limit))
        
        rows = self.cursor.fetchall()
        return [dict(row) for row in rows]
    
    def set_preference(self, key: str, value: Any):
        """Set user preference"""
        updated_at = datetime.now().isoformat()
        value_str = json.dumps(value) if not isinstance(value, str) else value
        
        self.cursor.execute('''
            INSERT OR REPLACE INTO preferences (key, value, updated_at)
            VALUES (?, ?, ?)
        ''', (key, value_str, updated_at))
        self.conn.commit()
    
    def get_preference(self, key: str, default: Any = None) -> Any:
        """Get user preference"""
        self.cursor.execute('''
            SELECT value FROM preferences WHERE key = ?
        ''', (key,))
        
        row = self.cursor.fetchone()
        if row:
            try:
                return json.loads(row['value'])
            except:
                return row['value']
        return default
    
    def add_task(self, description: str, metadata: Optional[Dict] = None) -> int:
        """Add task to database"""
        created_at = datetime.now().isoformat()
        metadata_json = json.dumps(metadata) if metadata else None
        
        self.cursor.execute('''
            INSERT INTO tasks (description, status, created_at, metadata)
            VALUES (?, 'pending', ?, ?)
        ''', (description, created_at, metadata_json))
        self.conn.commit()
        return self.cursor.lastrowid
    
    def update_task(self, task_id: int, status: str, result: Optional[str] = None):
        """Update task status"""
        completed_at = datetime.now().isoformat() if status == 'completed' else None
        
        self.cursor.execute('''
            UPDATE tasks 
            SET status = ?, completed_at = ?, result = ?
            WHERE id = ?
        ''', (status, completed_at, result, task_id))
        self.conn.commit()

    def get_recent_tasks(self, limit: int = 10, status: Optional[str] = None) -> List[Dict]:
        """Get recent tasks, optionally filtered by status"""
        if status:
            self.cursor.execute(
                '''
                SELECT * FROM tasks
                WHERE status = ?
                ORDER BY created_at DESC
                LIMIT ?
                ''',
                (status, limit),
            )
        else:
            self.cursor.execute(
                '''
                SELECT * FROM tasks
                ORDER BY created_at DESC
                LIMIT ?
                ''',
                (limit,),
            )

        rows = self.cursor.fetchall()
        return [dict(row) for row in rows]

    def get_task_count(self, status: Optional[str] = None) -> int:
        """Get task count, optionally filtered by status"""
        if status:
            self.cursor.execute("SELECT COUNT(*) AS total FROM tasks WHERE status = ?", (status,))
        else:
            self.cursor.execute("SELECT COUNT(*) AS total FROM tasks")
        row = self.cursor.fetchone()
        return int(row["total"]) if row else 0
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
