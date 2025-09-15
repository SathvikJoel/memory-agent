"""
Interactive Memory Agent CLI.

This script provides an interactive command-line interface for the Memory Agent.
"""

import sys
import os

# Add the parent directory to the path so we can import memory_agent
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from memory_agent import MemoryAgent


def print_help():
    """Print available commands."""
    help_text = """
Available commands:
- help: Show this help message
- status: Show agent status
- remember <key> <value>: Store a memory
- recall <key>: Recall a memory
- search <query>: Search memories
- list: List all memory keys
- forget <key>: Delete a memory
- history: Show conversation history
- clear_history: Clear conversation history
- clear_memories: Clear all memories (use with caution!)
- quit: Exit the program

You can also just type anything to have a conversation with the agent.
"""
    print(help_text)


def main():
    """Main interactive loop."""
    print("=== Interactive Memory Agent ===")
    print("Type 'help' for available commands or 'quit' to exit.\n")
    
    agent = MemoryAgent("InteractiveAgent")
    
    while True:
        try:
            user_input = input("You: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() == "quit":
                print("Goodbye!")
                break
            
            elif user_input.lower() == "help":
                print_help()
            
            elif user_input.lower() == "status":
                status = agent.get_agent_status()
                print("Agent Status:")
                for key, value in status.items():
                    print(f"  {key}: {value}")
            
            elif user_input.lower().startswith("remember "):
                parts = user_input.split(" ", 2)
                if len(parts) >= 3:
                    key = parts[1]
                    value = parts[2]
                    agent.remember(key, value)
                    print(f"Remembered: {key} = {value}")
                else:
                    print("Usage: remember <key> <value>")
            
            elif user_input.lower().startswith("recall "):
                parts = user_input.split(" ", 1)
                if len(parts) >= 2:
                    key = parts[1]
                    value = agent.recall(key)
                    if value:
                        print(f"{key}: {value}")
                    else:
                        print(f"No memory found for key: {key}")
                else:
                    print("Usage: recall <key>")
            
            elif user_input.lower().startswith("search "):
                parts = user_input.split(" ", 1)
                if len(parts) >= 2:
                    query = parts[1]
                    results = agent.search_memories(query)
                    if results:
                        print(f"Found {len(results)} matching memories:")
                        for result in results:
                            value = agent.recall(result)
                            print(f"  {result}: {value}")
                    else:
                        print(f"No memories found matching: {query}")
                else:
                    print("Usage: search <query>")
            
            elif user_input.lower() == "list":
                memories = agent.list_all_memories()
                if memories:
                    print(f"Memory keys ({len(memories)}):")
                    for memory in memories:
                        print(f"  {memory}")
                else:
                    print("No memories stored.")
            
            elif user_input.lower().startswith("forget "):
                parts = user_input.split(" ", 1)
                if len(parts) >= 2:
                    key = parts[1]
                    if agent.forget(key):
                        print(f"Forgot: {key}")
                    else:
                        print(f"No memory found for key: {key}")
                else:
                    print("Usage: forget <key>")
            
            elif user_input.lower() == "history":
                history = agent.get_conversation_history()
                if history:
                    print(f"Conversation history ({len(history)} messages):")
                    for i, message in enumerate(history, 1):
                        role = message["role"].capitalize()
                        content = message["content"]
                        print(f"  {i}. {role}: {content}")
                else:
                    print("No conversation history.")
            
            elif user_input.lower() == "clear_history":
                agent.clear_conversation()
                print("Conversation history cleared.")
            
            elif user_input.lower() == "clear_memories":
                confirm = input("Are you sure you want to clear ALL memories? (yes/no): ")
                if confirm.lower() == "yes":
                    agent.clear_all_memories()
                    print("All memories and conversation history cleared.")
                else:
                    print("Operation cancelled.")
            
            else:
                # Regular conversation
                response = agent.process_input(user_input)
                print(f"Agent: {response}")
        
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    main()