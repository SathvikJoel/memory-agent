# Memory agent tools for querying conversations and documents

from agents import RunContextWrapper, function_tool
from dataclasses import dataclass
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import re
from memory_engine.query_engine import QueryEngine


@dataclass
class QueryContext:
    query_engine: QueryEngine


@function_tool
def search_conversation_with_participants(
    wrapper: RunContextWrapper[QueryContext],
    participant1: str,
    participant2: str,
    query: str,
    start_date: str,
    end_date: str,
    max_results: int = 10
) -> str:
    """
    Search for conversations between two specific participants using a general search query within a date range.

    This tool answers queries like "What conversation did user123 and user456 have about project Green last week?"

    Args:
        participant1: First participant in the conversation (e.g., "user123")
        participant2: Second participant in the conversation (e.g., "user456")
        query: Any search query - can be topics, keywords, phrases, or natural language (e.g., "project Green", "meeting tomorrow", "budget proposal")
        start_date: Start date in YYYY-MM-DD format (e.g., "2025-09-06")
        end_date: End date in YYYY-MM-DD format (e.g., "2025-09-13")
        max_results: Maximum number of conversation entries to return (default: 10)

    Returns:
        A formatted string with the conversation results
    """
    try:
        # Parse dates
        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        end_dt = datetime.strptime(
            end_date, "%Y-%m-%d").replace(hour=23, minute=59, second=59)

        # Create metadata filter for conversations between the two participants
        start_timestamp = start_dt.timestamp()
        end_timestamp = end_dt.timestamp()

        metadata_filter = {
            "$and": [
                {
                    "$or": [
                        {"$and": [{"from": participant1},
                                  {"to": participant2}]},
                        {"$and": [{"from": participant2}, {"to": participant1}]}
                    ]
                },
                {"timestamp": {"$gte": start_timestamp}},
                {"timestamp": {"$lte": end_timestamp}}
            ]
        }

        # Search with the topic query and filters
        # Use a more relaxed similarity threshold since exact query matching is rare
        results = wrapper.context.query_engine.semantic_search(
            query=query,
            n_results=max_results,
            similarity_threshold=0.3,  # More relaxed threshold for conversation search
            metadata_filters=metadata_filter
        )

        if not results:
            return f"No conversations found between {participant1} and {participant2} about '{query}' between {start_date} and {end_date}."

        response = f"Found {len(results)} conversation(s) between {participant1} and {participant2} about '{query}' from {start_date} to {end_date}:\n\n"

        for i, result in enumerate(results, 1):
            metadata = result.get("metadata", {})
            content = result.get("document", "")
            similarity = result.get("similarity", 0)

            # Convert timestamp back to readable date
            timestamp = metadata.get("timestamp", 0)
            if timestamp:
                date_str = datetime.fromtimestamp(
                    timestamp).strftime("%Y-%m-%d %H:%M")
            else:
                date_str = "Unknown date"

            response += f"{i}. [{date_str}] Participants: {metadata.get('from', 'Unknown')} ↔ {metadata.get('to', 'Unknown')}\n"
            response += f"   Subject: {metadata.get('subject', 'No subject')}\n"
            response += f"   Relevance: {similarity:.2f}\n"
            response += f"   Content: {content[:200]}{'...' if len(content) > 200 else ''}\n\n"

        return response

    except ValueError as e:
        return f"Error parsing dates. Please use YYYY-MM-DD format. Error: {str(e)}"
    except Exception as e:
        return f"Error searching conversations: {str(e)}"


@function_tool
def semantic_search_documents(
    wrapper: RunContextWrapper[QueryContext],
    query: str,
    max_results: int = 10,
    similarity_threshold: float = 0.7
) -> str:
    """
    Perform a general semantic search across all documents in the database.

    This is a general-purpose tool for finding documents that match a semantic query.

    Args:
        query: The search query (can be keywords, phrases, or natural language)
        max_results: Maximum number of results to return (default: 10)
        similarity_threshold: Minimum similarity score from 0.0 to 1.0 (default: 0.7)

    Returns:
        A formatted string with the search results
    """
    try:
        results = wrapper.context.query_engine.semantic_search(
            query=query,
            n_results=max_results,
            similarity_threshold=similarity_threshold
        )

        if not results:
            return f"No documents found matching '{query}' with similarity threshold {similarity_threshold}."

        response = f"Found {len(results)} document(s) matching '{query}':\n\n"

        for i, result in enumerate(results, 1):
            metadata = result.get("metadata", {})
            content = result.get("document", "")
            similarity = result.get("similarity", 0)

            # Convert timestamp back to readable date
            timestamp = metadata.get("timestamp", 0)
            if timestamp:
                date_str = datetime.fromtimestamp(
                    timestamp).strftime("%Y-%m-%d %H:%M")
            else:
                date_str = "Unknown date"

            response += f"{i}. [{date_str}] Similarity: {similarity:.2f}\n"
            response += f"   From: {metadata.get('from', 'Unknown')} → To: {metadata.get('to', 'Unknown')}\n"
            response += f"   Type: {metadata.get('document_type', 'Unknown')}\n"
            response += f"   Subject: {metadata.get('subject', 'No subject')}\n"
            response += f"   Content: {content[:200]}{'...' if len(content) > 200 else ''}\n\n"

        return response

    except Exception as e:
        return f"Error performing semantic search: {str(e)}"


