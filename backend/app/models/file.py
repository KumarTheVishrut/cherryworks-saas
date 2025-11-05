from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from bson import ObjectId
from app.models.base import PyObjectId

class File(BaseModel):
    id: Optional[PyObjectId] = None
    tenant_id: str
    filename: str
    file_type: str
    file_size: int
    storage_path: str
    s3_key: Optional[str] = None
    mime_type: Optional[str] = None
    uploaded_by: str
    created_at: datetime = datetime.utcnow()
    updated_at: datetime = datetime.utcnow()

    class Config:
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class FileResponse(BaseModel):
    id: str
    tenant_id: str
    filename: str
    file_type: str
    file_size: int
    mime_type: Optional[str] = None
    uploaded_by: str
    created_at: datetime
    updated_at: datetime

