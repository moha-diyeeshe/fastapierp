from sqlmodel import SQLModel, Field
from typing import Optional

from api.db.main import Base

class File(Base, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    file_name: str = Field(sa_column_kwargs={ "nullable": False})
    file_url: str = Field(sa_column_kwargs={"nullable": False})  # Considered longtext in SQL, default to text in SQLModel
    module: Optional[str] = Field(default=None, )
    attached_to_name: Optional[str] = Field(default=None)
    file_size: Optional[int] = Field(default=None)
    attached_to_doctype: Optional[str] = Field(default=None)
    is_private: bool = Field(default=False)  # Storing as int, handled as boolean
    file_type: Optional[str] = Field(default=None)
    is_home_folder: bool = Field(default=False)  # Storing as int, handled as boolean
    is_attachments_folder: bool = Field(default=False)  # Storing as int, handled as boolean
    thumbnail_url: Optional[str] = Field(default=None)  # Text field in SQL
    folder: Optional[str] = Field(default=None, )
    is_folder: bool = Field(default=False)  # Storing as int, handled as boolean
    attached_to_field: Optional[str] = Field(default=None)
    old_parent: Optional[str] = Field(default=None)
    content_hash: Optional[str] = Field(default=None)