@function_tool
def search_by_date_range(
    wrapper: RunContextWrapper[QueryContext],
    start_date: str,
    end_date: str,
    query: Optional[str] = None,
    max_results: int = 15
) -> str:
    """
    Search for documents within a specific date range, optionally with a semantic query.

    Args:
        start_date: Start date in YYYY-MM-DD format
        end_date: End date in YYYY-MM-DD format
        query: Optional semantic search query (if None, returns all documents in range)
        max_results: Maximum number of results to return (default: 15)

    Returns:
        A formatted string with documents from the specified date range
    """
    try:
        # Parse dates
        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        end_dt = datetime.strptime(
            end_date, "%Y-%m-%d").replace(hour=23, minute=59, second=59)

        results = wrapper.context.query_engine.search_by_date_range(
            start_date=start_dt,
            end_date=end_dt,
            query=query,
            n_results=max_results
        )

        if not results:
            query_text = f" matching '{query}'" if query else ""
            return f"No documents found{query_text} between {start_date} and {end_date}."

        query_text = f" matching '{query}'" if query else ""
        response = f"Found {len(results)} document(s){query_text} from {start_date} to {end_date}:\n\n"

        for i, result in enumerate(results, 1):
            metadata = result.get("metadata", {})
            content = result.get("document", "")
            similarity = result.get("similarity")

            # Convert timestamp back to readable date
            timestamp = metadata.get("timestamp", 0)
            if timestamp:
                date_str = datetime.fromtimestamp(
                    timestamp).strftime("%Y-%m-%d %H:%M")
            else:
                date_str = "Unknown date"

            response += f"{i}. [{date_str}]"
            if similarity is not None:
                response += f" Similarity: {similarity:.2f}"
            response += "\n"

            response += f"   From: {metadata.get('from', 'Unknown')} → To: {metadata.get('to', 'Unknown')}\n"
            response += f"   Type: {metadata.get('document_type', 'Unknown')}\n"
            response += f"   Subject: {metadata.get('subject', 'No subject')}\n"
            response += f"   Content: {content[:200]}{'...' if len(content) > 200 else ''}\n\n"

        return response

    except ValueError as e:
        return f"Error parsing dates. Please use YYYY-MM-DD format. Error: {str(e)}"
    except Exception as e:
        return f"Error searching by date range: {str(e)}"


@function_tool
def search_recent_documents(
    wrapper: RunContextWrapper[QueryContext],
    days_back: int,
    query: Optional[str] = None,
    max_results: int = 15
) -> str:
    """
    Search for recent documents within the specified number of days.

    Args:
        days_back: Number of days to look back from today
        query: Optional semantic search query (if None, returns all recent documents)
        max_results: Maximum number of results to return (default: 15)

    Returns:
        A formatted string with recent documents
    """
    try:
        results = wrapper.context.query_engine.search_recent_documents(
            days=days_back,
            query=query,
            n_results=max_results
        )

        if not results:
            query_text = f" matching '{query}'" if query else ""
            return f"No documents found{query_text} in the last {days_back} days."

        query_text = f" matching '{query}'" if query else ""
        response = f"Found {len(results)} recent document(s){query_text} from the last {days_back} days:\n\n"

        for i, result in enumerate(results, 1):
            metadata = result.get("metadata", {})
            content = result.get("document", "")
            similarity = result.get("similarity")

            # Convert timestamp back to readable date
            timestamp = metadata.get("timestamp", 0)
            if timestamp:
                date_str = datetime.fromtimestamp(
                    timestamp).strftime("%Y-%m-%d %H:%M")
                # Calculate how many days ago
                days_ago = (datetime.now() -
                            datetime.fromtimestamp(timestamp)).days
                days_text = f" ({days_ago} days ago)"
            else:
                date_str = "Unknown date"
                days_text = ""

            response += f"{i}. [{date_str}]{days_text}"
            if similarity is not None:
                response += f" Similarity: {similarity:.2f}"
            response += "\n"

            response += f"   From: {metadata.get('from', 'Unknown')} → To: {metadata.get('to', 'Unknown')}\n"
            response += f"   Type: {metadata.get('document_type', 'Unknown')}\n"
            response += f"   Subject: {metadata.get('subject', 'No subject')}\n"
            response += f"   Content: {content[:200]}{'...' if len(content) > 200 else ''}\n\n"

        return response

    except Exception as e:
        return f"Error searching recent documents: {str(e)}"


