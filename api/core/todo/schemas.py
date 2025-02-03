from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class ToDoBase(BaseModel):
    status: Optional[str] = Field(None, max_length=140, description="Current status of the ToDo")
    priority: Optional[str] = Field(None, max_length=140, description="Priority level of the ToDo")
    color: Optional[str] = Field(None, max_length=140, description="Color code for the ToDo")
    date: Optional[datetime] = Field(None, description="Due date for the ToDo")
    allocated_to_id: Optional[int] = Field(None, description="User ID to whom the ToDo is allocated")
    description: Optional[str] = Field(None, description="Detailed description of the ToDo")
    comment: Optional[str] = Field(None, description="Additional comments for the ToDo")  # Add this field
    reference_type: Optional[str] = Field(None, max_length=140, description="Type of reference document")
    reference_name: Optional[str] = Field(None, max_length=140, description="Name of the reference document")
    role_id: Optional[int] = Field(None, description="Role ID associated with the ToDo")
    assigned_by_id: Optional[int] = Field(None, description="ID of the user who assigned the ToDo")
    assigned_by_full_name: Optional[str] = Field(None, max_length=140, description="Full name of the person who assigned the ToDo")
    sender: Optional[str] = Field(None, max_length=140, description="Sender of the ToDo if applicable")
    assignment_rule_id: Optional[int] = Field(None, description="ID of the assignment rule applied")

    class Config:
        json_schema_extra = {
            "example": {
                "status": "Open",
                "priority": "High",
                "color": "Red",
                "date": "2023-10-01T12:00:00",
                "allocated_to_id": 123,
                "description": "Complete the project documentation.",
                "comment": "Initial comment",  # Example comment
                "reference_type": "Document",
                "reference_name": "Project Plan",
                "role_id": 2,
                "assigned_by_id": 45,
                "assigned_by_full_name": "Jane Doe",
                "sender": "info@example.com",
                "assignment_rule_id": 3
            }
        }

class ToDoRead(ToDoBase):
    id: int = Field(..., description="Unique identifier of the ToDo")
    created_date: datetime = Field(..., description="Timestamp when the ToDo was created")
    modified_date: Optional[datetime] = Field(None, description="Timestamp when the ToDo was last updated")
    disabled: Optional[bool] = Field(None, description="Whether the ToDo is disabled")
    allocated_to_id: Optional[int] = Field(None, description="User ID to whom the ToDo is allocated")
    idx: Optional[int] = Field(None, description="Index of the ToDo in a sequence")

    class Config:
        json_schema_extra = {
            "example": {
                "id": 1,
                "created_date": "2023-10-01T12:00:00",
                "modified_date": "2023-10-02T12:00:00",
                "disabled": False,
                "allocated_to_id": 123,
                "idx": 1,
                **ToDoBase.Config.json_schema_extra['example']
            }
        }

class ToDoUpdate(BaseModel):
    status: Optional[str] = Field(None, max_length=140, description="Update the current status of the ToDo")
    priority: Optional[str] = Field(None, max_length=140, description="Update the priority level of the ToDo")
    color: Optional[str] = Field(None, max_length=140, description="Update the color code for the ToDo")
    date: Optional[datetime] = Field(None, description="Update the due date for the ToDo")
    description: Optional[str] = Field(None, description="Update the detailed description of the ToDo")
    comment: Optional[str] = Field(None, description="Update the detailed description of the ToDo")
    reference_type: Optional[str] = Field(None, max_length=140, description="Update the type of reference document")
    reference_name: Optional[str] = Field(None, max_length=140, description="Update the name of the reference document")
    sender: Optional[str] = Field(None, max_length=140, description="Update the sender of the ToDo if applicable")




class PaginatedToDosResponse(BaseModel):
    todos: List[ToDoRead]
    total: int = Field(..., description="Total number of ToDo items")
    limit: int = Field(..., description="Number of ToDo items per page")
    offset: int = Field(..., description="Offset for pagination")

    class Config:
        json_schema_extra = {
            "example": {
                "todos": [ToDoRead.Config.json_schema_extra['example']],
                "total": 100,
                "limit": 10,
                "offset": 0
            }
        }
