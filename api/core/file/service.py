import os
import hashlib
from typing import Optional
from fastapi import UploadFile, HTTPException
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
from datetime import datetime
from .models import File

class FileService:
    async def save_uploaded_file(self, file: UploadFile, upload_dir: str) -> str:
        """Save an uploaded file to the specified directory and return the file path."""
        os.makedirs(upload_dir, exist_ok=True)
        file_path = os.path.join(upload_dir, file.filename)
        with open(file_path, "wb") as buffer:
            buffer.write(await file.read())
        return file_path

    async def calculate_file_hash(self, file_path: str) -> str:
        """Calculate the SHA-256 hash of a file."""
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()

    async def create_file(
        self, session: AsyncSession, file: UploadFile,
        user_id:int,
        folder="default", is_private=False,
        module=None, attached_to_name=None, attached_to_doctype=None,
        attached_to_field=None, old_parent=None,
        
    ) -> File:
        """Create a new file record in the database with all metadata."""
        upload_dir = os.path.join("uploads", folder)
        file_path = await self.save_uploaded_file(file, upload_dir)
        file_size = os.path.getsize(file_path)
        content_hash = await self.calculate_file_hash(file_path)

        # Gather file metadata
        file_data = {
            "file_name": file.filename,
            "file_url": f"{upload_dir}/{file.filename}",
            "file_size": file_size,
            "file_type": file.content_type,
            "content_hash": content_hash,
            "is_private": is_private,
            "folder": folder,
            "module": module,
            "attached_to_name": attached_to_name,
            "attached_to_doctype": attached_to_doctype,
            "attached_to_field": attached_to_field,
            "old_parent": old_parent,
            "created_by_id":user_id,
            "modified_by_id":user_id,

        }

        # Create the file object and add it to the session
        db_file = File(**file_data)
        session.add(db_file)
        await session.commit()
        await session.refresh(db_file)
        return db_file



    async def get_file_by_id(self,session: AsyncSession, file_id: int) -> File:
        """Retrieve a file by its ID."""
        result = await session.exec(select(File).where(File.id == file_id,File.disabled ==False))
        db_file = result.first()
        if not db_file:
            raise HTTPException(status_code=404, detail="File not found")
        return db_file

    async def get_all_files(self,
                        session: AsyncSession,
                        skip: int = 0,
                        limit: int = 10,
                        search_query: Optional[str] = None) -> list[File]:
        """Retrieve all files with pagination and optional search query."""
        query = select(File).where(File.disabled == False)  # Only active files

        # Add search filtering if a search_query is provided
        if search_query:
            search_condition = (
                File.file_name.ilike(f"%{search_query}%") |
                File.module.ilike(f"%{search_query}%") |
                File.attached_to_name.ilike(f"%{search_query}%")
            )
            query = query.where(search_condition)

        # Apply pagination
        query = query.offset(skip).limit(limit)
        result = await session.exec(query)
        return result.all()




    async def update_file(self, session: AsyncSession, file_id: int, file_data: dict,user_id:int) -> File:
        """Update a file's metadata."""
        db_file = await self.get_file_by_id(session, file_id)
        allowed_updates = ['folder', 'is_private', 'attached_to_name', 'module', 'attached_to_doctype', 'attached_to_field', 'old_parent']  # Define which fields can be updated
        for key, value in file_data.items():
            if key in allowed_updates and hasattr(db_file, key):
                setattr(db_file, key, value)
        db_file.modified_date = datetime.utcnow()
        db_file.modified_by_id = user_id
        session.add(db_file)
        await session.commit()
        await session.refresh(db_file)
        return db_file

    async def delete_file(self, session: AsyncSession, file_id: int,user_id:int) -> bool:
        """Soft delete a file by its ID."""
        db_file = await self.get_file_by_id(session, file_id)  # Correct usage with 'self'
        if db_file.disabled:  # If there's a flag for disabled
            return False
        db_file.disabled = True
        db_file.modified_by_id = user_id
        db_file.modified_date = datetime.utcnow()
        session.add(db_file)
        await session.commit()
        return True

    async def get_files_by_folder(self,session: AsyncSession, folder: str) -> list[File]:
        """Retrieve files by folder."""
        result = await session.exec(select(File).where(File.folder == folder))
        return result.all()

    async def get_files_by_module(self,session: AsyncSession, module: str) -> list[File]:
        """Retrieve files by module."""
        result = await session.exec(select(File).where(File.module == module))
        return result.all()