@function_tool
def get_conversation_history(
    wrapper: RunContextWrapper[QueryContext],
    participant1: str,
    participant2: str,
    max_results: int = 20
) -> str:
    """
    Get the complete conversation history between two participants.

    Args:
        participant1: First participant's email/username
        participant2: Second participant's email/username
        max_results: Maximum number of conversation entries to return (default: 20)

    Returns:
        A formatted string with the conversation history, sorted by date
    """
    try:
        results = wrapper.context.query_engine.get_conversation_history(
            participant1=participant1,
            participant2=participant2,
            n_results=max_results
        )

        if not results:
            return f"No conversation history found between '{participant1}' and '{participant2}'."

        response = f"Conversation history between '{participant1}' and '{participant2}' ({len(results)} messages):\n\n"

        for i, result in enumerate(results, 1):
            metadata = result.get("metadata", {})
            content = result.get("document", "")

            # Convert timestamp back to readable date
            timestamp = metadata.get("timestamp", 0)
            if timestamp:
                date_str = datetime.fromtimestamp(
                    timestamp).strftime("%Y-%m-%d %H:%M")
            else:
                date_str = "Unknown date"

            from_user = metadata.get('from', 'Unknown')
            to_user = metadata.get('to', 'Unknown')

            response += f"{i}. [{date_str}] {from_user} → {to_user}\n"
            response += f"   Type: {metadata.get('document_type', 'Unknown')}\n"
            response += f"   Subject: {metadata.get('subject', 'No subject')}\n"
            response += f"   Message: {content[:250]}{'...' if len(content) > 250 else ''}\n\n"

        return response

    except Exception as e:
        return f"Error getting conversation history: {str(e)}"


@function_tool
def search_by_document_type(
    wrapper: RunContextWrapper[QueryContext],
    document_type: str,
    query: Optional[str] = None,
    max_results: int = 10
) -> str:
    """
    Search for documents by their type (email, message, article, etc.).

    Args:
        document_type: Type of document to search for (e.g., "email", "message", "article")
        query: Optional semantic search query to filter within the document type
        max_results: Maximum number of results to return (default: 10)

    Returns:
        A formatted string with documents of the specified type
    """
    try:
        results = wrapper.context.query_engine.search_by_document_type(
            document_type=document_type,
            query=query,
            n_results=max_results
        )

        if not results:
            query_text = f" matching '{query}'" if query else ""
            return f"No documents of type '{document_type}' found{query_text}."

        query_text = f" matching '{query}'" if query else ""
        response = f"Found {len(results)} document(s) of type '{document_type}'{query_text}:\n\n"

        for i, result in enumerate(results, 1):
            metadata = result.get("metadata", {})
            content = result.get("document", "")
            similarity = result.get("similarity")

            # Convert timestamp back to readable date
            timestamp = metadata.get("timestamp", 0)
            if timestamp:
                date_str = datetime.fromtimestamp(
                    timestamp).strftime("%Y-%m-%d %H:%M")
            else:
                date_str = "Unknown date"

            response += f"{i}. [{date_str}]"
            if similarity is not None:
                response += f" Similarity: {similarity:.2f}"
            response += "\n"

            response += f"   From: {metadata.get('from', 'Unknown')} → To: {metadata.get('to', 'Unknown')}\n"
            response += f"   Priority: {metadata.get('priority', 'normal')}\n"
            response += f"   Subject: {metadata.get('subject', 'No subject')}\n"
            response += f"   Content: {content[:200]}{'...' if len(content) > 200 else ''}\n\n"

        return response

    except Exception as e:
        return f"Error searching by document type: {str(e)}"


