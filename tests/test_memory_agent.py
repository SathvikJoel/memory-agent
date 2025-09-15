"""
Tests for MemoryAgent class.
"""

import pytest
import os
import tempfile
from memory_agent.memory_agent import MemoryAgent


class TestMemoryAgent:
    """Test cases for MemoryAgent."""
    
    def setup_method(self):
        """Set up test environment."""
        # Create a temporary file for testing
        self.temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False)
        self.temp_file.close()
        self.agent = MemoryAgent("TestAgent", self.temp_file.name)
    
    def teardown_method(self):
        """Clean up test environment."""
        if os.path.exists(self.temp_file.name):
            os.unlink(self.temp_file.name)
    
    def test_agent_initialization(self):
        """Test agent initialization."""
        assert self.agent.name == "TestAgent"
        assert self.agent.memory_store is not None
        
        # Check that agent info is stored
        agent_info = self.agent.recall("agent_info")
        assert agent_info["name"] == "TestAgent"
        assert "initialized_at" in agent_info
    
    def test_remember_and_recall(self):
        """Test remembering and recalling information."""
        self.agent.remember("user_name", "Alice")
        result = self.agent.recall("user_name")
        assert result == "Alice"
    
    def test_conversation_handling(self):
        """Test conversation history management."""
        self.agent.add_to_conversation("user", "Hello")
        self.agent.add_to_conversation("assistant", "Hi there!")
        
        history = self.agent.get_conversation_history()
        assert len(history) == 2
        assert history[0]["role"] == "user"
        assert history[0]["content"] == "Hello"
        assert history[1]["role"] == "assistant"
        assert history[1]["content"] == "Hi there!"
    
    def test_conversation_limit(self):
        """Test conversation history with limit."""
        for i in range(5):
            self.agent.add_to_conversation("user", f"Message {i}")
        
        limited_history = self.agent.get_conversation_history(limit=3)
        assert len(limited_history) == 3
        assert limited_history[0]["content"] == "Message 2"
    
    def test_process_input(self):
        """Test processing user input."""
        response = self.agent.process_input("Hello")
        assert isinstance(response, str)
        assert len(response) > 0
        
        # Check that conversation was recorded
        history = self.agent.get_conversation_history()
        assert len(history) == 2  # user input + agent response
        assert history[0]["role"] == "user"
        assert history[1]["role"] == "assistant"
    
    def test_memory_commands(self):
        """Test memory-related commands."""
        # Test remember command
        response = self.agent.process_input("Please remember this")
        assert "remember" in response.lower()
        
        # Test recall command
        response = self.agent.process_input("What do you remember?")
        assert "remember" in response.lower()
    
    def test_search_memories(self):
        """Test searching memories."""
        self.agent.remember("favorite_food", "pizza")
        self.agent.remember("favorite_color", "blue")
        
        results = self.agent.search_memories("favorite")
        assert "favorite_food" in results
        assert "favorite_color" in results
    
    def test_forget_memory(self):
        """Test forgetting memories."""
        self.agent.remember("temporary_info", "temp data")
        assert self.agent.recall("temporary_info") == "temp data"
        
        result = self.agent.forget("temporary_info")
        assert result is True
        assert self.agent.recall("temporary_info") is None
    
    def test_list_all_memories(self):
        """Test listing all memories."""
        self.agent.remember("key1", "value1")
        self.agent.remember("key2", "value2")
        
        memories = self.agent.list_all_memories()
        assert "key1" in memories
        assert "key2" in memories
        assert "agent_info" in memories  # from initialization
    
    def test_agent_status(self):
        """Test getting agent status."""
        self.agent.remember("test_key", "test_value")
        self.agent.add_to_conversation("user", "Hello")
        
        status = self.agent.get_agent_status()
        assert status["name"] == "TestAgent"
        assert status["memory_count"] > 0
        assert status["conversation_length"] > 0
        assert "last_activity" in status
    
    def test_clear_conversation(self):
        """Test clearing conversation history."""
        self.agent.add_to_conversation("user", "Hello")
        self.agent.add_to_conversation("assistant", "Hi")
        
        assert len(self.agent.get_conversation_history()) == 2
        
        self.agent.clear_conversation()
        assert len(self.agent.get_conversation_history()) == 0
    
    def test_clear_all_memories(self):
        """Test clearing all memories."""
        self.agent.remember("test_key", "test_value")
        self.agent.add_to_conversation("user", "Hello")
        
        assert len(self.agent.list_all_memories()) > 0
        assert len(self.agent.get_conversation_history()) > 0
        
        self.agent.clear_all_memories()
        assert len(self.agent.list_all_memories()) == 0
        assert len(self.agent.get_conversation_history()) == 0