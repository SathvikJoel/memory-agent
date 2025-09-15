# Memory Agent

A simple Python library for creating AI agents with persistent memory capabilities. This library provides a basic framework for building conversational agents that can remember information across interactions.

## Features

- **Persistent Memory**: Store and retrieve information that persists across sessions
- **Conversation History**: Track conversation flow and context
- **Memory Search**: Find relevant memories using search queries
- **Simple API**: Easy-to-use interface for memory operations
- **File-based Storage**: JSON-based storage system (easily extensible)

## Installation

1. Clone this repository:
```bash
git clone https://github.com/SathvikJoel/memory-agent.git
cd memory-agent
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Quick Start

### Basic Usage

```python
from memory_agent import MemoryAgent

# Create an agent
agent = MemoryAgent("MyAgent")

# Store memories
agent.remember("user_name", "Alice")
agent.remember("favorite_color", "blue")

# Recall memories
name = agent.recall("user_name")  # Returns "Alice"
color = agent.recall("favorite_color")  # Returns "blue"

# Have a conversation
response = agent.process_input("Hello, what do you remember about me?")
print(response)

# Search memories
results = agent.search_memories("alice")  # Find memories containing "alice"
```

### Interactive CLI

Run the interactive command-line interface:

```bash
python examples/interactive_cli.py
```

This provides a chat interface with commands for memory management:
- `remember <key> <value>` - Store a memory
- `recall <key>` - Retrieve a memory
- `search <query>` - Search memories
- `list` - Show all memory keys
- `forget <key>` - Delete a memory
- `status` - Show agent status
- `help` - Show all commands

## API Reference

### MemoryAgent

The main agent class with memory capabilities.

#### Constructor
```python
MemoryAgent(name: str = "MemoryAgent", storage_path: Optional[str] = None)
```

#### Methods

- `remember(key: str, value: Any, metadata: Optional[Dict] = None)` - Store a memory
- `recall(key: str) -> Optional[Any]` - Retrieve a memory
- `forget(key: str) -> bool` - Delete a memory
- `search_memories(query: str) -> List[str]` - Search for memories
- `list_all_memories() -> List[str]` - Get all memory keys
- `process_input(user_input: str) -> str` - Process user input and generate response
- `add_to_conversation(role: str, content: str)` - Add message to conversation history
- `get_conversation_history(limit: Optional[int] = None) -> List[Dict]` - Get conversation history
- `get_agent_status() -> Dict[str, Any]` - Get agent status information
- `clear_conversation()` - Clear conversation history
- `clear_all_memories()` - Clear all memories

### MemoryStore

The underlying storage system for memories.

#### Constructor
```python
MemoryStore(storage_path: str = "memory_store.json")
```

#### Methods

- `store_memory(key: str, value: Any, metadata: Optional[Dict] = None)` - Store a memory
- `get_memory(key: str) -> Optional[Any]` - Get memory value
- `get_memory_with_metadata(key: str) -> Optional[Dict]` - Get memory with metadata
- `list_memories() -> List[str]` - List all memory keys
- `search_memories(query: str) -> List[str]` - Search memories
- `delete_memory(key: str) -> bool` - Delete a memory
- `clear_all_memories()` - Clear all memories
- `get_memory_count() -> int` - Get number of stored memories

## Examples

### Basic Example

```python
from memory_agent import MemoryAgent

# Create agent
agent = MemoryAgent("Assistant")

# Store user information
agent.remember("user_name", "John")
agent.remember("user_preferences", {"theme": "dark", "language": "python"})

# Have a conversation
print(agent.process_input("Hello"))
print(agent.process_input("What's my name?"))

# Check what the agent remembers
memories = agent.list_all_memories()
print(f"Agent remembers: {memories}")
```

Run the basic example:
```bash
python examples/basic_usage.py
```

## Development

### Running Tests

```bash
pytest tests/
```

### Project Structure

```
memory-agent/
├── memory_agent/           # Main package
│   ├── __init__.py
│   ├── memory_agent.py     # Main agent class
│   └── memory_store.py     # Memory storage system
├── tests/                  # Test suite
│   ├── __init__.py
│   ├── test_memory_agent.py
│   └── test_memory_store.py
├── examples/               # Example scripts
│   ├── basic_usage.py
│   └── interactive_cli.py
├── requirements.txt        # Dependencies
├── .gitignore             # Git ignore file
└── README.md              # This file
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Run the test suite
6. Submit a pull request

## License

This project is open source and available under the MIT License.

## Future Enhancements

Potential improvements for this library:

- Integration with actual AI/LLM APIs (OpenAI, Anthropic, etc.)
- More sophisticated memory storage backends (SQLite, PostgreSQL)
- Vector-based semantic search for memories
- Memory categorization and tagging
- Memory importance scoring and automatic cleanup
- Web interface for agent interaction
- Multi-agent conversation support