from datetime import datetime
import logging
from fastapi import HTTPException
from sqlalchemy import func
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from typing import Optional, List, Tuple

from api.core.roles.models import Role
from api.utility.errors import BecoException
from .models import Workflow, WorkflowActionMaster, WorkflowDocumentState, WorkflowTransition, WorkflowState
from .schemas import WorkflowBase, WorkflowCreate, WorkflowDocumentStateRead, WorkflowRead, WorkflowDocumentStateBase, WorkflowTransitionBase, WorkflowTransitionRead
from sqlalchemy.exc import SQLAlchemyError

from sqlalchemy.orm import selectinload
from sqlalchemy import and_


from sqlalchemy import func
logger = logging.getLogger(__name__)

class WorkflowService:

    async def create_workflow(self, session: AsyncSession, workflow_data: WorkflowCreate,user_id:int) -> WorkflowRead:
        """
        Create a new workflow with document states and transitions.
        """
        logger.info("Starting workflow creation for: %s", workflow_data.workflow_name)

        try:
            # Start workflow creation
            logger.info("Creating new workflow...")
            workflow = Workflow(
                workflow_name=workflow_data.workflow_name,
                document_type_id=workflow_data.document_type_id,
                is_active=workflow_data.is_active,
                dont_override_status=workflow_data.dont_override_status,
                send_email_alert=workflow_data.send_email_alert,
                workflow_state_field=workflow_data.workflow_state_field,
                created_by_id=user_id,
                modified_by_id=user_id
            )
            session.add(workflow)
            await session.flush()  # Get workflow ID after flush
            logger.info("Workflow created with ID: %s", workflow.id)

            # Map workflow states to their IDs
            state_names = [doc_state.workflow_state_name for doc_state in workflow_data.document_states]
            states = await session.exec(select(WorkflowState).where(WorkflowState.state.in_(state_names)))
            states_list = states.all()  # Extract the full list
            state_mapping = {state.state: state.id for state in states_list}

            missing_states = set(state_names) - set(state_mapping.keys())
            if missing_states:
                logger.error("Missing workflow states: %s", missing_states)
                raise BecoException(
                message=f"Invalid workflow states: {', '.join(missing_states)}",
                error_code="invalid_workflow_states",
                status_code=400
            )


            # Add document states
            document_states_to_add = [
                WorkflowDocumentState(
                    workflow_id=workflow.id,
                    state_id=state_mapping[doc_state.workflow_state_name],
                    doc_status=doc_state.doc_status,
                    update_field=doc_state.update_field,
                    update_value=doc_state.update_value,
                    only_allow_edit_for=doc_state.only_allow_edit_for,
                    message=doc_state.message,
                    is_optional_state=doc_state.is_optional_state,
                )
                for doc_state in workflow_data.document_states
            ]
            session.add_all(document_states_to_add)
            await session.flush()  # Flush to generate IDs for document states
            logger.info("Added %d document states.", len(document_states_to_add))

            # Map actions to their IDs
            action_names = [transition.action for transition in workflow_data.transitions]
            actions = await session.exec(select(WorkflowActionMaster).where(WorkflowActionMaster.workflow_action_name.in_(action_names)))
            actions_list = actions.all()  # Extract the full list
            action_mapping = {action.workflow_action_name: action.id for action in actions_list}

            missing_actions = set(action_names) - set(action_mapping.keys())
            if missing_actions:
                logger.error("Missing workflow actions: %s", missing_actions)
                raise BecoException(
                message=f"Missing workflow actions: {', '.join(missing_actions)}",
                error_code="invalid_workflow_actions",
                status_code=400
            )
            # Add transitions
            transitions_to_add = []
            for transition in workflow_data.transitions:
                current_state_id = state_mapping.get(transition.current_state_name)
                next_state_id = state_mapping.get(transition.next_state_name)
                action_id = action_mapping.get(transition.action)

                # Validate states and actions
                if not current_state_id or not next_state_id or not action_id:
                    logger.error("Invalid transition: %s -> %s with action %s", transition.current_state_name,
                                transition.next_state_name, transition.action)
                    raise BecoException(
                    message=f"Invalid transition: {transition.current_state_name} -> {transition.next_state_name} with action {transition.action}",
                    error_code="invalid_transition",
                    status_code=400
                )
                # Optionally map allowed_role_id
                allowed_role_id = None
                if transition.allowed_roles:
                    allowed_role_name = transition.allowed_roles[0]
                    allowed_role = await session.exec(select(Role).where(Role.name == allowed_role_name))
                    allowed_role_data = allowed_role.first()
                    if not allowed_role_data:
                        logger.warning("Role '%s' not found. Transition will not have an allowed role.", allowed_role_name)
                    else:
                        allowed_role_id = allowed_role_data.id

                transitions_to_add.append(
                    WorkflowTransition(
                        workflow_id=workflow.id,
                        state_id=current_state_id,
                        next_state_id=next_state_id,
                        action_id=action_id,
                        allowed_role_id=allowed_role_id,
                    )
                )
            session.add_all(transitions_to_add)
            await session.flush()  # Flush to generate IDs for transitions
            logger.info("Added %d transitions.", len(transitions_to_add))

            # Prepare the response while the session is active
            response = WorkflowRead(
                id=workflow.id,
                data=WorkflowBase(
                    workflow_name=workflow.workflow_name,
                    document_type_id=workflow.document_type_id,
                    is_active=workflow.is_active,
                    dont_override_status=workflow.dont_override_status,
                    send_email_alert=workflow.send_email_alert,
                    workflow_state_field=workflow.workflow_state_field,
                    modified_by=None,
                    owner=None,
                ),
                document_states=[
                    WorkflowDocumentStateRead(
                        id=doc_state.id,
                        # only_allow_edit_for_name=doc_state.only_allow_edit_for.name if doc_state.only_allow_edit_for else None,
                        doc_status=doc_state.doc_status,
                        update_field=doc_state.update_field,
                        update_value=doc_state.update_value,
                        only_allow_edit_for=doc_state.only_allow_edit_for,
                        message=doc_state.message,
                        is_optional_state=doc_state.is_optional_state,
                        workflow_state_name=[state for state, state_id in state_mapping.items() if state_id == doc_state.state_id][0]
                    )
                    for doc_state in document_states_to_add
                ],
                transitions=[
                    WorkflowTransitionRead(
                        id=transition.id,
                        data=WorkflowTransitionBase(
                            current_state_name=[
                                state for state, state_id in state_mapping.items() if state_id == transition.state_id
                            ][0],
                            next_state_name=[
                                state for state, state_id in state_mapping.items() if state_id == transition.next_state_id
                            ][0],
                            action=[
                                action for action, action_id in action_mapping.items() if action_id == transition.action_id
                            ][0],
                            allowed_roles=[transition.allowed_role.name] if transition.allowed_role else []  # Fix: Ensure this is always a list
                        ),
                        allowed_role_name=transition.allowed_role.name if transition.allowed_role else None
                    )
                    for transition in transitions_to_add
                ]

            )

            logger.info("Workflow '%s' created successfully.", workflow_data.workflow_name)
            return response

        except SQLAlchemyError as e:
            raise BecoException(
            message="Database operation failed",
            error_code="database_failure",
            status_code=500
        ) from e
        # except Exception as e:
        #     raise BecoException(
        #     message="An unexpected error occurred",
        #     error_code="unexpected_error",
        #     status_code=500
        # ) from e




    async def get_all_workflows(self, session: AsyncSession, limit: int = 10, offset: int = 0, query: Optional[str] = None) -> Tuple[List[WorkflowRead], int]:
        """
        Fetch all non-disabled workflows with their document states and transitions, with pagination and optional filtering based on a query string.
        """
        try:
            # Build the base query with eager loading
            stmt = select(Workflow).options(
                selectinload(Workflow.document_states).selectinload(WorkflowDocumentState.state),
                selectinload(Workflow.transitions).selectinload(WorkflowTransition.current_state),
                selectinload(Workflow.transitions).selectinload(WorkflowTransition.next_state),
                selectinload(Workflow.transitions).selectinload(WorkflowTransition.action_master),
                selectinload(Workflow.transitions).selectinload(WorkflowTransition.allowed_role),
            ).where(Workflow.disabled == False)  # Filter out disabled workflows

            # Apply search filter if query is provided
            if query:
                stmt = stmt.where(
                    Workflow.workflow_name.ilike(f"%{query}%")  # Assuming workflow_name is the field to search
                )

            stmt = stmt.limit(limit).offset(offset)
            workflows = (await session.exec(stmt)).all()

            # Calculate total count including the filter but excluding pagination limits
            total_count_stmt = select(func.count()).select_from(
                select(Workflow).where(and_(
                    Workflow.disabled == False,
                    stmt.whereclause
                ))
            )
            total_count = (await session.exec(total_count_stmt)).first()

            if not workflows:
                logger.warning("No workflows found at the current page.")
                return [], 0

            return [self._prepare_workflow_response(workflow) for workflow in workflows], total_count

        except SQLAlchemyError as e:
            logger.error(f"Database operation failed: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail="Database operation failed"
            ) from e


    async def get_workflow_by_id(self, session: AsyncSession, workflow_id: int) -> WorkflowRead:
        """
        Fetch a single workflow by ID with its document states and transitions.
        """
        logger.info("Fetching workflow with ID: %d", workflow_id)

        try:
            stmt = select(Workflow).where(Workflow.id == workflow_id).options(
                selectinload(Workflow.document_states).selectinload(WorkflowDocumentState.state),
                selectinload(Workflow.document_states).selectinload(WorkflowDocumentState.role),
                selectinload(Workflow.transitions).selectinload(WorkflowTransition.current_state),
                selectinload(Workflow.transitions).selectinload(WorkflowTransition.next_state),
                selectinload(Workflow.transitions).selectinload(WorkflowTransition.action_master),
                selectinload(Workflow.transitions).selectinload(WorkflowTransition.allowed_role),
            )
            workflow = (await session.exec(stmt)).first()

            if not workflow:
                logger.warning("Workflow with ID %d not found.", workflow_id)
                raise HTTPException(status_code=404, detail="Workflow not found.")

            logger.info("Workflow with ID %d fetched successfully.", workflow_id)
            return self._prepare_workflow_response(workflow)

        except SQLAlchemyError as e:
            logger.error("Database error while fetching workflow ID %d: %s", workflow_id, e, exc_info=True)
            raise HTTPException(status_code=500, detail=f"Database error: {e}")
        except Exception as e:
            logger.error("Unexpected error while fetching workflow ID %d: %s", workflow_id, e, exc_info=True)
            raise HTTPException(status_code=500, detail=f"Unexpected error: {e}")




    def _prepare_workflow_response(self, workflow: Workflow) -> WorkflowRead:
        """
        Helper function to prepare WorkflowRead response.
        """
        # Prepare document states
        document_states = [
            WorkflowDocumentStateRead(
                id=state.id,
                # only_allow_edit_for_name=state.role.name if state.only_allow_edit_for else None,  # Display role name and role ID
                doc_status=state.doc_status,
                update_field=state.update_field,
                update_value=state.update_value,
                only_allow_edit_for= state.only_allow_edit_for,
                message=state.message,
                is_optional_state=state.is_optional_state,
                workflow_state_name=state.state.state,
            )
            for state in workflow.document_states
        ]

        # Prepare transitions
        transitions = [
            WorkflowTransitionRead(
                id=transition.id,  # Include the ID field
                allowed_role_name=transition.allowed_role.name if transition.allowed_role else None,  # Map allowed_role_name
                data=WorkflowTransitionBase(
                    current_state_name=transition.current_state.state,
                    next_state_name=transition.next_state.state,
                    action=transition.action_master.workflow_action_name,
                    allowed_roles=[transition.allowed_role.name] if transition.allowed_role else [],
                    allowed_role_id=transition.allowed_role_id,  # Explicitly include allowed_role_id
                )
            )
            for transition in workflow.transitions
        ]

        # Prepare the workflow response
        return WorkflowRead(
            id=workflow.id,
            data=WorkflowBase(
                workflow_name=workflow.workflow_name,
                document_type_id=workflow.document_type_id,
                is_active=workflow.is_active,
                dont_override_status=workflow.dont_override_status,
                send_email_alert=workflow.send_email_alert,
                workflow_state_field=workflow.workflow_state_field,
                # owner=workflow.created_by_username,
                # modofiied_by=workflow.modified_by_username,
            ),
            document_states=document_states,
            transitions=transitions,
        )





    async def get_workflow_by_name(self, session: AsyncSession, workflow_name: str) -> Optional[Workflow]:
        """
        Fetch a workflow by its name.
        """
        stmt = select(Workflow).where(Workflow.workflow_name == workflow_name)
        result = await session.exec(stmt)
        return result.first()
    





   



    async def map_role_names_to_ids(self, session: AsyncSession, role_names: Optional[List[str]]) -> Optional[List[int]]:
        """
        Map role names to their corresponding IDs by querying the database.
        """
        logger.info("Mapping role names to IDs...")
        if not role_names:
            return None

        # Query the database for roles with the provided names
        roles = await session.exec(select(Role).where(Role.name.in_(role_names)))
        roles_list = roles.all()

        # Create a mapping of role names to IDs
        role_mapping = {role.name: role.id for role in roles_list}

        # Check if all role names were found in the database
        missing_roles = set(role_names) - set(role_mapping.keys())
        if missing_roles:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid role names: {', '.join(missing_roles)}",
            )

        # Return the list of role IDs
        return [role_mapping[name] for name in role_names]

    

    async def update_workflow(self, session: AsyncSession, workflow_id: int, workflow_data: WorkflowCreate,user_id:int) -> WorkflowRead:
        """
        Update an existing workflow with document states and transitions.
        """
        logger.info("Starting workflow update for ID: %s", workflow_id)

        try:
            # Fetch the existing workflow with related data preloaded
            workflow = await session.exec(
                select(Workflow)
                .where(Workflow.id == workflow_id,Workflow.disabled == False)
                .options(
                    selectinload(Workflow.document_states),
                    selectinload(Workflow.transitions),
                )
            )
            workflow = workflow.first()

            if not workflow:
                logger.error("Workflow with ID %s not found.", workflow_id)
                raise BecoException(
                message="No workflows found.",
                error_code="no_workflows",
                status_code=404
            )

            # Update workflow fields
            logger.info("Updating workflow fields...")
            workflow.workflow_name = workflow_data.workflow_name
            workflow.document_type_id = workflow_data.document_type_id
            workflow.is_active = workflow_data.is_active
            workflow.dont_override_status = workflow_data.dont_override_status
            workflow.send_email_alert = workflow_data.send_email_alert
            workflow.workflow_state_field = workflow_data.workflow_state_field
            workflow.modified_date = datetime.utcnow()  # Update the modified timestamp
            workflow.modified_by_id = user_id  # Update the modified_by field


            await session.flush()  # Save changes to the workflow

            # Map workflow states to their IDs
            logger.info("Mapping workflow states...")
            state_names = [doc_state.workflow_state_name for doc_state in workflow_data.document_states]
            states = await session.exec(select(WorkflowState).where(WorkflowState.state.in_(state_names)))
            states_list = states.all()  # Extract the full list
            state_mapping = {state.state: state.id for state in states_list}

            missing_states = set(state_names) - set(state_mapping.keys())
            if missing_states:
                logger.error("Missing workflow states: %s", missing_states)
                raise BecoException(
                    message=f"Invalid workflow states: {', '.join(missing_states)}",
                    error_code="invalid_workflow_states",
                    status_code=400
                )

            # Handle document states
            logger.info("Updating document states...")
            existing_states = {state.state_id: state for state in workflow.document_states}
            updated_state_names = {doc_state.workflow_state_name for doc_state in workflow_data.document_states}

            # Update or add document states
            for doc_state in workflow_data.document_states:
                state_id = state_mapping[doc_state.workflow_state_name]
                if state_id in existing_states:
                    # Update existing state
                    existing_state = existing_states[state_id]
                    existing_state.doc_status = doc_state.doc_status
                    existing_state.update_field = doc_state.update_field
                    existing_state.update_value = doc_state.update_value
                    existing_state.only_allow_edit_for = doc_state.only_allow_edit_for
                    existing_state.message = doc_state.message
                    existing_state.is_optional_state = doc_state.is_optional_state
                else:
                    # Add new state
                    new_state = WorkflowDocumentState(
                        workflow_id=workflow.id,
                        state_id=state_id,
                        doc_status=doc_state.doc_status,
                        update_field=doc_state.update_field,
                        update_value=doc_state.update_value,
                        only_allow_edit_for=doc_state.only_allow_edit_for,
                        message=doc_state.message,
                        is_optional_state=doc_state.is_optional_state,
                    )
                    session.add(new_state)

            # Remove document states not in the update request
            for state_id, existing_state in existing_states.items():
                if state_id not in state_mapping.values():
                    await session.delete(existing_state)

            await session.flush()  # Save changes to document states

            # Map actions to their IDs
            logger.info("Mapping workflow actions...")
            action_names = [transition.action for transition in workflow_data.transitions]
            actions = await session.exec(select(WorkflowActionMaster).where(WorkflowActionMaster.workflow_action_name.in_(action_names)))
            actions_list = actions.all()  # Extract the full list
            action_mapping = {action.workflow_action_name: action.id for action in actions_list}

            missing_actions = set(action_names) - set(action_mapping.keys())
            if missing_actions:
                logger.error("Missing workflow actions: %s", missing_actions)
                raise BecoException(
                    message=f"Invalid workflow Actions: {', '.join(missing_actions)}",
                    error_code="invalid_workflow_states",
                    status_code=400
                )

            # Handle transitions
            logger.info("Updating transitions...")
            existing_transitions = {(trans.state_id, trans.next_state_id): trans for trans in workflow.transitions}
            updated_transition_keys = {(t.current_state_name, t.next_state_name) for t in workflow_data.transitions}

            # Update or add transitions
            for transition in workflow_data.transitions:
                current_state_id = state_mapping.get(transition.current_state_name)
                next_state_id = state_mapping.get(transition.next_state_name)
                action_id = action_mapping.get(transition.action)

                if (current_state_id, next_state_id) in existing_transitions:
                    # Update existing transition
                    existing_transition = existing_transitions[(current_state_id, next_state_id)]
                    existing_transition.action_id = action_id
                    existing_transition.allowed_role_id = None
                    if transition.allowed_roles:
                        allowed_role_name = transition.allowed_roles[0]
                        allowed_role = await session.exec(select(Role).where(Role.name == allowed_role_name))
                        allowed_role_data = allowed_role.first()
                        if allowed_role_data:
                            existing_transition.allowed_role_id = allowed_role_data.id
                else:
                    # Add new transition
                    new_transition = WorkflowTransition(
                        workflow_id=workflow.id,
                        state_id=current_state_id,
                        next_state_id=next_state_id,
                        action_id=action_id,
                        allowed_role_id=None,
                    )
                    if transition.allowed_roles:
                        allowed_role_name = transition.allowed_roles[0]
                        allowed_role = await session.exec(select(Role).where(Role.name == allowed_role_name))
                        allowed_role_data = allowed_role.first()
                        if allowed_role_data:
                            new_transition.allowed_role_id = allowed_role_data.id
                    session.add(new_transition)

            # Remove transitions not in the update request
            for (current_state_id, next_state_id), existing_transition in existing_transitions.items():
                if (current_state_id, next_state_id) not in [(state_mapping[t.current_state_name], state_mapping[t.next_state_name]) for t in workflow_data.transitions]:
                    await session.delete(existing_transition)

            await session.flush()  # Save changes to transitions

            # Prepare the response
            logger.info("Preparing updated workflow response...")
            return self._prepare_workflow_response(workflow)

        except SQLAlchemyError as e:
            raise BecoException(
                message="Database operation failed",
                error_code="database_failure",
                status_code=500
            ) from e
        except Exception as e:
            raise BecoException(
                message="An unexpected error occurred",
                error_code="unexpected_error",
                status_code=500
            ) from e
        



    async def get_state_by_id(self, session: AsyncSession, state_id: int) -> Optional[WorkflowState]:
        """
        Fetch a specific workflow state by its ID.
        """
        statement = select(WorkflowState).where(WorkflowState.id == state_id)
        result = await session.exec(statement)
        return result.first()

    async def get_all_states(self, session: AsyncSession, query: Optional[str] = None, limit: int = 10, offset: int = 0) -> Tuple[List[WorkflowState], int]:
        """
        Fetch all workflow states with pagination and optional filtering by a query string.
        """
        query_stmt = select(WorkflowState)
        if query:
            query_stmt = query_stmt.where(WorkflowState.state.ilike(f"%{query}%"))

        total_count_stmt = select(func.count()).select_from(
            select(WorkflowState.id).where(query_stmt.whereclause)
        )
        total_count = await session.scalar(total_count_stmt)

        query_stmt = query_stmt.limit(limit).offset(offset)
        result = await session.exec(query_stmt)
        states = result.all()

        return states, total_count


    async def get_state_by_name(self, session: AsyncSession, name: str) -> Optional[WorkflowState]:
        """
        Fetch a workflow state by its name to check for uniqueness.
        """
        statement = select(WorkflowState).where(WorkflowState.state == name)
        result = await session.exec(statement)
        return result.first()

    async def create_workflow_state(self,session: AsyncSession, state_data: WorkflowState,user_id:int) -> WorkflowState:
        """
        Create a new workflow state, assuming the name has been verified as unique.
        """
        state_data.created_by_id = user_id
        state_data.modified_by_id = user_id
        session.add(state_data)
        await session.commit()
        await session.refresh(state_data)
        return state_data

    async def update_workflow_state(self, session: AsyncSession, state_id: int, update_data: dict,user_id:int) -> WorkflowState:
        """
        Update an existing workflow state.
        """
        statement = select(WorkflowState).where(WorkflowState.id == state_id)
        result = await session.exec(statement)
        state = result.first()
        if state:
            for key, value in update_data.items():
                setattr(state, key, value)
            state.modified_by_id = user_id
            state.modified_date =datetime.utcnow
            await session.commit()
            await session.refresh(state)
        return state


    async def update_workflow_state(self, session: AsyncSession, state_id: int, update_data: dict, user_id: int) -> WorkflowState:
        """
        Update an existing workflow state with enhanced error handling to log details before rolling back.
        """
  
        statement = select(WorkflowState).where(WorkflowState.id == state_id)
        result = await session.exec(statement)
        state = result.first()
        if not state:
            return None  # Or raise an HTTPException if this is meant to be used in an API

        for key, value in update_data.items():
            setattr(state, key, value)

            state.modified_by_id = user_id
            state.modified_date = datetime.utcnow()

            await session.commit()
            await session.refresh(state)
            return state

       





    async def delete_workflow_state(self, session: AsyncSession, state_id: int,user_id:int) -> Optional[WorkflowState]:
            """
            Soft delete a workflow state by marking it as disabled, ensuring the state exists and is not already disabled.
            """
            statement = select(WorkflowState).where(WorkflowState.id == state_id, WorkflowState.disabled == False)
            result = await session.exec(statement)
            state = result.first()
            if state:
                state.disabled = True
                state.modified_by_id = user_id
                state.modified_date = datetime.utcnow()
                await session.commit()
                await session.refresh(state)
                return state
            else:
                return None  # State not found or already disabled
            




    async def create_action_master(self, session: AsyncSession, action_data: WorkflowActionMaster,user_id: int) -> WorkflowActionMaster:
            action_data.created_by_id = user_id
            action_data.modified_by_id = user_id
            session.add(action_data)
            await session.commit()
            await session.refresh(action_data)
            return action_data

    async def get_action_master_by_id(self, session: AsyncSession, action_id: int) -> Optional[WorkflowActionMaster]:
            statement = select(WorkflowActionMaster).where(WorkflowActionMaster.id == action_id)
            result = await session.exec(statement)
            return result.first()
        
    async def list_action_masters(self, session: AsyncSession, query: Optional[str] = None, limit: int = 10, offset: int = 0) -> Tuple[List[WorkflowActionMaster], int]:
            """
            List all action masters that are not disabled, with pagination, optionally filtered by a query string matching their names.
            """
            try:
                query_stmt = select(WorkflowActionMaster).where(WorkflowActionMaster.disabled == False)  # Filter out disabled records
                if query:
                    query_stmt = query_stmt.where(WorkflowActionMaster.workflow_action_name.ilike(f"%{query}%"))

                total_count_stmt = select(func.count()).select_from(
                    select(WorkflowActionMaster.id).where(query_stmt.whereclause)
                )
                total_count = await session.scalar(total_count_stmt)

                query_stmt = query_stmt.limit(limit).offset(offset)
                result = await session.exec(query_stmt)
                actions = result.all()


                return actions, total_count
            except Exception as e:
                logger.error(f"Error fetching action masters: {e}")
                raise



    async def update_action_master(self, session: AsyncSession, action_id: int, update_data: dict,user_id:int) -> Optional[WorkflowActionMaster]:
            statement = select(WorkflowActionMaster).where(WorkflowActionMaster.id == action_id)
            result = await session.exec(statement)
            action = result.first()
            if action:
                for key, value in update_data.items():
                    setattr(action, key, value)
                action.modified_date = datetime.utcnow()
                action.modified_by_id = user_id
                await session.commit()
                await session.refresh(action)
                return action
            return None




    async def delete_action_master(self, session: AsyncSession, action_id: int,user_id:int) -> Optional[WorkflowActionMaster]:
            statement = select(WorkflowActionMaster).where(WorkflowActionMaster.id == action_id,WorkflowState.disabled == False)
            result = await session.exec(statement)
            action = result.first()
            if action:
                # Assuming soft delete is done by a disabled field
                action.disabled = True
                action.modified_date = datetime.utcnow()
                action.modified_by_id = user_id
                await session.commit()
                await session.refresh(action)
                return action
            print(action)
            return None