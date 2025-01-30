from datetime import datetime
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

# Document Type Schema
class DocumentTypeBase(BaseModel):
    document_name: str
    description: Optional[str] = None

class DocumentTypeRead(BaseModel):
    data: DocumentTypeBase








# Workflow State Schema (Display purpose only)
class WorkflowStateBase(BaseModel):
    state: str
    icon: Optional[str] = None
    style: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "state": "Draft",
                "icon": "draft_icon",
                "style": "primary"
            }
        }

class WorkflowStateRead(BaseModel):
    id:int
    data: WorkflowStateBase





# Workflow Action Master Base Schema
class WorkflowActionMasterBase(BaseModel):
    workflow_action_name: str
    description: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "action_name": "Approve",
                "description": "Approves the document or workflow step."
            }
        }

# Workflow Action Master Read Schema
class WorkflowActionMasterRead(BaseModel):
    id: int
    data: WorkflowActionMasterBase

    class Config:
        json_schema_extra = {
            "example": {
                "id": 1,
                "data": {
                    "action_name": "Approve",
                    "description": "Approves the document or workflow step."
                }
            }
        }




# Document State Schema
class WorkflowDocumentStateBase(BaseModel):
    doc_status: int  # Represents document's current status
    update_field: str  # Field to update
    update_value: str  # The value to set
    only_allow_edit_for: Optional[int] = None  # List of role names allowed to edit
    message: Optional[str] = None  # Step message
    is_optional_state: bool = False  # Indicates if optional
    workflow_state_name: str  # User input state name to be mapped

    class Config:
        json_schema_extra = {
            "example": {
                "doc_status": "0,1,2 0 in progress 1 approved 2 rejected",
                "update_field": "review_status",
                "update_value": "Pending",
                "only_allow_edit_for": 'admin',
                "message": "HR to review the application",
                "is_optional_state": False,
                "workflow_state_name": "In Review"
            }
        }




class WorkflowDocumentStateRead(WorkflowDocumentStateBase):
     id: int  # Add any additional fields expected in the response
    #  only_allow_edit_for_name: str



# Workflow Transition Schema (User inputs names, IDs used internally)
class WorkflowTransitionBase(BaseModel):
    current_state_name: str  # Input state name
    next_state_name: str  # Input state name
    action: str
    allowed_roles: List[str]  # List of role names instead of a single role ID

    class Config:
        json_schema_extra = {
            "example": {
                "current_state_name": "Received",
                "next_state_name": "Under Review",
                "action": "Start Review",
                "allowed_roles": ["HR Manager"]  # Role names instead of IDs
            }
        }


class WorkflowTransitionRead(BaseModel):
    id: int  # Include the ID of the transition
    data: WorkflowTransitionBase
    allowed_role_name: Optional[str]  # Name of the allowed role

    class Config:
        json_schema_extra = {
            "example": {
                "id": 101,  # Transition ID
                "data": {
                    "current_state_name": "Received",
                    "next_state_name": "Under Review",
                    "action": "Start Review",
                    "allowed_role_id": 3
                },
                "allowed_role_name": "HR Manager"  # Role name
            }
        }



# Workflow Base Schema
class WorkflowBase(BaseModel):
    workflow_name: str
    document_type_id: int
    is_active: bool = True
    dont_override_status: bool = False
    send_email_alert: bool = False
    workflow_state_field: str
    modified_by: Optional[str] = None
    # created_date: Optional[datetime] = Field(default_factory=datetime.utcnow)
    # modified_date: Optional[datetime] = Field(default_factory=datetime.utcnow)
    owner: Optional[str] = None

    class Config:
        json_schema_extra = {
            "example": {
                "workflow_name": "Purchase Order Approval",
                "document_type_id": 1,
                "is_active": True,
                "dont_override_status": False,
                "send_email_alert": False,
                "workflow_state_field": "status",
                "modified_by": "Administrator",
                "creation": "2023-01-01T00:00:00",
                "modified": "2023-01-02T12:00:00",
                "owner": "Administrator"
            }
        }


