from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel.ext.asyncio.session import AsyncSession
from api.db.main import get_session
from .schemas import WorkflowCreate, WorkflowRead
from .service import WorkflowService
from api.utility.dependencies import RoleChecker

workflow_router = APIRouter()
workflow_service = WorkflowService()

@workflow_router.post(
    "/add",
    response_model=WorkflowRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_workflow(workflow_data: WorkflowCreate, session: AsyncSession = Depends(get_session)):
    """
    Create a new workflow and return it with all associated data.
    """
    try:
        async with session.begin():  # Handle transaction here in the router only
            existing_workflow = await workflow_service.get_workflow_by_name(session, workflow_data.workflow_name)

            if existing_workflow:
                raise HTTPException(status_code=400, detail="Workflow with this name already exists.")

            created_workflow = await workflow_service.create_workflow(session, workflow_data)
            if not created_workflow:
                raise HTTPException(status_code=500, detail="Failed to create workflow.")

            return created_workflow

    except HTTPException as http_err:
        await session.rollback()
        raise http_err  # Forward specific errors
    except Exception as e:
        await session.rollback()
        raise HTTPException(status_code=500, detail=f"An error occurred: {str(e)}")


@workflow_router.get("/workflows", response_model=List[WorkflowRead])
async def list_workflows(session: AsyncSession = Depends(get_session)):
    return await workflow_service.get_all_workflows(session)

@workflow_router.get("/workflows/{workflow_id}", response_model=WorkflowRead)
async def get_workflow(workflow_id: int, session: AsyncSession = Depends(get_session)):
    return await workflow_service.get_workflow_by_id(session, workflow_id)





@workflow_router.put(
    "/update/{workflow_id}",
    response_model=WorkflowRead,
    status_code=status.HTTP_200_OK,
)
async def update_workflow(
    workflow_id: int,
    workflow_data: WorkflowCreate,
    session: AsyncSession = Depends(get_session)
):
    """
    Update an existing workflow.
    """
    try:
        async with session.begin():  # Transaction management
            updated_workflow = await workflow_service.update_workflow(session, workflow_id, workflow_data)
            if not updated_workflow:
                raise HTTPException(status_code=500, detail="Failed to update workflow.")
            return updated_workflow
    except HTTPException as http_err:
        await session.rollback()
        raise http_err
    except Exception as e:
        await session.rollback()
        raise HTTPException(status_code=500, detail=f"An error occurred: {str(e)}")
