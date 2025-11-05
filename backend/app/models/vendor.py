from pydantic import BaseModel
from typing import Optional, Dict
from datetime import datetime
from bson import ObjectId
from app.models.base import PyObjectId

class Vendor(BaseModel):
    id: Optional[PyObjectId] = None
    tenant_id: str
    vendor_code: str
    name: str
    sap_vendor_id: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[Dict] = None
    tax_id: Optional[str] = None
    payment_terms: Optional[str] = None
    payment_method: Optional[str] = None
    bank_details: Optional[Dict] = None
    is_active: bool = True
    created_at: datetime = datetime.utcnow()
    updated_at: datetime = datetime.utcnow()
    synced_from_sap: bool = False
    last_synced_at: Optional[datetime] = None

    class Config:
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class VendorCreate(BaseModel):
    vendor_code: str
    name: str
    sap_vendor_id: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[Dict] = None
    tax_id: Optional[str] = None
    payment_terms: Optional[str] = None
    payment_method: Optional[str] = None
    bank_details: Optional[Dict] = None

class VendorUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[Dict] = None
    tax_id: Optional[str] = None
    payment_terms: Optional[str] = None
    payment_method: Optional[str] = None
    bank_details: Optional[Dict] = None

class VendorResponse(BaseModel):
    id: str
    tenant_id: str
    vendor_code: str
    name: str
    sap_vendor_id: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[Dict] = None
    tax_id: Optional[str] = None
    payment_terms: Optional[str] = None
    payment_method: Optional[str] = None
    bank_details: Optional[Dict] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime

