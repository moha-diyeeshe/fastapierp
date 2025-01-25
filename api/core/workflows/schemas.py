from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional, Dict, Any

# Document Type Schema
class DocumentTypeBase(BaseModel):
    document_name: str
    description: Optional[str] = None

class DocumentTypeRead(BaseModel):
    data: DocumentTypeBase

# Workflow State Schema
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
    data: WorkflowStateBase

# Workflow Action Schema
class WorkflowActionBase(BaseModel):
    status: str
    reference_name: str
    document_type_id: int

    class Config:
        json_schema_extra = {
            "example": {
                "status": "Pending",
                "reference_name": "Approve Order",
                "document_type_id": 1
            }
        }

class WorkflowActionRead(BaseModel):
    data: WorkflowActionBase

# Workflow Transition Schema
class WorkflowTransitionBase(BaseModel):
    current_state: str
    next_state: str
    action: str
    allowed_roles: List[str]

    class Config:
        json_schema_extra = {
            "example": {
                "current_state": "Draft",
                "next_state": "Approved",
                "action": "Approve",
                "allowed_roles": ["Purchase Manager"]
            }
        }

class WorkflowTransitionRead(BaseModel):
    data: WorkflowTransitionBase

# Workflow Document State Schema
class WorkflowDocumentStateBase(BaseModel):
    doc_status: str
    update_field: str
    update_value: str
    only_allow_edit_for: Optional[int] = None
    message: Optional[str] = None
    next_action_email_template: Optional[str] = None
    is_optional_state: bool = False

    class Config:
        json_schema_extra = {
            "example": {
                "doc_status": "Submitted",
                "update_field": "approval_status",
                "update_value": "Approved",
                "only_allow_edit_for": 2,
                "message": "Please review the document",
                "is_optional_state": False
            }
        }

class WorkflowDocumentStateRead(BaseModel):
    data: WorkflowDocumentStateBase

# Workflow Schema
class WorkflowBase(BaseModel):
    workflow_name: str
    document_type_id: int
    is_active: bool = True
    dont_override_status: bool = False
    send_email_alert: bool = False
    workflow_state_field: str
    workflow_data: Optional[Dict[str, Any]] = None
    modified_by: Optional[str] = None
    creation: Optional[datetime] = None
    modified: Optional[datetime] = None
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
                "workflow_data": {
                    "steps": ["Draft", "Approved", "Rejected"]
                },
                "modified_by": "Administrator",
                "creation": "2023-01-01T00:00:00",
                "modified": "2023-01-02T12:00:00",
                "owner": "Administrator"
            }
        }

class WorkflowCreate(WorkflowBase):
    states: List[WorkflowStateBase] = []
    transitions: List[WorkflowTransitionBase] = []
    document_states: List[WorkflowDocumentStateBase] = []

class WorkflowRead(BaseModel):
    data: WorkflowBase
    states: List[WorkflowStateRead] = []
    transitions: List[WorkflowTransitionRead] = []
    document_states: List[WorkflowDocumentStateRead] = []

    class Config:
        json_schema_extra = {
            "example": {
                "data": {
                    "workflow_name": "Purchase Order Approval",
                    "document_type_id": 1,
                    "is_active": True,
                    "dont_override_status": False,
                    "send_email_alert": False,
                    "workflow_state_field": "status",
                    "workflow_data": {
                        "steps": ["Draft", "Approved", "Rejected"]
                    },
                    "modified_by": "Administrator",
                    "creation": "2023-01-01T00:00:00",
                    "modified": "2023-01-02T12:00:00",
                    "owner": "Administrator"
                },
                "states": [
                    {
                        "data": {
                            "state": "Draft",
                            "icon": "edit_icon",
                            "style": "primary"
                        }
                    }
                ],
                "transitions": [
                    {
                        "data": {
                            "current_state": "Draft",
                            "next_state": "Approved",
                            "action": "Approve",
                            "allowed_roles": ["Purchase Manager"]
                        }
                    }
                ],
                "document_states": [
                    {
                        "data": {
                            "doc_status": "Submitted",
                            "update_field": "approval_status",
                            "update_value": "Approved",
                            "only_allow_edit_for": 2,
                            "message": "Please review the document",
                            "is_optional_state": False
                        }
                    }
                ]
            }
        }

class WorkflowListResponse(BaseModel):
    data: List[WorkflowBase]

    class Config:
        json_schema_extra = {
            "example": {
                "data": [
                    {
                        "workflow_name": "PO Workflow",
                        "document_type_id": 1,
                        "is_active": True,
                        "doctype": "Workflow"
                    }
                ]
            }
        }
