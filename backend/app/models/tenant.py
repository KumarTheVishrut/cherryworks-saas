from pydantic import BaseModel
from typing import Optional, Dict
from datetime import datetime
from bson import ObjectId
from app.models.base import PyObjectId

class Tenant(BaseModel):
    id: Optional[PyObjectId] = None
    name: str
    domain: Optional[str] = None
    config: Dict = {}
    sap_config: Optional[Dict] = None
    is_active: bool = True
    created_at: datetime = datetime.utcnow()
    updated_at: datetime = datetime.utcnow()

    class Config:
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class TenantCreate(BaseModel):
    name: str
    domain: Optional[str] = None
    config: Optional[Dict] = None

class TenantUpdate(BaseModel):
    name: Optional[str] = None
    domain: Optional[str] = None
    config: Optional[Dict] = None

class SAPConfig(BaseModel):
    base_url: str
    username: str
    password: str
    client: str
    system_number: Optional[str] = None

class TenantResponse(BaseModel):
    id: str
    name: str
    domain: Optional[str] = None
    config: Dict
    sap_config: Optional[Dict] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime

