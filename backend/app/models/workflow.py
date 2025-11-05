from pydantic import BaseModel
from typing import Optional, List, Dict
from datetime import datetime
from bson import ObjectId
from app.models.base import PyObjectId

class WorkflowRule(BaseModel):
    condition: str  # amount, department, vendor_category
    operator: str  # gt, gte, lt, lte, eq, in
    value: str
    approvers: List[str]  # user IDs

class Workflow(BaseModel):
    id: Optional[PyObjectId] = None
    tenant_id: str
    name: str
    description: Optional[str] = None
    rules: List[WorkflowRule] = []
    default_approvers: List[str] = []
    is_active: bool = True
    created_at: datetime = datetime.utcnow()
    updated_at: datetime = datetime.utcnow()

    class Config:
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class WorkflowCreate(BaseModel):
    name: str
    description: Optional[str] = None
    rules: List[Dict] = []
    default_approvers: List[str] = []

class WorkflowUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    rules: Optional[List[Dict]] = None
    default_approvers: Optional[List[str]] = None
    is_active: Optional[bool] = None

class WorkflowResponse(BaseModel):
    id: str
    tenant_id: str
    name: str
    description: Optional[str] = None
    rules: List[Dict]
    default_approvers: List[str]
    is_active: bool
    created_at: datetime
    updated_at: datetime

