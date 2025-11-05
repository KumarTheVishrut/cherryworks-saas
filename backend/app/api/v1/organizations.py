from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Optional
from bson import ObjectId
from app.core.database import mongodb
from app.core.dependencies import get_current_user, get_tenant_id
from app.models.user import User, UserResponse
from app.models.tenant import Tenant, TenantResponse
from pydantic import BaseModel, EmailStr
from datetime import datetime

router = APIRouter()

class AddMemberRequest(BaseModel):
    email: EmailStr
    role: str = "user"

@router.get("/me", response_model=TenantResponse)
async def get_my_organization(
    current_user: User = Depends(get_current_user),
    tenant_id: str = Depends(get_tenant_id)
):
    """Get current user's organization"""
    tenant = await mongodb.database.tenants.find_one({"_id": ObjectId(tenant_id)})
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found"
        )
    
    return TenantResponse(
        id=str(tenant["_id"]),
        name=tenant["name"],
        domain=tenant.get("domain"),
        config=tenant.get("config", {}),
        sap_config=tenant.get("sap_config"),
        is_active=tenant.get("is_active", True),
        created_at=tenant["created_at"],
        updated_at=tenant["updated_at"]
    )

@router.get("/members", response_model=List[UserResponse])
async def get_organization_members(
    current_user: User = Depends(get_current_user),
    tenant_id: str = Depends(get_tenant_id)
):
    """Get all members of the current user's organization"""
    # Only admins can view members
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can view organization members"
        )
    
    cursor = mongodb.database.users.find({"tenant_id": tenant_id})
    users = await cursor.to_list(length=1000)
    
    return [
        UserResponse(
            id=str(user["_id"]),
            tenant_id=user["tenant_id"],
            email=user["email"],
            role=user["role"],
            permissions=user.get("permissions", []),
            sap_username=user.get("sap_username"),
            is_active=user.get("is_active", True),
            created_at=user["created_at"],
            updated_at=user["updated_at"]
        )
        for user in users
    ]

@router.post("/members")
async def add_organization_member(
    member_data: AddMemberRequest,
    current_user: User = Depends(get_current_user),
    tenant_id: str = Depends(get_tenant_id)
):
    """Add a member to the organization by email"""
    # Only admins can add members
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can add organization members"
        )
    
    # Check if user already exists
    existing_user = await mongodb.database.users.find_one({"email": member_data.email})
    
    if existing_user:
        # User exists - check if they're already in this organization
        if existing_user.get("tenant_id") == tenant_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User is already a member of this organization"
            )
        # User exists but in different organization - update their tenant_id
        await mongodb.database.users.update_one(
            {"_id": existing_user["_id"]},
            {
                "$set": {
                    "tenant_id": tenant_id,
                    "role": member_data.role,
                    "updated_at": datetime.utcnow()
                }
            }
        )
        updated_user = await mongodb.database.users.find_one({"_id": existing_user["_id"]})
        return UserResponse(
            id=str(updated_user["_id"]),
            tenant_id=updated_user["tenant_id"],
            email=updated_user["email"],
            role=updated_user["role"],
            permissions=updated_user.get("permissions", []),
            sap_username=updated_user.get("sap_username"),
            is_active=updated_user.get("is_active", True),
            created_at=updated_user["created_at"],
            updated_at=updated_user["updated_at"]
        )
    else:
        # User doesn't exist - create an invitation instead of a user account
        # Check if invitation already exists
        existing_invitation = await mongodb.database.invitations.find_one({
            "email": member_data.email,
            "tenant_id": tenant_id
        })
        
        if existing_invitation:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invitation already sent to this email"
            )
        
        # Create invitation record
        invitation_dict = {
            "email": member_data.email,
            "tenant_id": tenant_id,
            "role": member_data.role,
            "invited_by": str(current_user.id),
            "status": "pending",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        result = await mongodb.database.invitations.insert_one(invitation_dict)
        
        # In production, send invitation email with registration link
        # For now, return success message
        
        return {
            "message": f"Invitation sent to {member_data.email}. User must complete registration to join the organization.",
            "email": member_data.email,
            "status": "invited"
        }

@router.delete("/members/{member_id}")
async def remove_organization_member(
    member_id: str,
    current_user: User = Depends(get_current_user),
    tenant_id: str = Depends(get_tenant_id)
):
    """Remove a member from the organization"""
    # Only admins can remove members
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can remove organization members"
        )
    
    # Prevent removing yourself
    if str(current_user.id) == member_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot remove yourself from the organization"
        )
    
    # Check if member exists and belongs to this organization
    member = await mongodb.database.users.find_one({
        "_id": ObjectId(member_id),
        "tenant_id": tenant_id
    })
    
    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Member not found in this organization"
        )
    
    # Remove member (deactivate or delete)
    await mongodb.database.users.update_one(
        {"_id": ObjectId(member_id)},
        {
            "$set": {
                "is_active": False,
                "updated_at": datetime.utcnow()
            }
        }
    )
    
    return {"message": "Member removed from organization"}

