from pydantic import BaseModel
from typing import Optional, List, Dict
from datetime import datetime
from bson import ObjectId
from app.models.base import PyObjectId

class ApprovalStatus:
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    ESCALATED = "escalated"

class ApprovalAction(BaseModel):
    user_id: str
    action: str  # approve, reject, escalate
    comment: Optional[str] = None
    timestamp: datetime = datetime.utcnow()

class Approval(BaseModel):
    id: Optional[PyObjectId] = None
    tenant_id: str
    invoice_id: str
    workflow_id: str
    current_approver: str
    step_number: int
    status: str = ApprovalStatus.PENDING
    actions: List[ApprovalAction] = []
    sla_deadline: Optional[datetime] = None
    created_at: datetime = datetime.utcnow()
    updated_at: datetime = datetime.utcnow()

    class Config:
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class ApprovalResponse(BaseModel):
    id: str
    tenant_id: str
    invoice_id: str
    workflow_id: str
    current_approver: str
    step_number: int
    status: str
    actions: List[Dict]
    sla_deadline: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

class ApprovalActionRequest(BaseModel):
    comment: Optional[str] = None

