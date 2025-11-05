from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from bson import ObjectId
from app.core.database import mongodb
from app.core.dependencies import get_current_user, get_tenant_id
from app.models.user import User, UserCreate, UserUpdate, UserResponse
from app.core.security import get_password_hash
from datetime import datetime

router = APIRouter()

@router.post("/register", response_model=UserResponse)
async def register_user(user_data: UserCreate, current_user: User = Depends(get_current_user)):
    """Register a new user (requires authentication)"""
    # Check if user already exists
    existing_user = await mongodb.database.users.find_one({"email": user_data.email, "tenant_id": current_user.tenant_id})
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists"
        )
    
    # Create new user
    user_dict = {
        "tenant_id": current_user.tenant_id,
        "email": user_data.email,
        "password_hash": get_password_hash(user_data.password),
        "role": user_data.role,
        "permissions": user_data.permissions or [],
        "sap_username": user_data.sap_username,
        "is_active": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    result = await mongodb.database.users.insert_one(user_dict)
    user_id = str(result.inserted_id)
    
    return UserResponse(
        id=user_id,
        tenant_id=user_dict["tenant_id"],
        email=user_dict["email"],
        role=user_dict["role"],
        permissions=user_dict["permissions"],
        sap_username=user_dict.get("sap_username"),
        is_active=user_dict["is_active"],
        created_at=user_dict["created_at"],
        updated_at=user_dict["updated_at"]
    )

@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current user information"""
    return UserResponse(
        id=str(current_user.id),
        tenant_id=current_user.tenant_id,
        email=current_user.email,
        role=current_user.role,
        permissions=current_user.permissions,
        sap_username=current_user.sap_username,
        is_active=current_user.is_active,
        created_at=current_user.created_at,
        updated_at=current_user.updated_at
    )

@router.put("/profile", response_model=UserResponse)
async def update_user_profile(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_user)
):
    """Update current user profile"""
    update_data = user_update.model_dump(exclude_unset=True)
    update_data["updated_at"] = datetime.utcnow()
    
    user_id = current_user.id if isinstance(current_user.id, ObjectId) else ObjectId(current_user.id)
    await mongodb.database.users.update_one(
        {"_id": user_id},
        {"$set": update_data}
    )
    
    updated_user = await mongodb.database.users.find_one({"_id": user_id})
    return UserResponse(
        id=str(updated_user["_id"]),
        tenant_id=updated_user["tenant_id"],
        email=updated_user["email"],
        role=updated_user["role"],
        permissions=updated_user["permissions"],
        sap_username=updated_user.get("sap_username"),
        is_active=updated_user["is_active"],
        created_at=updated_user["created_at"],
        updated_at=updated_user["updated_at"]
    )

@router.get("/permissions")
async def get_user_permissions(current_user: User = Depends(get_current_user)):
    """Get current user permissions"""
    return {
        "user_id": str(current_user.id),
        "role": current_user.role,
        "permissions": current_user.permissions
    }

