from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlmodel.ext.asyncio.session import AsyncSession
from api.core.auth.models import User
from api.core.workflows.models import WorkflowActionMaster, WorkflowState
from api.db.main import get_session
from .schemas import PaginatedActionMastersResponse, PaginatedWorkflowStatesResponse, PaginatedWorkflowsResponse, WorkflowActionMasterBase, WorkflowActionMasterRead, WorkflowCreate, WorkflowRead, WorkflowStateBase, WorkflowStateRead
from .service import WorkflowService
from api.utility.dependencies import RoleChecker, get_current_user

workflow_router = APIRouter()
workflow_service = WorkflowService()

@workflow_router.post(
    "/add",
    response_model=WorkflowRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_workflow(workflow_data: WorkflowCreate, session: AsyncSession = Depends(get_session),current_user:  User = Depends(get_current_user)):
    """
    Create a new workflow and return it with all associated data.
    """
    user_id = current_user.id  # Assuming 'id' is the attribute for user ID

    try:
        if session.is_active:
            await session.rollback()
        async with session.begin():  # Handle transaction here in the router only
            existing_workflow = await workflow_service.get_workflow_by_name(session, workflow_data.workflow_name)

            if existing_workflow:
                raise HTTPException(status_code=400, detail="Workflow with this name already exists.")

            created_workflow = await workflow_service.create_workflow(session, workflow_data,user_id)
            if not created_workflow:
                raise HTTPException(status_code=500, detail="Failed to create workflow.")

            return created_workflow

    except HTTPException as http_err:
        await session.rollback()
        raise http_err  # Forward specific errors
    except Exception as e:
        await session.rollback()
        raise HTTPException(status_code=500, detail=f"An error occurred: {str(e)}")


@workflow_router.get("/workflows", response_model=PaginatedWorkflowsResponse)
async def list_workflows(limit: int = 10, offset: int = 0, query: Optional[str] = None, session: AsyncSession = Depends(get_session)):
    workflows, total_count = await workflow_service.get_all_workflows(session, limit, offset, query)
    return {
        "workflows": workflows,
        "total": total_count,
        "limit": limit,
        "offset": offset
    }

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
    
    current_user:  User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    """
    Update an existing workflow.
    """
    user_id = current_user.id  # Assuming 'id' is the attribute for user ID

        # Ensure no active transaction exists, if so rollback
        

    try:
        if session.is_active:
            await session.rollback()
        async with session.begin():  # Transaction management
            updated_workflow = await workflow_service.update_workflow(session, workflow_id, workflow_data,user_id)
            if not updated_workflow:
                raise HTTPException(status_code=500, detail="Failed to update workflow.")
            return updated_workflow
    except HTTPException as http_err:
        await session.rollback()
        raise http_err
    except Exception as e:
        await session.rollback()
        raise HTTPException(status_code=500, detail=f"An error occurred: {str(e)}")










@workflow_router.get("/workflow-states/list", response_model=PaginatedWorkflowStatesResponse)
async def list_workflow_states(query: Optional[str] = None, limit: int = Query(10, gt=0), offset: int = Query(0, ge=0), session: AsyncSession = Depends(get_session)):
    states, total = await workflow_service.get_all_states(session, query, limit, offset)
    return {
        "states": [WorkflowStateRead(id=state.id, data=WorkflowStateBase(state=state.state, icon=state.icon, style=state.style)) for state in states],
        "total": total,
        "limit": limit,
        "offset": offset
    }



@workflow_router.post("/workflow-states/add", response_model=WorkflowStateRead)
async def create_state(state_data: WorkflowStateBase, session: AsyncSession = Depends(get_session), current_user: User = Depends(get_current_user)):
    print("Received state data:", state_data.model_dump_json(indent=2))
    
    # Check if the state name already exists
    existing_state = await workflow_service.get_state_by_name(session, state_data.state)
    if existing_state:
        raise HTTPException(status_code=400, detail="A state with the given name already exists.")
    
    new_state = WorkflowState(**state_data.model_dump())
    created_state = await workflow_service.create_workflow_state(session, new_state, current_user.id)
    return WorkflowStateRead(id=created_state.id, data=state_data)







# Retrieve a specific workflow state by ID
@workflow_router.get("/workflow-states/{state_id}", response_model=WorkflowStateRead)
async def get_state(state_id: int, session: AsyncSession = Depends(get_session)):
    state = await workflow_service.get_state_by_id(session, state_id)
    if not state:
        raise HTTPException(status_code=404, detail="Workflow state not found")
    return WorkflowStateRead(id=state.id, data=WorkflowStateBase(**state.model_dump()))

# Update an existing workflow state
@workflow_router.put("/workflow-states/{state_id}", response_model=WorkflowStateRead)
async def update_state(state_id: int, state_data: WorkflowStateBase, session: AsyncSession = Depends(get_session),current_user: User = Depends(get_current_user)):
    update_data = state_data.model_dump(exclude_unset=True)
    updated_state = await workflow_service.update_workflow_state(session, state_id, update_data,current_user.id)
    if not updated_state:
        raise HTTPException(status_code=404, detail="Workflow state not found")
    return WorkflowStateRead(id=updated_state.id, data=WorkflowStateBase(**updated_state.model_dump()))

# Delete a workflow state
@workflow_router.delete("/workflow-states/{state_id}", status_code=204)
async def delete_state(state_id: int, session: AsyncSession = Depends(get_session),current_user: User = Depends(get_current_user)):
    state = await workflow_service.delete_workflow_state(session, state_id,current_user.id)
    if not state:
        raise HTTPException(status_code=404, detail="No active (non-disabled) workflow state found with the given ID.")
    return {"message": "Workflow state deleted successfully"}













@workflow_router.post("/action-masters/add", response_model=WorkflowActionMasterRead, status_code=201)
async def create_action_master(action_data: WorkflowActionMasterBase, session: AsyncSession = Depends(get_session),current_user: User = Depends(get_current_user)):
    new_action = WorkflowActionMaster(**action_data.model_dump())
    created_action = await workflow_service.create_action_master(session, new_action,current_user.id)
    return WorkflowActionMasterRead(id=created_action.id, data=action_data)

# Retrieve a specific action master by ID
@workflow_router.get("/action-masters/{action_id}", response_model=WorkflowActionMasterRead)
async def get_action_master(action_id: int, session: AsyncSession = Depends(get_session)):
    action = await workflow_service.get_action_master_by_id(session, action_id)
    if not action:
        raise HTTPException(status_code=404, detail="Action master not found")
    return WorkflowActionMasterRead(id=action.id, data=WorkflowActionMasterBase(**action.dict()))

# Update an existing action master
@workflow_router.put("/action-masters/update/{action_id}", response_model=WorkflowActionMasterRead)
async def update_action_master(action_id: int, action_data: WorkflowActionMasterBase, session: AsyncSession = Depends(get_session),current_user: User = Depends(get_current_user)): 
    update_data = action_data.model_dump(exclude_unset=True)
    updated_action = await workflow_service.update_action_master(session, action_id, update_data,current_user.id)
    if not updated_action:
        raise HTTPException(status_code=404, detail="Action master not found")
    return WorkflowActionMasterRead(id=updated_action.id, data=action_data)

# Delete an action master
@workflow_router.delete("/action-masters/delete/{action_id}", status_code=204)
async def delete_action_master(action_id: int, session: AsyncSession = Depends(get_session),current_user: User = Depends(get_current_user)):    
    action = await workflow_service.delete_action_master(session, action_id,current_user.id)
    print(action)

    if not action:
        raise HTTPException(status_code=404, detail="No workflow action master found with the given ID.")
    
    return {"message": "Action master deleted successfully"}





# List all action masters or search by query
@workflow_router.get("/action-masters/", response_model=PaginatedActionMastersResponse)
async def list_action_masters(query: Optional[str] = None, limit: int = Query(10, gt=0), offset: int = Query(0, ge=0), session: AsyncSession = Depends(get_session)):
    actions, total = await workflow_service.list_action_masters(session, query, limit, offset)
    return {
        "actions": [WorkflowActionMasterRead(id=action.id, data=WorkflowActionMasterBase(**action.__dict__)) for action in actions],
        "total": total,
        "limit": limit,
        "offset": offset
    }