"""
Memory Store - Simple storage mechanism for the Memory Agent.
"""

from typing import Dict, List, Any, Optional
import json
import os
from datetime import datetime


class MemoryStore:
    """Simple file-based memory store for the agent."""
    
    def __init__(self, storage_path: str = "memory_store.json"):
        """Initialize the memory store.
        
        Args:
            storage_path: Path to the storage file
        """
        self.storage_path = storage_path
        self.memories: Dict[str, Any] = {}
        self.load_memories()
    
    def load_memories(self) -> None:
        """Load memories from storage file."""
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, 'r', encoding='utf-8') as f:
                    self.memories = json.load(f)
            except (json.JSONDecodeError, IOError):
                self.memories = {}
    
    def save_memories(self) -> None:
        """Save memories to storage file."""
        try:
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                json.dump(self.memories, f, indent=2, ensure_ascii=False)
        except IOError as e:
            print(f"Error saving memories: {e}")
    
    def store_memory(self, key: str, value: Any, metadata: Optional[Dict] = None) -> None:
        """Store a memory.
        
        Args:
            key: Memory key/identifier
            value: Memory value
            metadata: Optional metadata for the memory
        """
        memory_entry = {
            "value": value,
            "timestamp": datetime.now().isoformat(),
            "metadata": metadata or {}
        }
        self.memories[key] = memory_entry
        self.save_memories()
    
    def get_memory(self, key: str) -> Optional[Any]:
        """Retrieve a memory by key.
        
        Args:
            key: Memory key
            
        Returns:
            Memory value or None if not found
        """
        memory_entry = self.memories.get(key)
        return memory_entry["value"] if memory_entry else None
    
    def get_memory_with_metadata(self, key: str) -> Optional[Dict]:
        """Retrieve a memory with its metadata.
        
        Args:
            key: Memory key
            
        Returns:
            Complete memory entry or None if not found
        """
        return self.memories.get(key)
    
    def list_memories(self) -> List[str]:
        """List all memory keys.
        
        Returns:
            List of memory keys
        """
        return list(self.memories.keys())
    
    def search_memories(self, query: str) -> List[str]:
        """Search for memories containing the query string.
        
        Args:
            query: Search query
            
        Returns:
            List of matching memory keys
        """
        query_lower = query.lower()
        matching_keys = []
        
        for key, memory_entry in self.memories.items():
            value_str = str(memory_entry["value"]).lower()
            if query_lower in key.lower() or query_lower in value_str:
                matching_keys.append(key)
        
        return matching_keys
    
    def delete_memory(self, key: str) -> bool:
        """Delete a memory.
        
        Args:
            key: Memory key to delete
            
        Returns:
            True if deleted, False if not found
        """
        if key in self.memories:
            del self.memories[key]
            self.save_memories()
            return True
        return False
    
    def clear_all_memories(self) -> None:
        """Clear all memories."""
        self.memories = {}
        self.save_memories()
    
    def get_memory_count(self) -> int:
        """Get the total number of stored memories.
        
        Returns:
            Number of memories
        """
        return len(self.memories)