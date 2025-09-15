"""
Query Engine for advanced querying and response generation
"""

from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timedelta
import re

from .vector_database import VectorDatabase
from .metadata import DocumentMetadata


class QueryEngine:
    """
    Advanced query engine that provides sophisticated querying capabilities
    and response generation for the vector database.
    """

    def __init__(self, vector_db: VectorDatabase):
        """
        Initialize the Query Engine.

        Args:
            vector_db: VectorDatabase instance
        """
        self.vector_db = vector_db

    def semantic_search(
        self,
        query: str,
        n_results: int = 5,
        similarity_threshold: float = 0.7,
        metadata_filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Perform semantic search with similarity filtering.

        Args:
            query: Search query
            n_results: Number of results to return
            similarity_threshold: Minimum similarity score (0-1)
            metadata_filters: Optional metadata filters

        Returns:
            List[Dict[str, Any]]: Filtered search results
        """
        # Query the vector database
        results = self.vector_db.query(
            query_text=query,
            n_results=n_results * 2,  # Get more results to filter
            where=metadata_filters
        )

        # Filter by similarity threshold
        filtered_results = []

        if results.get("distances") and results.get("documents"):
            for i, distance in enumerate(results["distances"][0]):
                # Convert distance to similarity (Chroma uses cosine distance)
                similarity = 1 - distance

                if similarity >= similarity_threshold:
                    result = {
                        "document": results["documents"][0][i],
                        "metadata": results["metadatas"][0][i] if results.get("metadatas") else None,
                        "similarity": similarity,
                        "distance": distance,
                        "id": results["ids"][0][i] if results.get("ids") else None
                    }
                    filtered_results.append(result)

        # Sort by similarity (highest first) and limit results
        filtered_results.sort(key=lambda x: x["similarity"], reverse=True)
        return filtered_results[:n_results]

    def search_by_sender(
        self,
        sender: str,
        query: Optional[str] = None,
        n_results: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Search documents by sender.

        Args:
            sender: Sender email or identifier
            query: Optional semantic query
            n_results: Number of results

        Returns:
            List[Dict[str, Any]]: Search results
        """
        metadata_filter = {"from": sender}

        if query:
            return self.semantic_search(
                query=query,
                n_results=n_results,
                metadata_filters=metadata_filter
            )
        else:
            results = self.vector_db.search_by_metadata(
                where=metadata_filter,
                limit=n_results
            )
            return self._format_metadata_results(results)

    def search_by_recipient(
        self,
        recipient: str,
        query: Optional[str] = None,
        n_results: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Search documents by recipient.

        Args:
            recipient: Recipient email or identifier
            query: Optional semantic query
            n_results: Number of results

        Returns:
            List[Dict[str, Any]]: Search results
        """
        metadata_filter = {"to": recipient}

        if query:
            return self.semantic_search(
                query=query,
                n_results=n_results,
                metadata_filters=metadata_filter
            )
        else:
            results = self.vector_db.search_by_metadata(
                where=metadata_filter,
                limit=n_results
            )
            return self._format_metadata_results(results)

    def search_by_date_range(
        self,
        start_date: datetime,
        end_date: datetime,
        query: Optional[str] = None,
        n_results: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Search documents within a date range.

        Args:
            start_date: Start date
            end_date: End date
            query: Optional semantic query
            n_results: Number of results

        Returns:
            List[Dict[str, Any]]: Search results
        """
        # Convert dates to timestamps for numeric comparison in Chroma
        start_timestamp = start_date.timestamp()
        end_timestamp = end_date.timestamp()

        metadata_filter = {
            "$and": [
                {"timestamp": {"$gte": start_timestamp}},
                {"timestamp": {"$lte": end_timestamp}}
            ]
        }

        if query:
            return self.semantic_search(
                query=query,
                n_results=n_results,
                metadata_filters=metadata_filter
            )
        else:
            results = self.vector_db.search_by_metadata(
                where=metadata_filter,
                limit=n_results
            )
            return self._format_metadata_results(results)

    def search_by_document_type(
        self,
        document_type: str,
        query: Optional[str] = None,
        n_results: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Search documents by type.

        Args:
            document_type: Type of document (email, message, article, etc.)
            query: Optional semantic query
            n_results: Number of results

        Returns:
            List[Dict[str, Any]]: Search results
        """
        metadata_filter = {"document_type": document_type}

        if query:
            return self.semantic_search(
                query=query,
                n_results=n_results,
                metadata_filters=metadata_filter
            )
        else:
            results = self.vector_db.search_by_metadata(
                where=metadata_filter,
                limit=n_results
            )
            return self._format_metadata_results(results)

    def search_recent_documents(
        self,
        days: int = 7,
        query: Optional[str] = None,
        n_results: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Search recent documents within the specified number of days.

        Args:
            days: Number of days to look back
            query: Optional semantic query
            n_results: Number of results

        Returns:
            List[Dict[str, Any]]: Search results
        """
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)

        return self.search_by_date_range(
            start_date=start_date,
            end_date=end_date,
            query=query,
            n_results=n_results
        )

    def search_by_priority(
        self,
        priority: str,
        query: Optional[str] = None,
        n_results: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Search documents by priority level.

        Args:
            priority: Priority level (low, normal, high, urgent)
            query: Optional semantic query
            n_results: Number of results

        Returns:
            List[Dict[str, Any]]: Search results
        """
        metadata_filter = {"priority": priority}

        if query:
            return self.semantic_search(
                query=query,
                n_results=n_results,
                metadata_filters=metadata_filter
            )
        else:
            results = self.vector_db.search_by_metadata(
                where=metadata_filter,
                limit=n_results
            )
            return self._format_metadata_results(results)

    def generate_response(
        self,
        query: str,
        context_results: List[Dict[str, Any]],
        max_context_length: int = 2000
    ) -> str:
        """
        Generate a response based on query and search results.

        Args:
            query: Original query
            context_results: Search results to use as context
            max_context_length: Maximum length of context to use

        Returns:
            str: Generated response
        """
        if not context_results:
            return "I couldn't find any relevant documents to answer your query."

        # Build context from search results
        context_parts = []
        current_length = 0

        for result in context_results:
            document_text = result.get("document", "")
            metadata = result.get("metadata", {})

            # Create a context snippet with metadata
            snippet = f"[From: {metadata.get('from', 'Unknown')}, To: {metadata.get('to', 'Unknown')}, Type: {metadata.get('document_type', 'Unknown')}]\n{document_text}\n"

            if current_length + len(snippet) > max_context_length:
                break

            context_parts.append(snippet)
            current_length += len(snippet)

        context = "\n---\n".join(context_parts)

        # Generate a simple response (you can integrate with GPT-4 for better responses)
        response = f"Based on the search results, here are the most relevant documents:\n\n"

        for i, result in enumerate(context_results[:3], 1):
            metadata = result.get("metadata", {})
            similarity = result.get("similarity", 0)

            response += f"{i}. Document from {metadata.get('from', 'Unknown')} to {metadata.get('to', 'Unknown')} "
            response += f"(Similarity: {similarity:.2f})\n"
            response += f"   Content preview: {result.get('document', '')[:100]}...\n\n"

        return response

    def get_conversation_history(
        self,
        participant1: str,
        participant2: str,
        n_results: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Get conversation history between two participants.

        Args:
            participant1: First participant
            participant2: Second participant
            n_results: Number of results

        Returns:
            List[Dict[str, Any]]: Conversation history
        """
        # Search for messages between the two participants
        metadata_filter = {
            "$or": [
                {"$and": [{"from": participant1}, {"to": participant2}]},
                {"$and": [{"from": participant2}, {"to": participant1}]}
            ]
        }

        results = self.vector_db.search_by_metadata(
            where=metadata_filter,
            limit=n_results
        )

        formatted_results = self._format_metadata_results(results)

        # Sort by timestamp
        formatted_results.sort(
            key=lambda x: x.get("metadata", {}).get("timestamp", ""),
            reverse=True
        )

        return formatted_results

    def _format_metadata_results(self, results: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Format metadata search results to consistent format.

        Args:
            results: Raw results from metadata search

        Returns:
            List[Dict[str, Any]]: Formatted results
        """
        formatted = []

        if results.get("ids"):
            for i, doc_id in enumerate(results["ids"]):
                result = {
                    "id": doc_id,
                    "document": results["documents"][i] if results.get("documents") else None,
                    "metadata": results["metadatas"][i] if results.get("metadatas") else None,
                    "similarity": None,  # Not available for metadata-only searches
                    "distance": None
                }
                formatted.append(result)

        return formatted

    def get_document_statistics(self) -> Dict[str, Any]:
        """
        Get statistics about the documents in the database.

        Returns:
            Dict[str, Any]: Document statistics
        """
        all_docs = self.vector_db.collection.get(include=["metadatas"])

        if not all_docs.get("metadatas"):
            return {"total_documents": 0}

        stats = {
            "total_documents": len(all_docs["metadatas"]),
            "document_types": {},
            "senders": {},
            "recipients": {},
            "priorities": {}
        }

        for metadata in all_docs["metadatas"]:
            # Count document types
            doc_type = metadata.get("document_type", "unknown")
            stats["document_types"][doc_type] = stats["document_types"].get(
                doc_type, 0) + 1

            # Count senders
            sender = metadata.get("from", "unknown")
            stats["senders"][sender] = stats["senders"].get(sender, 0) + 1

            # Count recipients
            recipient = metadata.get("to", "unknown")
            stats["recipients"][recipient] = stats["recipients"].get(
                recipient, 0) + 1

            # Count priorities
            priority = metadata.get("priority", "unknown")
            stats["priorities"][priority] = stats["priorities"].get(
                priority, 0) + 1

        return stats
