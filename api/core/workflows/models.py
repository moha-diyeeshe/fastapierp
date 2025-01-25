from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import datetime

from api.db.main import Base


# document type model
class DocumentType(Base, table=True):
    document_name: str = Field(sa_column_kwargs={"nullable": False, "unique": True})
    description: Optional[str] = Field(default=None)

    workflows: List["Workflow"] = Relationship(back_populates="document_type")
    workflow_actions: List["WorkflowAction"] = Relationship(back_populates="document_type")

# Workflow Model
class Workflow(Base, table=True):
    workflow_name: str = Field(sa_column_kwargs={"nullable": False})
    document_type: str = Field(sa_column_kwargs={"nullable": False})
    is_active: bool = Field(default=True)
    dont_override_status: bool = Field(default=False)
    send_email_alert: bool = Field(default=False)
    workflow_state_field: str = Field(sa_column_kwargs={"nullable": False})
    workflow_data: str = Field(sa_column_kwargs={"nullable": False, "index": True})  # JSON stored as string

    document_states: List["WorkflowDocumentState"] = Relationship(back_populates="workflow")
    transitions: List["WorkflowTransition"] = Relationship(back_populates="workflow")

# Workflow Document State Model
class WorkflowDocumentState(Base, table=True):
    workflow_id: int = Field(foreign_key="workflow.id")
    state_id: int = Field(foreign_key="workflowstate.id", nullable=False)  # Adjusted to reference the WorkflowState table
    doc_status: str = Field(sa_column_kwargs={"nullable": False})
    update_field: str = Field(sa_column_kwargs={"nullable": False})
    update_value: str = Field(sa_column_kwargs={"nullable": False})
    only_allow_edit_for: int = Field(foreign_key="role.id")
    message: str = Field()
    next_action_email_template: Optional[str] = Field()
    is_optional_state: bool = Field(default=False)
    workflow_builder_id: int = Field()
    dont_override_status: bool = Field(default=False)

    workflow: Workflow = Relationship(back_populates="document_states")
    state: 'WorkflowState' = Relationship(back_populates="document_states")  # Establish relationship with WorkflowState


# Workflow Transition Model
class WorkflowTransition(Base, table=True):
    workflow_id: int = Field(foreign_key="workflow.id")
    state_id: int = Field(foreign_key="workflowstate.id", alias="state")  # Link to the current state
    action_id: int = Field(foreign_key="workflowaction.id", alias="action")  # Link to the action taken
    next_state_id: int = Field(foreign_key="workflowstate.id", alias="next_state")  # Link to the next state
    allowed: bool = Field(default=True)
    allow_self_approval: bool = Field(default=False)
    condition: str = Field()

    # Relationships
    workflow: Workflow = Relationship(back_populates="transitions")
    current_state: 'WorkflowState' = Relationship(back_populates="current_transitions", sa_relationship_kwargs={"foreign_keys": "[WorkflowTransition.state_id]"})
    next_state: 'WorkflowState' = Relationship(back_populates="next_transitions", sa_relationship_kwargs={"foreign_keys": "[WorkflowTransition.next_state_id]"})
    action: 'WorkflowAction' = Relationship(back_populates="transitions")


# Workflow State Model
class WorkflowState(Base, table=True):
    state: str = Field(sa_column_kwargs={"nullable": False})
    icon: str = Field()
    style: str = Field()
    document_states: List["WorkflowDocumentState"] = Relationship(back_populates="state")  # Reverse relationship


# Workflow Action Model
class WorkflowAction(Base, table=True):
    status: str = Field(nullable=False)
    reference_name: str = Field(nullable=False)
    reference_document_type: str = Field(nullable=False)  # Changed to string type
    user_id: int = Field(foreign_key="user.id")
    workflow_state_id: int = Field(foreign_key="workflowstate.id")
    completed_by_user_id: int = Field(foreign_key="user.id")
    completed_by_role_id: int = Field(foreign_key="role.id")

    permitted_roles: List["WorkflowActionPermittedRole"] = Relationship(back_populates="workflow_action")

# Workflow Action Master Model
class WorkflowActionMaster(Base, table=True):
    workflow_action_name: str = Field(sa_column_kwargs={"nullable": False})

# Workflow Action Permitted Role Model
class WorkflowActionPermittedRole(Base, table=True):
    workflow_action_id: int = Field(foreign_key="workflowaction.id")
    role_id: int = Field(foreign_key="role.id")

    workflow_action: 'WorkflowAction' = Relationship(back_populates="permitted_roles")
    role: 'Role' = Relationship(back_populates="transitions")

