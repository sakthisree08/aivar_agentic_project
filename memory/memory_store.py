"""
Memory Store Module
Provides persistent memory with save, recall, and clear operations
Milestone 2: Memory Integration
"""

import json
import os
from typing import Optional, List, Dict, Any
from datetime import datetime
from config import Config
from models import MemoryItem

class MemoryStore:
    """
    Simple JSON-based memory store
    Supports:
    - save(): Store information
    - recall(): Retrieve relevant context
    - clear(): Reset session
    """
    
    def __init__(self, memory_path: str = None):
        self.memory_path = memory_path or Config.MEMORY_PATH
        self._ensure_file_exists()
        self._cache = {}  # In-memory cache for speed
    
    def _ensure_file_exists(self):
        """Create memory file if it doesn't exist"""
        if not os.path.exists(self.memory_path):
            with open(self.memory_path, 'w') as f:
                json.dump({"sessions": {}}, f, indent=2)
    
    def _load_memory(self) -> Dict:
        """Load all memory from file"""
        try:
            with open(self.memory_path, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return {"sessions": {}}
    
    def _save_memory(self, data: Dict):
        """Save memory to file"""
        with open(self.memory_path, 'w') as f:
            json.dump(data, f, indent=2, default=str)
    
    def save(self, session_id: str, key: str, value: str) -> bool:
        """
        Save information to memory
        
        Args:
            session_id: Unique session identifier
            key: Memory key (e.g., "preference", "last_meeting")
            value: Value to store
            
        Returns:
            bool: Success status
        """
        try:
            data = self._load_memory()
            
            if session_id not in data["sessions"]:
                data["sessions"][session_id] = {}
            
            # Store with timestamp
            data["sessions"][session_id][key] = {
                "value": value,
                "timestamp": datetime.now().isoformat(),
                "updated": True
            }
            
            self._save_memory(data)
            
            # Update cache
            if session_id not in self._cache:
                self._cache[session_id] = {}
            self._cache[session_id][key] = value
            
            return True
            
        except Exception as e:
            print(f"Error saving memory: {e}")
            return False
    
    def recall(self, session_id: str, query: str = None) -> Dict[str, Any]:
        """
        Recall memory from a session
        
        Args:
            session_id: Session identifier
            query: Optional query to filter memory (if None, returns all)
            
        Returns:
            Dict: Relevant memory entries
        """
        try:
            data = self._load_memory()
            
            if session_id not in data["sessions"]:
                return {}
            
            session_memory = data["sessions"][session_id]
            
            # If no query, return all memory
            if not query:
                return {
                    key: item["value"] 
                    for key, item in session_memory.items()
                }
            
            # Search for relevant memory
            # Simple keyword matching (can be enhanced)
            relevant = {}
            query_lower = query.lower()
            
            for key, item in session_memory.items():
                # Check if query matches key or value
                if query_lower in key.lower() or query_lower in item["value"].lower():
                    relevant[key] = item["value"]
            
            return relevant
            
        except Exception as e:
            print(f"Error recalling memory: {e}")
            return {}
    
    def clear(self, session_id: str) -> bool:
        """
        Clear all memory for a session
        
        Args:
            session_id: Session to clear
            
        Returns:
            bool: Success status
        """
        try:
            data = self._load_memory()
            
            if session_id in data["sessions"]:
                data["sessions"][session_id] = {}
                self._save_memory(data)
                
                # Clear cache
                if session_id in self._cache:
                    del self._cache[session_id]
            
            return True
            
        except Exception as e:
            print(f"Error clearing memory: {e}")
            return False
    
    def get_all_sessions(self) -> List[str]:
        """Get all session IDs"""
        data = self._load_memory()
        return list(data["sessions"].keys())
    
    def recall_by_preference(self, session_id: str, preference_key: str) -> Optional[str]:
        """
        Convenience method to recall a specific preference
        
        Args:
            session_id: Session ID
            preference_key: Key to look up
            
        Returns:
            Optional[str]: Preference value or None
        """
        memory = self.recall(session_id)
        return memory.get(preference_key)
    
    def update_context(self, session_id: str, context: Dict) -> bool:
        """
        Batch update memory with context
        
        Args:
            session_id: Session ID
            context: Dict of key-value pairs to save
            
        Returns:
            bool: All updates successful
        """
        success = True
        for key, value in context.items():
            if not self.save(session_id, key, value):
                success = False
        return success


# Singleton instance
_memory_store = None

def get_memory_store() -> MemoryStore:
    """Get singleton memory store instance"""
    global _memory_store
    if _memory_store is None:
        _memory_store = MemoryStore()
    return _memory_store