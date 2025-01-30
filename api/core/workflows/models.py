from sqlalchemy import JSON, Column
from sqlmodel import SQLModel, Field, Relationship
from typing import Any, Dict, Optional, List

from api.db.main import Base


class DocumentType(Base, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    document_name: str = Field(sa_column_kwargs={"nullable": False, "unique": True})
    description: Optional[str] = Field(default=None)

    workflows: List["Workflow"] = Relationship(back_populates="document_type")


class Workflow(Base, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    workflow_name: str = Field(sa_column_kwargs={"nullable": False})
    document_type_id: int = Field(foreign_key="documenttype.id", sa_column_kwargs={"nullable": False})
    is_active: bool = Field(default=True)
    dont_override_status: bool = Field(default=False)
    send_email_alert: bool = Field(default=False)
    workflow_state_field: str = Field(sa_column_kwargs={"nullable": False})
    # workflow_data: Optional[Dict[str, Any]] = Field(
    #     sa_column=Column(JSON, nullable=True),
    #     default_factory=dict  # Default to empty dictionary
    # )

    document_type: "DocumentType" = Relationship(back_populates="workflows")
    document_states: List["WorkflowDocumentState"] = Relationship(back_populates="workflow")
    transitions: List["WorkflowTransition"] = Relationship(back_populates="workflow")


class WorkflowDocumentState(Base, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    workflow_id: int = Field(foreign_key="workflow.id")
    state_id: int = Field(foreign_key="workflowstate.id", nullable=False)
    doc_status: int = Field(sa_column_kwargs={"nullable": False})  # Changed to int directly
    update_field: str = Field(sa_column_kwargs={"nullable": False})
    update_value: str = Field(sa_column_kwargs={"nullable": False})
    only_allow_edit_for: int = Field(foreign_key="role.id")
    message: str = Field()
    next_action_email_template: Optional[str] = Field()
    is_optional_state: bool = Field(default=False)
    workflow_builder_id: int = Field(sa_column_kwargs={"nullable": True})
    dont_override_status: bool = Field(default=False)

    workflow: Workflow = Relationship(back_populates="document_states")
    state: "WorkflowState" = Relationship(back_populates="document_states")
    role: "Role" = Relationship(back_populates="document_states")


class WorkflowTransition(Base, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    workflow_id: int = Field(foreign_key="workflow.id", nullable=False)
    state_id: int = Field(foreign_key="workflowstate.id", nullable=False)
    action_id: int = Field(foreign_key="workflowactionmaster.id", nullable=False)  # Corrected foreign key reference
    next_state_id: int = Field(foreign_key="workflowstate.id", nullable=False)
    allow_self_approval: bool = Field(default=False)
    condition: Optional[str] = Field(default=None)

    # New field to link to a single role
    allowed_role_id: Optional[int] = Field(foreign_key="role.id", nullable=True)  # Nullable if no specific role is set

    # Relationships
    workflow: Workflow = Relationship(back_populates="transitions")
    current_state: "WorkflowState" = Relationship(
        back_populates="current_transitions",
        sa_relationship_kwargs={"foreign_keys": "[WorkflowTransition.state_id]"}
    )
    next_state: "WorkflowState" = Relationship(
        back_populates="next_transitions",
        sa_relationship_kwargs={"foreign_keys": "[WorkflowTransition.next_state_id]"}
    )
    action_master: "WorkflowActionMaster" = Relationship(
        back_populates="transitions",
        sa_relationship_kwargs={"foreign_keys": "[WorkflowTransition.action_id]"}
    )
    allowed_role: "Role" = Relationship(
        sa_relationship_kwargs={"foreign_keys": "[WorkflowTransition.allowed_role_id]"}
    )
class WorkflowState(Base, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    state: str = Field(sa_column_kwargs={"nullable": False})
    icon: str = Field(sa_column_kwargs={"nullable": True})
    style: str = Field(sa_column_kwargs={"nullable": True})

    document_states: List["WorkflowDocumentState"] = Relationship(back_populates="state")
    current_transitions: List["WorkflowTransition"] = Relationship(
        back_populates="current_state", sa_relationship_kwargs={"foreign_keys": "[WorkflowTransition.state_id]"}
    )
    next_transitions: List["WorkflowTransition"] = Relationship(
        back_populates="next_state", sa_relationship_kwargs={"foreign_keys": "[WorkflowTransition.next_state_id]"}
    )


class WorkflowAction(Base, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    status: str = Field(nullable=False)
    reference_name: str = Field(nullable=False)
    reference_document_type_id: int = Field(foreign_key="documenttype.id")
    user_id: int = Field(foreign_key="user.id")
    workflow_state_id: int = Field(foreign_key="workflowstate.id")
    completed_by_user_id: int = Field(foreign_key="user.id")
    completed_by_role_id: int = Field(foreign_key="role.id")

    permitted_roles: List["WorkflowActionPermittedRole"] = Relationship(back_populates="workflow_action")

    @property
    def permitted_role_names(self) -> List[str]:
        return [role.role.name for role in self.permitted_roles]





# workflow action master
class WorkflowActionMaster(Base, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    workflow_action_name: str = Field(sa_column_kwargs={"nullable": False, "unique": True})

    # Relationship with transitions
    transitions: List["WorkflowTransition"] = Relationship(
        back_populates="action_master",
        sa_relationship_kwargs={"foreign_keys": "[WorkflowTransition.action_id]"}
    )



class WorkflowActionPermittedRole(Base, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    workflow_action_id: int = Field(foreign_key="workflowaction.id")
    role_id: int = Field(foreign_key="role.id")

    workflow_action: "WorkflowAction" = Relationship(back_populates="permitted_roles")
    role: "Role" = Relationship(back_populates="permitted_roles")
