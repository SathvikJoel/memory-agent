"""
Vector Database implementation using Chroma and OpenAI embeddings
"""

import os
import uuid
from typing import List, Dict, Any, Optional, Union
from datetime import datetime
import openai
from openai import AzureOpenAI
from azure.identity import AzureCliCredential, get_bearer_token_provider
import chromadb
from chromadb.config import Settings
from dotenv import load_dotenv

from .metadata import DocumentMetadata

# Load environment variables
load_dotenv()


class VectorDatabase:
    """
    Vector database using Chroma with OpenAI GPT embeddings.

    This class provides functionality to store, index, and search documents
    using semantic similarity with metadata support.
    """

    def __init__(
        self,
        collection_name: str = "vector_search_collection",
        persist_directory: str = "./chroma_db",
        embedding_model: str = "text-embedding-ada-002_2"
    ):
        """
        Initialize the Vector Database.

        Args:
            collection_name: Name of the Chroma collection
            persist_directory: Directory to persist the database
            embedding_model: OpenAI embedding model to use
            openai_api_key: OpenAI API key (if not provided, will look for OPENAI_API_KEY env var)
        """
        self.collection_name = collection_name
        self.persist_directory = persist_directory
        self.embedding_model = embedding_model

        scope = "api://trapi/.default"
        credential = get_bearer_token_provider(AzureCliCredential(), scope)

        endpoint = f'https://trapi.research.microsoft.com/msri'
        api_version = '2024-12-01-preview'
        self.openai_client = AzureOpenAI(
            azure_endpoint=endpoint,
            azure_ad_token_provider=credential,
            api_version=api_version,
        )

        # Initialize Chroma client
        self.chroma_client = chromadb.PersistentClient(
            path=persist_directory,
            settings=Settings(anonymized_telemetry=False)
        )

        # Get or create collection
        self.collection = self.chroma_client.get_or_create_collection(
            name=collection_name,
            metadata={
                "description": "Vector search collection with metadata support"}
        )

        print(
            f"Vector database initialized with collection '{collection_name}'")
        print(f"Persisting data to: {persist_directory}")

    def _generate_embedding(self, text: str, subject: Optional[str] = None) -> List[float]:
        """
        Generate embedding for given text, optionally enriched with subject.

        Args:
            text: Text to embed
            subject: Optional subject/title to enrich the embedding

        Returns:
            List[float]: Embedding vector
        """
        try:
            # Create enriched text by combining subject and content
            if subject and subject.strip():
                # Format: "Subject: [subject] Content: [text]"
                enriched_text = f"Subject: {subject.strip()} Content: {text}"
            else:
                enriched_text = text

            response = self.openai_client.embeddings.create(
                input=enriched_text,
                model=self.embedding_model
            )
            return response.data[0].embedding
        except Exception as e:
            raise Exception(f"Failed to generate embedding: {str(e)}")

    def _generate_enriched_embedding(self, text: str, metadata: DocumentMetadata) -> List[float]:
        """
        Generate embedding enriched with subject information from metadata.

        Args:
            text: Text content to embed
            metadata: Document metadata to extract subject from

        Returns:
            List[float]: Enriched embedding vector
        """
        try:
            # Only use subject for enrichment
            if metadata.subject and metadata.subject.strip():
                enriched_text = f"Subject: {metadata.subject.strip()} Content: {text}"
            else:
                enriched_text = text

            response = self.openai_client.embeddings.create(
                input=enriched_text,
                model=self.embedding_model
            )
            return response.data[0].embedding
        except Exception as e:
            raise Exception(f"Failed to generate enriched embedding: {str(e)}")

    def add_document(
        self,
        text: str,
        metadata: DocumentMetadata,
        document_id: Optional[str] = None
    ) -> str:
        """
        Add a document to the vector database with enriched embeddings.

        Args:
            text: Document text content
            metadata: Document metadata
            document_id: Optional custom document ID

        Returns:
            str: Document ID
        """
        if document_id is None:
            document_id = str(uuid.uuid4())

        # Generate enriched embedding using metadata
        embedding = self._generate_enriched_embedding(text, metadata)

        # Convert metadata to dict
        metadata_dict = metadata.to_dict()

        # Add to collection
        self.collection.add(
            embeddings=[embedding],
            documents=[text],
            metadatas=[metadata_dict],
            ids=[document_id]
        )

        print(
            f"Added document with ID: {document_id} (with enriched embedding)")
        return document_id

    def add_documents_batch(
        self,
        texts: List[str],
        metadatas: List[DocumentMetadata],
        document_ids: Optional[List[str]] = None
    ) -> List[str]:
        """
        Add multiple documents to the vector database in a batch with enriched embeddings.

        Args:
            texts: List of document texts
            metadatas: List of document metadata
            document_ids: Optional list of custom document IDs

        Returns:
            List[str]: List of document IDs
        """
        if len(texts) != len(metadatas):
            raise ValueError("Number of texts and metadatas must match")

        if document_ids is None:
            document_ids = [str(uuid.uuid4()) for _ in texts]
        elif len(document_ids) != len(texts):
            raise ValueError(
                "Number of document_ids must match number of texts")

        # Generate enriched embeddings for all texts using their metadata
        embeddings = []
        for text, metadata in zip(texts, metadatas):
            embeddings.append(
                self._generate_enriched_embedding(text, metadata))

        # Convert metadata to dicts
        metadata_dicts = [metadata.to_dict() for metadata in metadatas]

        # Add to collection
        self.collection.add(
            embeddings=embeddings,
            documents=texts,
            metadatas=metadata_dicts,
            ids=document_ids
        )

        print(
            f"Added {len(texts)} documents in batch (with enriched embeddings)")
        return document_ids

    def query(
        self,
        query_text: str,
        n_results: int = 5,
        where: Optional[Dict[str, Any]] = None,
        include: Optional[List[str]] = None,
        query_subject: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Query the vector database for similar documents.

        Args:
            query_text: Text to search for
            n_results: Number of results to return
            where: Optional metadata filter
            include: What to include in results (embeddings, documents, metadatas, distances)
            query_subject: Optional subject to enrich the query embedding

        Returns:
            Dict[str, Any]: Query results
        """
        if include is None:
            include = ["documents", "metadatas", "distances"]

        # Generate embedding for query (optionally enriched with subject)
        query_embedding = self._generate_embedding(query_text, query_subject)

        # Query the collection
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=where,
            include=include
        )

        return results

    def get_document(self, document_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a specific document by ID.

        Args:
            document_id: Document ID to retrieve

        Returns:
            Optional[Dict[str, Any]]: Document data or None if not found
        """
        try:
            results = self.collection.get(
                ids=[document_id],
                include=["documents", "metadatas"]
            )

            if results["ids"]:
                return {
                    "id": results["ids"][0],
                    "document": results["documents"][0] if results["documents"] else None,
                    "metadata": results["metadatas"][0] if results["metadatas"] else None
                }
            return None
        except Exception as e:
            print(f"Error retrieving document {document_id}: {str(e)}")
            return None

    def update_document(
        self,
        document_id: str,
        text: Optional[str] = None,
        metadata: Optional[DocumentMetadata] = None
    ) -> bool:
        """
        Update an existing document with enriched embeddings.

        Args:
            document_id: Document ID to update
            text: New text content (optional)
            metadata: New metadata (optional)

        Returns:
            bool: Success status
        """
        try:
            update_data = {"ids": [document_id]}

            if text is not None and metadata is not None:
                # Generate enriched embedding with both text and metadata
                embedding = self._generate_enriched_embedding(text, metadata)
                update_data["embeddings"] = [embedding]
                update_data["documents"] = [text]
                update_data["metadatas"] = [metadata.to_dict()]
            elif text is not None:
                # If only text is provided, try to get existing metadata for enrichment
                existing_doc = self.get_document(document_id)
                if existing_doc and existing_doc.get("metadata"):
                    existing_metadata = DocumentMetadata(
                        **existing_doc["metadata"])
                    embedding = self._generate_enriched_embedding(
                        text, existing_metadata)
                else:
                    # Fallback to simple embedding if no metadata available
                    embedding = self._generate_embedding(text)
                update_data["embeddings"] = [embedding]
                update_data["documents"] = [text]
            elif metadata is not None:
                # If only metadata is updated, regenerate embedding with existing text
                existing_doc = self.get_document(document_id)
                if existing_doc and existing_doc.get("document"):
                    embedding = self._generate_enriched_embedding(
                        existing_doc["document"], metadata)
                    update_data["embeddings"] = [embedding]
                update_data["metadatas"] = [metadata.to_dict()]

            self.collection.update(**update_data)
            print(f"Updated document {document_id} (with enriched embedding)")
            return True
        except Exception as e:
            print(f"Error updating document {document_id}: {str(e)}")
            return False

    def delete_document(self, document_id: str) -> bool:
        """
        Delete a document from the database.

        Args:
            document_id: Document ID to delete

        Returns:
            bool: Success status
        """
        try:
            self.collection.delete(ids=[document_id])
            print(f"Deleted document {document_id}")
            return True
        except Exception as e:
            print(f"Error deleting document {document_id}: {str(e)}")
            return False

    def get_collection_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the collection.

        Returns:
            Dict[str, Any]: Collection statistics
        """
        count = self.collection.count()
        return {
            "total_documents": count,
            "collection_name": self.collection_name,
            "embedding_model": self.embedding_model
        }

    def search_by_metadata(
        self,
        where: Dict[str, Any],
        limit: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Search documents by metadata only.

        Args:
            where: Metadata filter conditions
            limit: Maximum number of results

        Returns:
            Dict[str, Any]: Search results
        """
        return self.collection.get(
            where=where,
            limit=limit,
            include=["documents", "metadatas"]
        )

    def clear_collection(self) -> bool:
        """
        Clear all documents from the collection.

        Returns:
            bool: Success status
        """
        try:
            # Get all document IDs
            all_docs = self.collection.get()
            if all_docs["ids"]:
                self.collection.delete(ids=all_docs["ids"])
            print("Collection cleared successfully")
            return True
        except Exception as e:
            print(f"Error clearing collection: {str(e)}")
            return False
