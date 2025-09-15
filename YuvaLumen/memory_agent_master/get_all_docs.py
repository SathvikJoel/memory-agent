#!/usr/bin/env python3

"""
Get all documents from conversation_collection
"""

import sys
import chromadb

# Initialize Chroma client with the conversation database
client = chromadb.PersistentClient(path="./conversation_chroma_db")

# Get the conversation collection
collection = client.get_collection("conversation_collection")

# Get all documents (use a large limit)
all_docs = collection.get(limit=100)

print(f"🔍 All documents in conversation_collection:")
print(f"Total documents: {len(all_docs['ids'])}")
print()

for i, doc_id in enumerate(all_docs['ids']):
    metadata = all_docs['metadatas'][i] if all_docs['metadatas'] else {}
    content = all_docs['documents'][i] if all_docs['documents'] else ""

    print(f"{i+1}. ID: {doc_id}")
    print(
        f"   From: {metadata.get('from', 'Unknown')} → To: {metadata.get('to', 'Unknown')}")
    print(f"   Timestamp: {metadata.get('timestamp', 'Unknown')}")
    print(f"   Content: {content[:100]}...")
    print()
