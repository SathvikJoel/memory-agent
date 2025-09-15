"""
Vector Search Package Initialization
"""

from .metadata import DocumentMetadata
from .vector_database import VectorDatabase
from .query_engine import QueryEngine

__version__ = "1.0.0"
__all__ = ["DocumentMetadata", "VectorDatabase", "QueryEngine"]
