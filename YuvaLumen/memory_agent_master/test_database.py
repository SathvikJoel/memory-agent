#!/usr/bin/env python3
"""
Script to view all documents in the conversation_chroma_db database
"""

from memory_engine.metadata import DocumentMetadata
import sys
import os
from datetime import datetime
from typing import Dict, Any, List
import chromadb
from chromadb.config import Settings

# Add the memory directory to the path so we can import our modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))


def print_separator(title: str = "", char: str = "=", width: int = 80):
    """Print a nice separator line with optional title"""
    if title:
        title_with_spaces = f" {title} "
        padding = (width - len(title_with_spaces)) // 2
        line = char * padding + title_with_spaces + char * padding
        if len(line) < width:
            line += char
        print(line)
    else:
        print(char * width)


def format_timestamp(timestamp: float) -> str:
    """Convert timestamp to readable format"""
    if timestamp:
        try:
            dt = datetime.fromtimestamp(timestamp)
            return dt.strftime("%Y-%m-%d %H:%M:%S")
        except:
            return f"Invalid timestamp: {timestamp}"
    return "No timestamp"


def format_metadata(metadata: Dict[str, Any]) -> str:
    """Format metadata for nice display"""
    if not metadata:
        return "No metadata"

    lines = []
    for key, value in metadata.items():
        if key == "timestamp" and isinstance(value, (int, float)):
            lines.append(f"  {key}: {format_timestamp(value)}")
        elif key == "custom_fields" and isinstance(value, dict):
            lines.append(f"  {key}:")
            for custom_key, custom_value in value.items():
                lines.append(f"    {custom_key}: {custom_value}")
        else:
            lines.append(f"  {key}: {value}")
    return "\n".join(lines)


def display_documents(db: VectorDatabase):
    """Display all documents in the database with nice formatting"""
    print_separator("CONVERSATION DATABASE VIEWER", "=", 80)

    # Get collection stats first
    stats = db.get_collection_stats()
    print(f"Collection: {stats['collection_name']}")
    print(f"Total Documents: {stats['total_documents']}")
    print(f"Embedding Model: {stats['embedding_model']}")
    print()

    if stats['total_documents'] == 0:
        print("📭 No documents found in the database.")
        return

    # Get all documents
    try:
        all_docs = db.collection.get(include=["documents", "metadatas"])

        if not all_docs["ids"]:
            print("📭 No documents found in the database.")
            return

        print(f"📚 Found {len(all_docs['ids'])} documents:")
        print_separator("", "-", 80)

        # Group documents by conversation participants for better organization
        conversations = {}
        standalone_docs = []

        for i, doc_id in enumerate(all_docs["ids"]):
            document = all_docs["documents"][i] if i < len(
                all_docs["documents"]) else "No content"
            metadata = all_docs["metadatas"][i] if i < len(
                all_docs["metadatas"]) else {}

            # Try to group by conversation participants
            from_user = metadata.get("from", "Unknown")
            to_user = metadata.get("to", "Unknown")

            if from_user != "Unknown" and to_user != "Unknown":
                # Create a conversation key (sorted to group bidirectional conversations)
                conv_key = tuple(sorted([from_user, to_user]))
                if conv_key not in conversations:
                    conversations[conv_key] = []
                conversations[conv_key].append({
                    "id": doc_id,
                    "document": document,
                    "metadata": metadata
                })
            else:
                standalone_docs.append({
                    "id": doc_id,
                    "document": document,
                    "metadata": metadata
                })

        # Display conversations
        if conversations:
            print_separator("CONVERSATIONS", "=", 80)
            for conv_participants, docs in conversations.items():
                participant1, participant2 = conv_participants
                print_separator(
                    f"Conversation: {participant1} ↔ {participant2}", "-", 80)

                # Sort documents by timestamp if available
                docs.sort(key=lambda x: x["metadata"].get("timestamp", 0))

                for j, doc in enumerate(docs, 1):
                    print(f"📄 Message {j} (ID: {doc['id'][:8]}...)")
                    print(
                        f"Content: {doc['document'][:200]}{'...' if len(doc['document']) > 200 else ''}")
                    print("Metadata:")
                    print(format_metadata(doc["metadata"]))
                    print()

        # Display standalone documents
        if standalone_docs:
            print_separator("STANDALONE DOCUMENTS", "=", 80)
            for j, doc in enumerate(standalone_docs, 1):
                print(f"📄 Document {j} (ID: {doc['id'][:8]}...)")
                print(
                    f"Content: {doc['document'][:200]}{'...' if len(doc['document']) > 200 else ''}")
                print("Metadata:")
                print(format_metadata(doc["metadata"]))
                print()
                print_separator("", "-", 40)
                print()

        print_separator("END OF DATABASE", "=", 80)

    except Exception as e:
        print(f"❌ Error reading database: {str(e)}")


def main():
    """Main function to view the conversation database"""
    try:
        # Check for different possible database paths
        possible_db_paths = [
            "./conversation_chroma_db",
            "./chroma_db", 
            "../conversation_chroma_db",
            "../chroma_db"
        ]
        
        db_path = None
        for path in possible_db_paths:
            if os.path.exists(path):
                db_path = path
                print(f"🔍 Found database at: {os.path.abspath(path)}")
                break
        
        if not db_path:
            print("❌ No database directories found. Checked:")
            for path in possible_db_paths:
                print(f"  - {os.path.abspath(path)}")
            return
        
        print(f"� Connecting to database at: {os.path.abspath(db_path)}")
        
        # Try to list all collections first
        import chromadb
        chroma_client = chromadb.PersistentClient(path=db_path)
        collections = chroma_client.list_collections()
        
        print(f"📂 Available collections: {[c.name for c in collections]}")
        
        if not collections:
            print("❌ No collections found in the database.")
            return
        
        # Try each collection
        for collection in collections:
            print_separator(f"COLLECTION: {collection.name}", "=", 80)
            
            # Initialize the database with this collection
            db = VectorDatabase(
                collection_name=collection.name,
                persist_directory=db_path
            )
            
            # Display all documents
            display_documents(db)
            print()
        
    except Exception as e:
        print(f"❌ Error initializing database: {str(e)}")
        print("\nTroubleshooting tips:")
        print("1. Make sure a chroma database directory exists")
        print("2. Check that you have the required dependencies installed")
        print("3. Verify your Azure OpenAI credentials are configured")


if __name__ == "__main__":
    main()
