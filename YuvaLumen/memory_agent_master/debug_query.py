#!/usr/bin/env python3
"""
Debug the query engine to understand why searches are failing
"""

from memory_engine.vector_database import VectorDatabase
from memory_engine.query_engine import QueryEngine
import sys
import os
from datetime import datetime

# Add the memory directory to the path so we can import our modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))


def debug_query_engine():
    """Debug the query engine to see why searches fail"""

    print("=" * 80)
    print("DEBUGGING QUERY ENGINE")
    print("=" * 80)

    try:
        # Initialize the vector database with the correct collection
        print("🔧 Initializing vector database...")
        vector_db = VectorDatabase(
            collection_name="conversation_collection",
            persist_directory="./conversation_chroma_db"
        )

        # Test 1: Simple semantic search without filters
        print("\n🔍 Test 1: Simple semantic search for 'Aurora'...")
        simple_results = vector_db.query(
            query_text="Aurora",
            n_results=5
        )

        print(
            f"📊 Simple search results: {len(simple_results.get('documents', [{}])[0]) if simple_results.get('documents') else 0} documents")

        if simple_results.get('documents') and simple_results['documents'][0]:
            for i, (doc, metadata, distance) in enumerate(zip(
                simple_results['documents'][0],
                simple_results['metadatas'][0],
                simple_results['distances'][0]
            )):
                print(f"   {i+1}. Distance: {distance:.4f}")
                print(
                    f"      From: {metadata.get('from')} → To: {metadata.get('to')}")
                print(f"      Content: {doc[:100]}...")

        # Test 2: Search with participant filter
        print("\n🔍 Test 2: Search with Ravi-Sathvik filter...")

        participant_filter = {
            "$or": [
                {"$and": [{"from": "Ravi"}, {"to": "Sathvik"}]},
                {"$and": [{"from": "Sathvik"}, {"to": "Ravi"}]}
            ]
        }

        print(f"🔧 Using filter: {participant_filter}")

        filtered_results = vector_db.query(
            query_text="Aurora",
            n_results=5,
            where=participant_filter
        )

        print(
            f"📊 Filtered search results: {len(filtered_results.get('documents', [{}])[0]) if filtered_results.get('documents') else 0} documents")

        if filtered_results.get('documents') and filtered_results['documents'][0]:
            for i, (doc, metadata, distance) in enumerate(zip(
                filtered_results['documents'][0],
                filtered_results['metadatas'][0],
                filtered_results['distances'][0]
            )):
                print(f"   {i+1}. Distance: {distance:.4f}")
                print(
                    f"      From: {metadata.get('from')} → To: {metadata.get('to')}")
                print(f"      Content: {doc[:100]}...")

        # Test 3: Check if QueryEngine exists and works
        print("\n🔍 Test 3: Testing QueryEngine...")

        # Check if QueryEngine has the method we're trying to use
        query_engine = QueryEngine(vector_db)

        print(
            f"🔧 QueryEngine methods: {[method for method in dir(query_engine) if not method.startswith('_')]}")

        # Test if semantic_search method exists
        if hasattr(query_engine, 'semantic_search'):
            print("✅ QueryEngine has semantic_search method")

            try:
                qe_results = query_engine.semantic_search(
                    query="Aurora",
                    n_results=5
                )
                print(
                    f"📊 QueryEngine.semantic_search results: {len(qe_results) if qe_results else 0} documents")

                if qe_results:
                    for i, result in enumerate(qe_results[:2]):  # Show first 2
                        print(f"   {i+1}. Type: {type(result)}")
                        print(
                            f"      Keys: {result.keys() if isinstance(result, dict) else 'Not a dict'}")
                        if isinstance(result, dict):
                            metadata = result.get("metadata", {})
                            print(
                                f"      From: {metadata.get('from')} → To: {metadata.get('to')}")

            except Exception as e:
                print(f"❌ Error in QueryEngine.semantic_search: {str(e)}")
                import traceback
                traceback.print_exc()
        else:
            print("❌ QueryEngine does not have semantic_search method")

        # Test 4: Check what methods QueryEngine actually has
        print("\n🔍 Test 4: Checking QueryEngine source...")
        try:
            import inspect
            print("📊 QueryEngine methods and signatures:")
            for name, method in inspect.getmembers(query_engine, predicate=inspect.ismethod):
                if not name.startswith('_'):
                    sig = inspect.signature(method)
                    print(f"   {name}{sig}")
        except Exception as e:
            print(f"Could not inspect QueryEngine: {e}")

    except Exception as e:
        print(f"❌ Error during debug: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    print("🔍 Starting Query Engine Debug")
    print(f"📅 Current date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    debug_query_engine()

    print(f"\n{'='*80}")
    print("🏁 Debug completed!")
    print(f"{'='*80}")
