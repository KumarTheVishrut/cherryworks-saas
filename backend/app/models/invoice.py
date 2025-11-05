from pydantic import BaseModel
from typing import Optional, Dict, List
from datetime import datetime
from decimal import Decimal
from bson import ObjectId
from app.models.base import PyObjectId

class InvoiceStatus:
    EXTRACTED = "extracted"
    VALIDATED = "validated"
    PENDING_APPROVAL = "pending_approval"
    APPROVED = "approved"
    REJECTED = "rejected"
    POSTED = "posted"
    PAID = "paid"

class ExtractedData(BaseModel):
    invoice_number: Optional[str] = None
    vendor_name: Optional[str] = None
    invoice_date: Optional[datetime] = None
    due_date: Optional[datetime] = None
    total_amount: Optional[Decimal] = None
    tax_amount: Optional[Decimal] = None
    line_items: Optional[List[Dict]] = None
    currency: Optional[str] = "USD"

class ApprovalWorkflow(BaseModel):
    workflow_id: Optional[str] = None
    current_step: int = 0
    approvers: List[Dict] = []
    status: str = "pending"
    submitted_at: Optional[datetime] = None

class Invoice(BaseModel):
    id: Optional[PyObjectId] = None
    tenant_id: str
    invoice_number: str
    vendor_id: str
    amount: Decimal
    invoice_date: datetime
    due_date: Optional[datetime] = None
    status: str = InvoiceStatus.EXTRACTED
    extracted_data: Optional[ExtractedData] = None
    file_id: Optional[str] = None
    sap_document_number: Optional[str] = None
    approval_workflow: Optional[ApprovalWorkflow] = None
    po_number: Optional[str] = None
    tax_amount: Optional[Decimal] = None
    currency: str = "USD"
    notes: Optional[str] = None
    created_by: Optional[str] = None
    created_at: datetime = datetime.utcnow()
    updated_at: datetime = datetime.utcnow()

    class Config:
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str, Decimal: float}

class InvoiceCreate(BaseModel):
    invoice_number: str
    vendor_id: str
    amount: Decimal
    invoice_date: datetime
    due_date: Optional[datetime] = None
    po_number: Optional[str] = None
    currency: str = "USD"

class InvoiceUpdate(BaseModel):
    invoice_number: Optional[str] = None
    vendor_id: Optional[str] = None
    amount: Optional[Decimal] = None
    invoice_date: Optional[datetime] = None
    due_date: Optional[datetime] = None
    status: Optional[str] = None
    po_number: Optional[str] = None
    currency: Optional[str] = None
    notes: Optional[str] = None

class InvoiceResponse(BaseModel):
    id: str
    tenant_id: str
    invoice_number: str
    vendor_id: str
    amount: float
    invoice_date: datetime
    due_date: Optional[datetime] = None
    status: str
    extracted_data: Optional[Dict] = None
    file_id: Optional[str] = None
    sap_document_number: Optional[str] = None
    approval_workflow: Optional[Dict] = None
    po_number: Optional[str] = None
    tax_amount: Optional[float] = None
    currency: str
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime

