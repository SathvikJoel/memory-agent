"""
Metadata class for storing document information with vectors
"""

from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field


class DocumentMetadata(BaseModel):
    """
    Metadata class to store information associated with each vector.

    This class stores essential metadata like sender, recipient, timestamp,
    and other custom fields that can be useful for filtering and organizing
    vector search results.
    """

    to: str = Field(..., description="Recipient of the document/message")
    from_: str = Field(..., alias="from",
                       description="Sender of the document/message")
    timestamp: datetime = Field(
        default_factory=datetime.now, description="When the document was created")
    document_type: Optional[str] = Field(
        default="text", description="Type of document (email, message, article, etc.)")
    subject: Optional[str] = Field(
        default=None, description="Subject or title of the document")
    tags: Optional[str] = Field(
        default="", description="Tags associated with the document (comma-separated)")
    priority: Optional[str] = Field(
        default="normal", description="Priority level (low, normal, high, urgent)")
    status: Optional[str] = Field(
        default="active", description="Document status (active, archived, deleted)")
    category: Optional[str] = Field(
        default=None, description="Category or classification of the document")
    source: Optional[str] = Field(
        default=None, description="Source of the document")
    language: Optional[str] = Field(
        default="en", description="Language of the document")
    custom_fields: Optional[Dict[str, Any]] = Field(
        default_factory=dict, description="Additional custom metadata fields")

    class Config:
        """Pydantic configuration"""
        populate_by_name = True
        json_encoders = {
            datetime: lambda dt: dt.isoformat()
        }

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert metadata to dictionary format for storage in Chroma.

        Returns:
            Dict[str, Any]: Dictionary representation of metadata
        """
        data = self.model_dump(by_alias=True)
        # Convert datetime to timestamp (numeric) for Chroma compatibility
        if isinstance(data.get('timestamp'), datetime):
            data['timestamp'] = data['timestamp'].timestamp()

        # Flatten custom_fields into the main dictionary
        if data.get('custom_fields'):
            custom = data.pop('custom_fields')
            for key, value in custom.items():
                # Prefix custom fields to avoid conflicts
                data[f"custom_{key}"] = value
        elif 'custom_fields' in data:
            # Remove empty custom_fields
            data.pop('custom_fields')

        # Remove None values as Chroma doesn't support them
        data = {k: v for k, v in data.items() if v is not None}

        # Tags are already strings, no conversion needed

        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DocumentMetadata':
        """
        Create DocumentMetadata instance from dictionary.

        Args:
            data: Dictionary containing metadata

        Returns:
            DocumentMetadata: Instance created from dictionary
        """
        # Convert timestamp string back to datetime
        if 'timestamp' in data:
            if isinstance(data['timestamp'], str):
                data['timestamp'] = datetime.fromisoformat(data['timestamp'])
            elif isinstance(data['timestamp'], (int, float)):
                data['timestamp'] = datetime.fromtimestamp(data['timestamp'])

        # Extract custom fields
        custom_fields = {}
        keys_to_remove = []
        for key, value in data.items():
            if key.startswith('custom_'):
                custom_fields[key[7:]] = value  # Remove 'custom_' prefix
                keys_to_remove.append(key)

        for key in keys_to_remove:
            data.pop(key)

        if custom_fields:
            data['custom_fields'] = custom_fields

        # Tags are already strings, no conversion needed

        return cls(**data)

    def add_custom_field(self, key: str, value: Any) -> None:
        """
        Add a custom field to the metadata.

        Args:
            key: Field name
            value: Field value
        """
        if self.custom_fields is None:
            self.custom_fields = {}
        self.custom_fields[key] = value

    def get_custom_field(self, key: str, default: Any = None) -> Any:
        """
        Get a custom field value.

        Args:
            key: Field name
            default: Default value if field doesn't exist

        Returns:
            Field value or default
        """
        if self.custom_fields is None:
            return default
        return self.custom_fields.get(key, default)

    def __str__(self) -> str:
        """String representation of metadata"""
        return f"DocumentMetadata(from={self.from_}, to={self.to}, timestamp={self.timestamp}, type={self.document_type})"

    def __repr__(self) -> str:
        """Detailed string representation"""
        return self.__str__()
