from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime
from bson import ObjectId
from app.models.base import PyObjectId

class User(BaseModel):
    id: Optional[PyObjectId] = None
    tenant_id: str
    email: EmailStr
    password_hash: Optional[str] = None
    role: str
    permissions: List[str] = []
    sap_username: Optional[str] = None
    is_active: bool = True
    created_at: datetime = datetime.utcnow()
    updated_at: datetime = datetime.utcnow()

    def __init__(self, **data):
        # Handle MongoDB _id field
        if "_id" in data:
            if "id" not in data:
                data["id"] = data["_id"]
        elif "id" in data and "_id" not in data:
            # If id is provided but _id is not, set _id for compatibility
            data["_id"] = data["id"]
        
        super().__init__(**data)
        
        # Ensure id is set after initialization if it's still None
        if self.id is None:
            if "_id" in data:
                object.__setattr__(self, "id", data["_id"])
            elif hasattr(self, "_id") and self._id:
                object.__setattr__(self, "id", self._id)

    class Config:
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    role: str
    permissions: Optional[List[str]] = None
    sap_username: Optional[str] = None
    organization_name: Optional[str] = None

class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    role: Optional[str] = None
    permissions: Optional[List[str]] = None
    sap_username: Optional[str] = None

class UserResponse(BaseModel):
    id: str
    tenant_id: str
    email: str
    role: str
    permissions: List[str]
    sap_username: Optional[str] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime

