"""
Example usage of the Memory Agent.

This script demonstrates how to use the MemoryAgent class for basic interactions.
"""

import sys
import os

# Add the parent directory to the path so we can import memory_agent
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from memory_agent import MemoryAgent


def main():
    """Main function demonstrating memory agent usage."""
    print("=== Memory Agent Example ===\n")
    
    # Create a memory agent
    agent = MemoryAgent("ExampleAgent")
    print(f"Created agent: {agent.name}")
    
    # Store some memories
    print("\n--- Storing memories ---")
    agent.remember("user_name", "Alice")
    agent.remember("user_age", 28)
    agent.remember("favorite_color", "green")
    agent.remember("hobby", "reading books")
    print("Stored memories: user_name, user_age, favorite_color, hobby")
    
    # Recall memories
    print("\n--- Recalling memories ---")
    name = agent.recall("user_name")
    age = agent.recall("user_age")
    color = agent.recall("favorite_color")
    print(f"User name: {name}")
    print(f"User age: {age}")
    print(f"Favorite color: {color}")
    
    # Search memories
    print("\n--- Searching memories ---")
    user_related = agent.search_memories("user")
    print(f"Memories containing 'user': {user_related}")
    
    color_related = agent.search_memories("green")
    print(f"Memories containing 'green': {color_related}")
    
    # List all memories
    print("\n--- All memories ---")
    all_memories = agent.list_all_memories()
    print(f"All memory keys: {all_memories}")
    
    # Have a conversation
    print("\n--- Conversation example ---")
    responses = [
        "Hello, what do you remember about me?",
        "What's my favorite color?",
        "Please remember that I like pizza",
        "What do you know about my hobbies?"
    ]
    
    for user_input in responses:
        print(f"User: {user_input}")
        response = agent.process_input(user_input)
        print(f"Agent: {response}\n")
    
    # Show agent status
    print("--- Agent Status ---")
    status = agent.get_agent_status()
    for key, value in status.items():
        print(f"{key}: {value}")
    
    # Show conversation history
    print("\n--- Conversation History ---")
    history = agent.get_conversation_history()
    for i, message in enumerate(history[-6:], 1):  # Show last 6 messages
        role = message["role"].capitalize()
        content = message["content"]
        print(f"{i}. {role}: {content}")
    
    print("\n=== Example completed ===")


if __name__ == "__main__":
    main()