class WorkflowCreate(WorkflowBase):
    document_states: List[WorkflowDocumentStateBase]
    transitions: List[WorkflowTransitionBase]

    class Config:
        json_schema_extra = {
            "example": {
                "workflow_name": "Employee Onboarding",
                "document_type_id": 2,
                "is_active": True,
                "dont_override_status": False,
                "send_email_alert": True,
                "workflow_state_field": "status",
                "document_states": [
                    {
                        "doc_status": "0,1,2 0 in progress 1 approved 2 rejected",
                        "update_field": "review_status",
                        "update_value": "Pending",
                        "only_allow_edit_for": 3,
                        "message": "HR to review the application",
                        "is_optional_state": False,
                        "workflow_state_name": "Received"
                    },
                    {
                        "doc_status": "0,1,2 0 in progress 1 approved 2 rejected",
                        "update_field": "review_status",
                        "update_value": "In Progress",
                        "only_allow_edit_for": 3,
                        "message": "Manager reviewing the application",
                        "is_optional_state": False,
                        "workflow_state_name": "Under Review"
                    },
                    {
                       "doc_status": "0,1,2 0 in progress 1 approved 2 rejected",
                        "update_field": "review_status",
                        "update_value": "Approved",
                        "only_allow_edit_for": 3,
                        "message": "Application approved",
                        "is_optional_state": False,
                        "workflow_state_name": "Approved"
                    }
                ],
                "transitions": [
                    {
                        "current_state_name": "Received",
                        "next_state_name": "Under Review",
                        "action": "Start Review",
                        "allowed_roles": ["HR Manager"]
                    },
                    {
                        "current_state_name": "Under Review",
                        "next_state_name": "Approved",
                        "action": "Approve",
                        "allowed_roles": ["HR Manager"]
                    }
                ]
            }
        }






class WorkflowRead(BaseModel):
    id: int
    data: WorkflowBase
    document_states: List[WorkflowDocumentStateRead]
    transitions: List[WorkflowTransitionRead]

    class Config:
        json_schema_extra = {
            "example": {
                "data": {
                    "workflow_name": "Employee Onboarding",
                    "document_type_id": 2,
                    "is_active": True,
                    "dont_override_status": False,
                    "send_email_alert": False,
                    "workflow_state_field": "status",
                    "modified_by": "Administrator",
                    "creation": "2023-01-01T00:00:00",
                    "modified": "2023-01-02T12:00:00",
                    "owner": "Administrator"
                },
                "document_states": [
                    {"data": {
                        "doc_status": "Received",
                        "update_field": "review_status",
                        "update_value": "Pending",
                        "only_allow_edit_for": 3,
                        "message": "HR to review the application",
                        "is_optional_state": False,
                        "workflow_state_name": "Received"
                    }}
                ],
                "transitions": [
                    {"data": {
                        "current_state_name": "Received",
                        "next_state_name": "Under Review",
                        "action": "Start Review",
                        "allowed_roles": ["HR Manager"]
                    }}
                ]
            }
        }


class PaginatedWorkflowsResponse(BaseModel):
    workflows: List[WorkflowRead]
    total: int
    limit: int
    offset: int

    class Config:
        json_schema_extra = {
            "example": {
                "workflows": [
                    # Examples of WorkflowRead objects
                ],
                "total": 100,
                "limit": 10,
                "offset": 0
            }
        }





class PaginatedActionMastersResponse(BaseModel):
    actions: List[WorkflowActionMasterRead]
    total: int
    limit: int
    offset: int
    class Config:
        json_schema_extra = {
            "example": {
                "actions": [
                    {
                        "id": 1,
                        "data": {
                            "workflow_action_name": "Approve",
                            "description": "Approves the document or workflow step."
                        }
                    }
                ],
                "total": 100,
                "limit": 10,
                "offset": 0
            }
        }





class PaginatedWorkflowStatesResponse(BaseModel):
    states: List[WorkflowStateRead]
    total: int
    limit: int
    offset: int

    class Config:
        json_schema_extra = {
            "example": {
                "states": [
                    {"id": 1, "data": {"state": "Draft", "icon": "draft_icon", "style": "primary"}}
                ],
                "total": 100,
                "limit": 10,
                "offset": 0
            }
        }