"""
Memory Agent - Main agent class with memory capabilities.
"""

from typing import Dict, List, Any, Optional
import os
from datetime import datetime

from .memory_store import MemoryStore


class MemoryAgent:
    """An AI agent with memory capabilities."""
    
    def __init__(self, name: str = "MemoryAgent", storage_path: Optional[str] = None):
        """Initialize the Memory Agent.
        
        Args:
            name: Name of the agent
            storage_path: Path to memory storage file
        """
        self.name = name
        self.memory_store = MemoryStore(storage_path or f"{name.lower()}_memory.json")
        self.conversation_history: List[Dict[str, Any]] = []
        
        # Store agent initialization
        self.memory_store.store_memory(
            "agent_info",
            {
                "name": self.name,
                "initialized_at": datetime.now().isoformat(),
                "version": "0.1.0"
            }
        )
    
    def remember(self, key: str, value: Any, metadata: Optional[Dict] = None) -> None:
        """Store a memory.
        
        Args:
            key: Memory key
            value: Value to remember
            metadata: Optional metadata
        """
        self.memory_store.store_memory(key, value, metadata)
    
    def recall(self, key: str) -> Optional[Any]:
        """Recall a memory by key.
        
        Args:
            key: Memory key
            
        Returns:
            Memory value or None if not found
        """
        return self.memory_store.get_memory(key)
    
    def search_memories(self, query: str) -> List[str]:
        """Search for memories.
        
        Args:
            query: Search query
            
        Returns:
            List of matching memory keys
        """
        return self.memory_store.search_memories(query)
    
    def forget(self, key: str) -> bool:
        """Forget a memory.
        
        Args:
            key: Memory key to forget
            
        Returns:
            True if forgotten, False if not found
        """
        return self.memory_store.delete_memory(key)
    
    def list_all_memories(self) -> List[str]:
        """List all memory keys.
        
        Returns:
            List of all memory keys
        """
        return self.memory_store.list_memories()
    
    def add_to_conversation(self, role: str, content: str) -> None:
        """Add a message to conversation history.
        
        Args:
            role: Role of the speaker (user, assistant, system)
            content: Message content
        """
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        }
        self.conversation_history.append(message)
        
        # Also store in persistent memory
        conversation_key = f"conversation_{len(self.conversation_history)}"
        self.remember(conversation_key, message)
    
    def get_conversation_history(self, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """Get conversation history.
        
        Args:
            limit: Optional limit on number of messages to return
            
        Returns:
            List of conversation messages
        """
        if limit:
            return self.conversation_history[-limit:]
        return self.conversation_history
    
    def process_input(self, user_input: str) -> str:
        """Process user input and generate a response.
        
        Args:
            user_input: User's input message
            
        Returns:
            Agent's response
        """
        # Add user input to conversation
        self.add_to_conversation("user", user_input)
        
        # Simple response logic (can be enhanced with actual AI)
        response = self._generate_response(user_input)
        
        # Add response to conversation
        self.add_to_conversation("assistant", response)
        
        return response
    
    def _generate_response(self, user_input: str) -> str:
        """Generate a response based on user input and memories.
        
        Args:
            user_input: User's input
            
        Returns:
            Generated response
        """
        user_input_lower = user_input.lower()
        
        # Check for memory-related commands
        if "remember" in user_input_lower:
            return "I'll remember that for you!"
        elif "recall" in user_input_lower or "what do you remember" in user_input_lower:
            memories = self.list_all_memories()
            if memories:
                return f"I remember {len(memories)} things. Some keys: {', '.join(memories[:5])}"
            else:
                return "I don't have any specific memories stored yet."
        elif "forget" in user_input_lower:
            return "I can forget things if you tell me what to forget."
        elif "search" in user_input_lower:
            return "I can search through my memories if you give me a query."
        else:
            # Search for relevant memories
            relevant_memories = self.search_memories(user_input)
            if relevant_memories:
                memory_info = f"I found some relevant memories: {', '.join(relevant_memories[:3])}"
                return f"Hello! {memory_info}. How can I help you today?"
            else:
                return f"Hello! I'm {self.name}. How can I help you today?"
    
    def get_agent_status(self) -> Dict[str, Any]:
        """Get agent status information.
        
        Returns:
            Dictionary with agent status
        """
        return {
            "name": self.name,
            "memory_count": self.memory_store.get_memory_count(),
            "conversation_length": len(self.conversation_history),
            "last_activity": datetime.now().isoformat()
        }
    
    def clear_conversation(self) -> None:
        """Clear conversation history."""
        self.conversation_history = []
    
    def clear_all_memories(self) -> None:
        """Clear all memories (use with caution)."""
        self.memory_store.clear_all_memories()
        self.clear_conversation()