@function_tool
def search_by_priority(
    wrapper: RunContextWrapper[QueryContext],
    priority: str,
    query: Optional[str] = None,
    max_results: int = 10
) -> str:
    """
    Search for documents by priority level.

    Args:
        priority: Priority level to search for ("low", "normal", "high", "urgent")
        query: Optional semantic search query to filter within the priority level
        max_results: Maximum number of results to return (default: 10)

    Returns:
        A formatted string with documents of the specified priority
    """
    try:
        results = wrapper.context.query_engine.search_by_priority(
            priority=priority,
            query=query,
            n_results=max_results
        )

        if not results:
            query_text = f" matching '{query}'" if query else ""
            return f"No documents with priority '{priority}' found{query_text}."

        query_text = f" matching '{query}'" if query else ""
        response = f"Found {len(results)} document(s) with priority '{priority}'{query_text}:\n\n"

        for i, result in enumerate(results, 1):
            metadata = result.get("metadata", {})
            content = result.get("document", "")
            similarity = result.get("similarity")

            # Convert timestamp back to readable date
            timestamp = metadata.get("timestamp", 0)
            if timestamp:
                date_str = datetime.fromtimestamp(
                    timestamp).strftime("%Y-%m-%d %H:%M")
            else:
                date_str = "Unknown date"

            response += f"{i}. [{date_str}]"
            if similarity is not None:
                response += f" Similarity: {similarity:.2f}"
            response += "\n"

            response += f"   From: {metadata.get('from', 'Unknown')} → To: {metadata.get('to', 'Unknown')}\n"
            response += f"   Type: {metadata.get('document_type', 'Unknown')}\n"
            response += f"   Subject: {metadata.get('subject', 'No subject')}\n"
            response += f"   Content: {content[:200]}{'...' if len(content) > 200 else ''}\n\n"

        return response

    except Exception as e:
        return f"Error searching by priority: {str(e)}"


@function_tool
def get_database_statistics(
    wrapper: RunContextWrapper[QueryContext]
) -> str:
    """
    Get comprehensive statistics about the documents in the database.

    This tool provides an overview of the database contents including counts by type,
    sender, recipient, and priority levels.

    Returns:
        A formatted string with database statistics
    """
    try:
        stats = wrapper.context.query_engine.get_document_statistics()

        if stats.get("total_documents", 0) == 0:
            return "The database is empty - no documents found."

        response = f"Database Statistics:\n\n"
        response += f"Total Documents: {stats.get('total_documents', 0)}\n\n"

        # Document types
        doc_types = stats.get("document_types", {})
        if doc_types:
            response += "Document Types:\n"
            for doc_type, count in sorted(doc_types.items(), key=lambda x: x[1], reverse=True):
                response += f"  - {doc_type}: {count}\n"
            response += "\n"

        # Top senders
        senders = stats.get("senders", {})
        if senders:
            response += "Top Senders:\n"
            top_senders = sorted(
                senders.items(), key=lambda x: x[1], reverse=True)[:10]
            for sender, count in top_senders:
                response += f"  - {sender}: {count} messages\n"
            response += "\n"

        # Top recipients
        recipients = stats.get("recipients", {})
        if recipients:
            response += "Top Recipients:\n"
            top_recipients = sorted(
                recipients.items(), key=lambda x: x[1], reverse=True)[:10]
            for recipient, count in top_recipients:
                response += f"  - {recipient}: {count} messages\n"
            response += "\n"

        # Priority distribution
        priorities = stats.get("priorities", {})
        if priorities:
            response += "Priority Distribution:\n"
            priority_order = ["urgent", "high", "normal", "low"]
            for priority in priority_order:
                if priority in priorities:
                    response += f"  - {priority}: {priorities[priority]}\n"
            # Add any other priorities not in the standard order
            for priority, count in priorities.items():
                if priority not in priority_order:
                    response += f"  - {priority}: {count}\n"

        return response

    except Exception as e:
        return f"Error getting database statistics: {str(e)}"


@function_tool
def generate_summary_response(
    wrapper: RunContextWrapper[QueryContext],
    query: str,
) -> str:
    """
    Generate a comprehensive response based on query and search results.

    This is a utility tool that the agent can use to generate better responses
    from search results obtained from other tools.

    Args:
        query: The original user query
        search_results: List of search results from other tools (not used directly 
                       but serves as documentation for the LLM about expected format)

    Returns:
        A generated response based on the query and context
    """
    try:
        # Note: This tool expects the LLM to pass actual search results data structure
        # In practice, the agent would first call search tools, then use this to generate
        # a comprehensive response

        # For now, we'll provide a simple implementation that works with the query engine
        results = wrapper.context.query_engine.semantic_search(
            query=query,
            n_results=5,
            similarity_threshold=0.6
        )

        response = wrapper.context.query_engine.generate_response(
            query=query,
            context_results=results
        )

        return response

    except Exception as e:
        return f"Error generating summary response: {str(e)}"
