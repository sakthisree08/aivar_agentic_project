"""
Database Layer - SQLite persistence for meetings, actions, and logs
"""

import sqlite3
import json
from typing import List, Dict, Any, Optional
from datetime import datetime
from config import Config
from models import ActionItem, Meeting, AuditLog

class Database:
    """SQLite database handler"""
    
    def __init__(self, db_path: str = None):
        self.db_path = db_path or Config.DATABASE_PATH
        self._init_tables()
    
    def _get_connection(self):
        """Get database connection"""
        return sqlite3.connect(self.db_path)
    
    def _init_tables(self):
        """Create tables if they don't exist"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # Meetings table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS meetings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    notes TEXT NOT NULL,
                    session_id TEXT NOT NULL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    processed BOOLEAN DEFAULT 0,
                    iteration_count INTEGER DEFAULT 0,
                    result TEXT
                )
            ''')
            
            # Action items table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS action_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    meeting_id INTEGER NOT NULL,
                    task TEXT NOT NULL,
                    owner TEXT DEFAULT 'Unknown',
                    deadline TEXT DEFAULT 'Not specified',
                    priority TEXT DEFAULT 'unknown',
                    status TEXT DEFAULT 'pending',
                    source_text TEXT,
                    needs_clarification BOOLEAN DEFAULT 0,
                    confidence REAL DEFAULT 0.5,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (meeting_id) REFERENCES meetings(id)
                )
            ''')
            
            # Audit logs table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS audit_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    meeting_id INTEGER,
                    iteration INTEGER NOT NULL,
                    step TEXT NOT NULL,
                    tool TEXT,
                    input_summary TEXT,
                    output_summary TEXT,
                    status TEXT NOT NULL,
                    error TEXT,
                    duration REAL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (meeting_id) REFERENCES meetings(id)
                )
            ''')
            
            conn.commit()
    
    def save_meeting(self, notes: str, session_id: str, result: str = None) -> int:
        """Save a meeting and return its ID"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO meetings (notes, session_id, processed, result)
                VALUES (?, ?, ?, ?)
            ''', (notes, session_id, True, result))
            conn.commit()
            return cursor.lastrowid
    
    def save_action_items(self, meeting_id: int, items: List[ActionItem]):
        """Save action items for a meeting"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            for item in items:
                cursor.execute('''
                    INSERT INTO action_items (
                        meeting_id, task, owner, deadline, priority, 
                        status, source_text, needs_clarification, confidence
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    meeting_id,
                    item.task,
                    item.owner,
                    item.deadline,
                    item.priority.value if hasattr(item.priority, 'value') else str(item.priority),
                    item.status.value if hasattr(item.status, 'value') else str(item.status),
                    item.source_text,
                    1 if item.needs_clarification else 0,
                    item.confidence
                ))
            conn.commit()
    
    def save_audit_log(self, log: Dict[str, Any]):
        """Save an audit log entry"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO audit_logs (
                    meeting_id, iteration, step, tool, 
                    input_summary, output_summary, status, error, duration
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                log.get('meeting_id'),
                log.get('iteration', 0),
                log.get('step', ''),
                log.get('tool', ''),
                log.get('input_summary', ''),
                log.get('output_summary', ''),
                log.get('status', ''),
                log.get('error'),
                log.get('duration', 0)
            ))
            conn.commit()
    
    def get_meeting(self, meeting_id: int) -> Optional[Dict]:
        """Get a meeting by ID"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM meetings WHERE id = ?', (meeting_id,))
            row = cursor.fetchone()
            if row:
                columns = [description[0] for description in cursor.description]
                return dict(zip(columns, row))
            return None
    
    def get_action_items(self, meeting_id: int) -> List[Dict]:
        """Get action items for a meeting"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM action_items WHERE meeting_id = ?', (meeting_id,))
            rows = cursor.fetchall()
            columns = [description[0] for description in cursor.description]
            return [dict(zip(columns, row)) for row in rows]
    
    def get_audit_logs(self, meeting_id: int = None) -> List[Dict]:
        """Get audit logs, optionally filtered by meeting_id"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            if meeting_id:
                cursor.execute('SELECT * FROM audit_logs WHERE meeting_id = ? ORDER BY timestamp', (meeting_id,))
            else:
                cursor.execute('SELECT * FROM audit_logs ORDER BY timestamp DESC LIMIT 100')
            rows = cursor.fetchall()
            columns = [description[0] for description in cursor.description]
            return [dict(zip(columns, row)) for row in rows]

# Singleton instance
_db = None

def get_db() -> Database:
    """Get singleton database instance"""
    global _db
    if _db is None:
        _db = Database()
    return _db