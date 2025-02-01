from typing import List, Optional
from fastapi import APIRouter, Depends, Form, HTTPException, File, Query, UploadFile, status
from sqlmodel.ext.asyncio.session import AsyncSession

from api.core.auth.models import User
from api.utility.dependencies import get_current_user
from .schemas import FileBase, FileRead, FileUpdate, PaginatedFilesResponse
from .service import FileService
from api.db.main import get_session

file_router = APIRouter()
file_service = FileService()


@file_router.post("/upload", response_model=FileRead)
async def upload_file(
    file: UploadFile = File(...),
    folder: str = Form(default="default_folder"),
    is_private: bool = Form(default=False),
    attached_to_name: Optional[str] = Form(None),
    module: Optional[str] = Form(None),
    attached_to_doctype: Optional[str] = Form(None),
    attached_to_field: Optional[str] = Form(None),
    current_user:  User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
):
    db_file = await file_service.create_file(
        session=session,
        file=file,
        user_id=current_user.id,
        folder=folder,
        is_private=is_private,
        attached_to_name=attached_to_name,
        module=module,
        attached_to_doctype=attached_to_doctype,
        attached_to_field=attached_to_field,

    )
    if not db_file:
        raise HTTPException(status_code=500, detail="Failed to save the file")
    return db_file


# Get a file by ID
@file_router.get("/{file_id}", response_model=FileRead)
async def read_file(file_id: int, session: AsyncSession = Depends(get_session)):
    return await file_service.get_file_by_id(session, file_id)





# Get all files with pagination

@file_router.get("/", response_model=PaginatedFilesResponse)
async def read_files(
    skip: int = Query(0, description="Number of files to skip for pagination"),
    limit: int = Query(10, description="Maximum number of files returned"),
    search_query: Optional[str] = Query(None, description="Search query to filter files"),
    session: AsyncSession = Depends(get_session)
):
    files = await file_service.get_all_files(session, skip=skip, limit=limit, search_query=search_query)
    # It's inefficient to call get_all_files without limit and skip just to count,
    # Consider adjusting the service method to better handle counting if large data volumes are expected
    total = len(await file_service.get_all_files(session, search_query=search_query))
    return {"files": files, "total": total, "limit": limit, "offset": skip}


# Update a file
@file_router.put("/{file_id}", response_model=FileRead)
async def update_file_route(
    file_id: int,
    file_data: FileUpdate,  # Use Pydantic model for better validation and structure
    session: AsyncSession = Depends(get_session),
    current_user:  User = Depends(get_current_user),

):
    updated_file = await file_service.update_file(session, file_id, file_data.model_dump(exclude_unset=True), user_id=current_user.id)
    return updated_file


# Delete a file
@file_router.delete("/{file_id}")
async def delete_file_route(file_id: int,
                            session: AsyncSession = Depends(get_session),
                            current_user:  User = Depends(get_current_user),
                            ):
    await file_service.delete_file(session, file_id,user_id=current_user.id)
    return {"message": "File deleted successfully"}

# Get files by folder


@file_router.get("/folder/{folder}", response_model=List[FileRead])
async def read_files_by_folder(folder: str, session: AsyncSession = Depends(get_session)):
    return await file_service.get_files_by_folder(session, folder)

# Get files by module


@file_router.get("/module/{module}", response_model=List[FileRead])
async def read_files_by_module(module: str, session: AsyncSession = Depends(get_session)):
    return await file_service.get_files_by_module(session, module)
