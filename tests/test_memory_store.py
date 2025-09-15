"""
Tests for MemoryStore class.
"""

import pytest
import os
import tempfile
import json
from memory_agent.memory_store import MemoryStore


class TestMemoryStore:
    """Test cases for MemoryStore."""
    
    def setup_method(self):
        """Set up test environment."""
        # Create a temporary file for testing
        self.temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False)
        self.temp_file.close()
        self.store = MemoryStore(self.temp_file.name)
    
    def teardown_method(self):
        """Clean up test environment."""
        if os.path.exists(self.temp_file.name):
            os.unlink(self.temp_file.name)
    
    def test_store_and_get_memory(self):
        """Test storing and retrieving memories."""
        # Store a memory
        self.store.store_memory("test_key", "test_value")
        
        # Retrieve the memory
        result = self.store.get_memory("test_key")
        assert result == "test_value"
    
    def test_store_memory_with_metadata(self):
        """Test storing memory with metadata."""
        metadata = {"type": "test", "importance": "high"}
        self.store.store_memory("test_key", "test_value", metadata)
        
        # Get memory with metadata
        result = self.store.get_memory_with_metadata("test_key")
        assert result["value"] == "test_value"
        assert result["metadata"] == metadata
        assert "timestamp" in result
    
    def test_list_memories(self):
        """Test listing all memory keys."""
        self.store.store_memory("key1", "value1")
        self.store.store_memory("key2", "value2")
        
        keys = self.store.list_memories()
        assert "key1" in keys
        assert "key2" in keys
        assert len(keys) == 2
    
    def test_search_memories(self):
        """Test searching memories."""
        self.store.store_memory("user_name", "John Doe")
        self.store.store_memory("user_age", 30)
        self.store.store_memory("favorite_color", "blue")
        
        # Search by key
        results = self.store.search_memories("user")
        assert "user_name" in results
        assert "user_age" in results
        
        # Search by value
        results = self.store.search_memories("john")
        assert "user_name" in results
    
    def test_delete_memory(self):
        """Test deleting memories."""
        self.store.store_memory("test_key", "test_value")
        
        # Verify it exists
        assert self.store.get_memory("test_key") == "test_value"
        
        # Delete it
        result = self.store.delete_memory("test_key")
        assert result is True
        
        # Verify it's gone
        assert self.store.get_memory("test_key") is None
        
        # Try to delete non-existent key
        result = self.store.delete_memory("non_existent")
        assert result is False
    
    def test_clear_all_memories(self):
        """Test clearing all memories."""
        self.store.store_memory("key1", "value1")
        self.store.store_memory("key2", "value2")
        
        assert self.store.get_memory_count() == 2
        
        self.store.clear_all_memories()
        assert self.store.get_memory_count() == 0
        assert len(self.store.list_memories()) == 0
    
    def test_memory_persistence(self):
        """Test that memories persist across store instances."""
        # Store a memory
        self.store.store_memory("persistent_key", "persistent_value")
        
        # Create a new store instance with the same file
        new_store = MemoryStore(self.temp_file.name)
        
        # Verify the memory is still there
        result = new_store.get_memory("persistent_key")
        assert result == "persistent_value"
    
    def test_get_memory_count(self):
        """Test getting memory count."""
        assert self.store.get_memory_count() == 0
        
        self.store.store_memory("key1", "value1")
        assert self.store.get_memory_count() == 1
        
        self.store.store_memory("key2", "value2")
        assert self.store.get_memory_count() == 2