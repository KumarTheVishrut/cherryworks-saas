from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from decimal import Decimal
from bson import ObjectId
from app.models.base import PyObjectId

class PaymentStatus:
    PENDING = "pending"
    APPROVED = "approved"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class PaymentMethod:
    WIRE = "wire"
    ACH = "ach"
    CHECK = "check"

class Payment(BaseModel):
    id: Optional[PyObjectId] = None
    tenant_id: str
    payment_run_id: str
    invoice_id: str
    vendor_id: str
    amount: Decimal
    payment_method: str
    payment_date: datetime
    status: str = PaymentStatus.PENDING
    sap_payment_doc: Optional[str] = None
    bank_reference: Optional[str] = None
    transaction_id: Optional[str] = None
    created_at: datetime = datetime.utcnow()
    updated_at: datetime = datetime.utcnow()

    class Config:
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str, Decimal: float}

class PaymentProposal(BaseModel):
    id: Optional[PyObjectId] = None
    tenant_id: str
    payment_run_id: str
    invoice_ids: List[str]
    total_amount: Decimal
    payment_method: str
    payment_date: datetime
    status: str = PaymentStatus.PENDING
    created_by: str
    created_at: datetime = datetime.utcnow()
    updated_at: datetime = datetime.utcnow()

    class Config:
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str, Decimal: float}

class PaymentProposalCreate(BaseModel):
    invoice_ids: List[str]
    payment_method: str
    payment_date: datetime

class PaymentResponse(BaseModel):
    id: str
    tenant_id: str
    payment_run_id: str
    invoice_id: str
    vendor_id: str
    amount: float
    payment_method: str
    payment_date: datetime
    status: str
    sap_payment_doc: Optional[str] = None
    bank_reference: Optional[str] = None
    transaction_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime

