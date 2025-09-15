# Conversation Storage Tools for adding conversations to the vector database

from memory_engine.metadata import DocumentMetadata
from memory_engine.vector_database import VectorDatabase
from agents import RunContextWrapper, function_tool
from dataclasses import dataclass
from typing import Optional, Dict, Any
from datetime import datetime
import sys
import os

# # Add the parent directory to the path to import memory_engine modules
# sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@dataclass
class ConvstoreContext:
    conversation: str
    from_: str
    to: str
    vector_database: VectorDatabase


@function_tool
def store_conversation(
    wrapper: RunContextWrapper[ConvstoreContext],
    summary: str,
    speaker1: str,
    speaker2: str,
    document_type: str = "conversation",
    priority: str = "normal",
    category: Optional[str] = None,
    tags: Optional[str] = None,
    source: Optional[str] = None,
    language: str = "en",
    custom_timestamp: Optional[str] = None
) -> str:
    """
    Store a conversation in the vector database with rich metadata and subject-enriched embeddings.

    This tool takes conversation content and metadata to create a searchable document in the database.
    The summary serves as the subject and should include key entities, dates, topics, and keywords
    for optimal search performance.

    Args:
        summary: Comprehensive summary of the conversation including keywords, entities, dates, and main topics 
                (e.g., "Project Alpha budget discussion between John and Sarah on 2025-09-13, covering Q4 budget allocation, resource planning, and deadline concerns")
        speaker1: Primary speaker/sender identifier (email, username, or name)
        speaker2: Secondary speaker/recipient identifier (email, username, or name)  
        document_type: Type of conversation document (default: "conversation", options: "meeting", "email_thread", "chat", "interview", "call")
        priority: Priority level of the conversation (options: "low", "normal", "high", "urgent", default: "normal")
        category: Category or classification (e.g., "work", "personal", "project", "support", "sales")
        tags: Comma-separated tags for additional classification (e.g., "budget,planning,Q4,urgent")
        source: Source platform or system (e.g., "slack", "teams", "email", "zoom", "phone")
        language: Language of the conversation (default: "en")
        custom_timestamp: Optional custom timestamp in ISO format (YYYY-MM-DDTHH:MM:SS), defaults to current time

    Returns:
        A success message with the document ID and storage confirmation
    """
    try:
        # Get the conversation text from context
        conversation_text = wrapper.context.conversation

        if not conversation_text or not conversation_text.strip():
            return "Error: No conversation content found in context to store."

        if not summary or not summary.strip():
            return "Error: Summary is required and cannot be empty. Please provide a comprehensive summary with keywords, entities, and topics."

        if not speaker1 or not speaker2:
            return "Error: Both speaker1 and speaker2 are required and cannot be empty."

        # Parse custom timestamp if provided
        timestamp = datetime.now()
        if custom_timestamp:
            try:
                timestamp = datetime.fromisoformat(
                    custom_timestamp.replace('Z', '+00:00'))
            except ValueError:
                return f"Error: Invalid timestamp format '{custom_timestamp}'. Please use ISO format (YYYY-MM-DDTHH:MM:SS) or YYYY-MM-DDTHH:MM:SSZ."

        # Create metadata for the conversation
        # Note: We set speaker1 as 'from_' and speaker2 as 'to' to represent conversation direction
        metadata = DocumentMetadata(
            from_=wrapper.context.from_,
            to=wrapper.context.to,
            timestamp=timestamp,
            document_type=document_type,
            subject=summary,  # This will be used for enriched embeddings
            tags=tags or "",
            priority=priority,
            status="active",
            category=category,
            source=source,
            language=language,
            custom_fields={
                "conversation_participants": f"{speaker1}, {speaker2}",
                "storage_timestamp": datetime.now().isoformat(),
                "summary_length": len(summary),
                "content_length": len(conversation_text)
            }
        )

        # Add the conversation to the vector database
        document_id = wrapper.context.vector_database.add_document(
            text=conversation_text,
            metadata=metadata
        )

        # Create a comprehensive response
        response = f"✅ Conversation successfully stored in database!\n\n"
        response += f"📄 Document ID: {document_id}\n"
        response += f"👥 Participants: {speaker1} ↔ {speaker2}\n"
        response += f"📝 Summary: {summary[:100]}{'...' if len(summary) > 100 else ''}\n"
        response += f"📅 Timestamp: {timestamp.strftime('%Y-%m-%d %H:%M:%S')}\n"
        response += f"🏷️  Type: {document_type}\n"
        response += f"⚡ Priority: {priority}\n"

        if category:
            response += f"📂 Category: {category}\n"
        if tags:
            response += f"🏷️  Tags: {tags}\n"
        if source:
            response += f"🔗 Source: {source}\n"

        response += f"📊 Content Length: {len(conversation_text)} characters\n"
        response += f"🔍 The conversation is now searchable with subject-enriched embeddings for better semantic matching.\n"

        return response

    except Exception as e:
        return f"❌ Error storing conversation: {str(e)}\n\nPlease check your inputs and try again."
