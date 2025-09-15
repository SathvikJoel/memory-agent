#!/usr/bin/env python3

"""
Check collection names in the conversation database
"""

import sys
import chromadb

# Initialize Chroma client with the conversation database
client = chromadb.PersistentClient(path="./conversation_chroma_db")

# List all collections
collections = client.list_collections()

print("🔍 Collections in conversation_chroma_db:")
for collection in collections:
    print(f"   - {collection.name} (id: {collection.id})")

    # Get a sample of documents from each collection
    sample = collection.peek(limit=3)
    print(f"     Documents: {len(sample['ids']) if sample['ids'] else 0}")
    if sample['ids']:
        for i, doc_id in enumerate(sample['ids']):
            metadata = sample['metadatas'][i] if sample['metadatas'] else {}
            content = sample['documents'][i] if sample['documents'] else ""
            print(f"       {i+1}. ID: {doc_id}")
            print(f"          Metadata: {metadata}")
            print(f"          Content: {content[:50]}...")
    print()
