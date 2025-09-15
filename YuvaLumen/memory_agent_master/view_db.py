#!/usr/bin/env python3
"""
Simple script to view all documents in the conversation_chroma_db database
"""

import os
from datetime import datetime
import chromadb
from chromadb.config import Settings


def format_timestamp(timestamp):
    """Convert timestamp to readable format"""
    if timestamp:
        try:
            dt = datetime.fromtimestamp(timestamp)
            return dt.strftime("%Y-%m-%d %H:%M:%S")
        except:
            return f"Invalid timestamp: {timestamp}"
    return "No timestamp"


def main():
    """Main function to view the conversation database"""
    try:
        # Check for the database
        db_path = "./conversation_chroma_db"

        if not os.path.exists(db_path):
            print(f"❌ Database directory not found: {db_path}")
            return

        print(f"🔗 Connecting to database at: {os.path.abspath(db_path)}")

        # Create Chroma client
        chroma_client = chromadb.PersistentClient(
            path=db_path,
            settings=Settings(anonymized_telemetry=False)
        )
        collections = chroma_client.list_collections()

        print(f"📂 Available collections: {[c.name for c in collections]}")

        if not collections:
            print("❌ No collections found in the database.")
            return

        # Check each collection
        for collection in collections:
            print(f"\n{'='*80}")
            print(f"COLLECTION: {collection.name}")
            print(f"{'='*80}")

            count = collection.count()
            print(f"Total Documents: {count}")

            if count == 0:
                print("📭 No documents found in this collection.")
                continue

            # Get all documents
            all_docs = collection.get(include=["documents", "metadatas"])

            print(f"\n📚 Found {len(all_docs['ids'])} documents:")
            print("-" * 80)

            # Display each document
            for i, doc_id in enumerate(all_docs["ids"]):
                document = all_docs["documents"][i] if i < len(
                    all_docs["documents"]) else "No content"
                metadata = all_docs["metadatas"][i] if i < len(
                    all_docs["metadatas"]) else {}

                print(f"\n📄 Document {i+1} (ID: {doc_id[:12]}...)")
                print(
                    f"From: {metadata.get('from', 'Unknown')} → To: {metadata.get('to', 'Unknown')}")
                print(f"Subject: {metadata.get('subject', 'No subject')}")
                print(
                    f"Timestamp: {format_timestamp(metadata.get('timestamp'))}")
                print(f"Type: {metadata.get('document_type', 'Unknown')}")
                print(f"Priority: {metadata.get('priority', 'normal')}")

                print(f"\nContent ({len(document)} chars):")
                print("-" * 40)
                # Show more content for better understanding
                if len(document) <= 500:
                    print(document)
                else:
                    print(document[:500] + "...")
                print("-" * 40)

                # Show all metadata fields
                print("\nAll Metadata:")
                for key, value in metadata.items():
                    if key == "timestamp":
                        print(f"  {key}: {value} ({format_timestamp(value)})")
                    else:
                        print(f"  {key}: {value}")
                print()

        print(f"\n{'='*80}")
        print("END OF DATABASE")
        print(f"{'='*80}")

    except Exception as e:
        print(f"❌ Error: {str(e)}")


if __name__ == "__main__":
    main()
