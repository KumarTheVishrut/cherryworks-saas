from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File as FastAPIFile
from fastapi.responses import StreamingResponse
from app.core.database import mongodb
from app.core.dependencies import get_current_user, get_tenant_id
from app.models.file import File, FileResponse
from app.models.user import User
from datetime import datetime
from bson import ObjectId
import io

router = APIRouter()

@router.post("/upload", response_model=FileResponse)
async def upload_file(
    file: UploadFile = FastAPIFile(...),
    tenant_id: str = Depends(get_tenant_id),
    current_user: User = Depends(get_current_user)
):
    """Upload a file"""
    # Read file content
    contents = await file.read()
    file_size = len(contents)
    
    # In production, upload to S3 or similar storage
    # For now, store metadata in database
    file_dict = {
        "tenant_id": tenant_id,
        "filename": file.filename,
        "file_type": file.filename.split(".")[-1] if "." in file.filename else "unknown",
        "file_size": file_size,
        "storage_path": f"/storage/{tenant_id}/{file.filename}",
        "mime_type": file.content_type,
        "uploaded_by": str(current_user.id),
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    result = await mongodb.database.files.insert_one(file_dict)
    file_dict["_id"] = result.inserted_id
    
    return FileResponse(
        id=str(file_dict["_id"]),
        tenant_id=file_dict["tenant_id"],
        filename=file_dict["filename"],
        file_type=file_dict["file_type"],
        file_size=file_dict["file_size"],
        mime_type=file_dict.get("mime_type"),
        uploaded_by=file_dict["uploaded_by"],
        created_at=file_dict["created_at"],
        updated_at=file_dict["updated_at"]
    )

@router.get("/{file_id}", response_model=FileResponse)
async def get_file_info(
    file_id: str,
    tenant_id: str = Depends(get_tenant_id)
):
    """Get file information"""
    file = await mongodb.database.files.find_one({
        "_id": ObjectId(file_id),
        "tenant_id": tenant_id
    })
    
    if not file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    
    return FileResponse(
        id=str(file["_id"]),
        tenant_id=file["tenant_id"],
        filename=file["filename"],
        file_type=file["file_type"],
        file_size=file["file_size"],
        mime_type=file.get("mime_type"),
        uploaded_by=file["uploaded_by"],
        created_at=file["created_at"],
        updated_at=file["updated_at"]
    )

@router.delete("/{file_id}")
async def delete_file(
    file_id: str,
    tenant_id: str = Depends(get_tenant_id)
):
    """Delete a file"""
    result = await mongodb.database.files.delete_one({
        "_id": ObjectId(file_id),
        "tenant_id": tenant_id
    })
    
    if result.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    
    return {"message": "File deleted successfully"}

@router.get("/{file_id}/download")
async def download_file(
    file_id: str,
    tenant_id: str = Depends(get_tenant_id)
):
    """Download a file"""
    file = await mongodb.database.files.find_one({
        "_id": ObjectId(file_id),
        "tenant_id": tenant_id
    })
    
    if not file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    
    # In production, fetch from S3 or storage
    # For now, return placeholder
    return {
        "message": "File download",
        "file_id": file_id,
        "filename": file["filename"],
        "download_url": file.get("storage_path")
    }

@router.post("/{file_id}/ocr")
async def process_ocr(
    file_id: str,
    tenant_id: str = Depends(get_tenant_id)
):
    """Process OCR on file"""
    file = await mongodb.database.files.find_one({
        "_id": ObjectId(file_id),
        "tenant_id": tenant_id
    })
    
    if not file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    
    # This would trigger OCR processing
    # For now, return placeholder
    return {
        "message": "OCR processing started",
        "file_id": file_id,
        "status": "processing"
    }

