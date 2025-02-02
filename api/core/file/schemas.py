from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

# Base Schema for File (Common fields)
class FileBase(BaseModel):
    file_name: str = Field(..., max_length=140, description="Name of the file")
    file_url: str = Field(..., description="URL where the file is stored")
    module: Optional[str] = Field(None, max_length=255, description="Module associated with the file")
    attached_to_name: Optional[str] = Field(None, max_length=140, description="Name of the entity the file is attached to")
    file_size: Optional[int] = Field(None, description="Size of the file in bytes (automatically calculated)")
    attached_to_doctype: Optional[str] = Field(None, max_length=140, description="Document type the file is attached to")
    is_private: bool = Field(False, description="Whether the file is private")
    file_type: Optional[str] = Field(None, max_length=140, description="Type of the file (e.g., PDF, JPEG)")
    is_home_folder: bool = Field(False, description="Whether the file is in the home folder")
    is_attachments_folder: bool = Field(False, description="Whether the file is in the attachments folder")
    thumbnail_url: Optional[str] = Field(None, description="URL of the file's thumbnail")
    folder: Optional[str] = Field(None, max_length=255, description="Folder where the file is stored")
    is_folder: bool = Field(False, description="Whether the file is a folder")
    attached_to_field: Optional[str] = Field(None, max_length=140, description="Field the file is attached to")
    old_parent: Optional[str] = Field(None, max_length=140, description="Previous parent folder of the file")
    content_hash: Optional[str] = Field(None, max_length=140, description="Hash of the file content")

    class Config:
        json_schema_extra = {
            "example": {
                "file_name": "example.pdf",
                "file_url": "https://example.com/files/example.pdf",
                "module": "Documents",
                "attached_to_name": "Invoice 123",
                "file_size": 1024,
                "attached_to_doctype": "Invoice",
                "is_private": False,
                "file_type": "PDF",
                "is_home_folder": False,
                "is_attachments_folder": True,
                "thumbnail_url": "https://example.com/files/example_thumb.jpg",
                "folder": "Invoices",
                "is_folder": False,
                "attached_to_field": "attachment",
                "old_parent": "Old Folder",
                "content_hash": "abc123def456"
            }
        }


# Schema for File Creation (Input)
class FileCreate(FileBase):
    pass






class FileUpdate(BaseModel):
    folder: Optional[str] = Field(None, max_length=255, description="Folder where the file is stored")
    is_private: Optional[bool] = Field(None, description="Whether the file is private")
    attached_to_name: Optional[str] = Field(None, max_length=140, description="Name of the entity the file is attached to")
    module: Optional[str] = Field(None, max_length=255, description="Module associated with the file")
    attached_to_doctype: Optional[str] = Field(None, max_length=140, description="Document type the file is attached to")
    attached_to_field: Optional[str] = Field(None, max_length=140, description="Field the file is attached to")
    old_parent: Optional[str] = Field(None, max_length=140, description="Previous parent folder of the file")

    class Config:
        json_schema_extra = {
            "example": {
                "folder": "Updated Folder",
                "is_private": True,
                "attached_to_name": "Updated Document",
                "module": "Updated Module"
            }
        }

# Schema for File Reading (Output)
class FileRead(FileBase):
    id: int = Field(..., description="Unique identifier for the file")
    created_date: datetime = Field(..., description="Timestamp when the file was created")
    modified_date: datetime = Field(..., description="Timestamp when the file was last updated")

    class Config:
        json_schema_extra = {
            "example": {
                "id": 1,
                "file_name": "example.pdf",
                "file_url": "https://example.com/files/example.pdf",
                "module": "Documents",
                "attached_to_name": "Invoice 123",
                "file_size": 1024,
                "attached_to_doctype": "Invoice",
                "is_private": False,
                "file_type": "PDF",
                "is_home_folder": False,
                "is_attachments_folder": True,
                "thumbnail_url": "https://example.com/files/example_thumb.jpg",
                "folder": "Invoices",
                "is_folder": False,
                "attached_to_field": "attachment",
                "old_parent": "Old Folder",
                "content_hash": "abc123def456",
                "created_at": "2023-10-01T12:00:00",
                "updated_at": "2023-10-01T12:00:00"
            }
        }


# Schema for Paginated File Response
class PaginatedFilesResponse(BaseModel):
    files: List[FileRead]
    total: int = Field(..., description="Total number of files")
    limit: int = Field(..., description="Number of files per page")
    offset: int = Field(..., description="Offset for pagination")

    class Config:
        json_schema_extra = {
            "example": {
                "files": [
                    {
                        "id": 1,
                        "file_name": "example.pdf",
                        "file_url": "https://example.com/files/example.pdf",
                        "module": "Documents",
                        "attached_to_name": "Invoice 123",
                        "file_size": 1024,
                        "attached_to_doctype": "Invoice",
                        "is_private": False,
                        "file_type": "PDF",
                        "is_home_folder": False,
                        "is_attachments_folder": True,
                        "thumbnail_url": "https://example.com/files/example_thumb.jpg",
                        "folder": "Invoices",
                        "is_folder": False,
                        "attached_to_field": "attachment",
                        "old_parent": "Old Folder",
                        "content_hash": "abc123def456",
                        "created_at": "2023-10-01T12:00:00",
                        "updated_at": "2023-10-01T12:00:00"
                    }
                ],
                "total": 100,
                "limit": 10,
                "offset": 0
            }
        }