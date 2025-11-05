from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from bson import ObjectId
from app.core.database import mongodb
from app.core.dependencies import get_current_user
from app.models.user import User
from app.models.tenant import Tenant, TenantCreate, TenantUpdate, TenantResponse, SAPConfig
from datetime import datetime

router = APIRouter()

@router.post("", response_model=TenantResponse)
async def create_tenant(tenant_data: TenantCreate, current_user: User = Depends(get_current_user)):
    """Create a new tenant"""
    # Check permissions (admin only)
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can create tenants"
        )
    
    tenant_dict = {
        "name": tenant_data.name,
        "domain": tenant_data.domain,
        "config": tenant_data.config or {},
        "sap_config": None,
        "is_active": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    result = await mongodb.database.tenants.insert_one(tenant_dict)
    tenant_dict["_id"] = result.inserted_id
    
    return TenantResponse(
        id=str(tenant_dict["_id"]),
        name=tenant_dict["name"],
        domain=tenant_dict.get("domain"),
        config=tenant_dict["config"],
        sap_config=tenant_dict.get("sap_config"),
        is_active=tenant_dict["is_active"],
        created_at=tenant_dict["created_at"],
        updated_at=tenant_dict["updated_at"]
    )

@router.get("/{tenant_id}", response_model=TenantResponse)
async def get_tenant(tenant_id: str, current_user: User = Depends(get_current_user)):
    """Get tenant information"""
    # Users can only access their own tenant
    if current_user.tenant_id != tenant_id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    tenant = await mongodb.database.tenants.find_one({"_id": ObjectId(tenant_id)})
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found"
        )
    
    return TenantResponse(
        id=str(tenant["_id"]),
        name=tenant["name"],
        domain=tenant.get("domain"),
        config=tenant["config"],
        sap_config=tenant.get("sap_config"),
        is_active=tenant["is_active"],
        created_at=tenant["created_at"],
        updated_at=tenant["updated_at"]
    )

@router.put("/{tenant_id}", response_model=TenantResponse)
async def update_tenant(
    tenant_id: str,
    tenant_update: TenantUpdate,
    current_user: User = Depends(get_current_user)
):
    """Update tenant information"""
    if current_user.tenant_id != tenant_id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    update_data = tenant_update.model_dump(exclude_unset=True)
    update_data["updated_at"] = datetime.utcnow()
    
    result = await mongodb.database.tenants.update_one(
        {"_id": ObjectId(tenant_id)},
        {"$set": update_data}
    )
    
    if result.matched_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found"
        )
    
    updated_tenant = await mongodb.database.tenants.find_one({"_id": ObjectId(tenant_id)})
    return TenantResponse(
        id=str(updated_tenant["_id"]),
        name=updated_tenant["name"],
        domain=updated_tenant.get("domain"),
        config=updated_tenant["config"],
        sap_config=updated_tenant.get("sap_config"),
        is_active=updated_tenant["is_active"],
        created_at=updated_tenant["created_at"],
        updated_at=updated_tenant["updated_at"]
    )

@router.get("/{tenant_id}/config")
async def get_tenant_config(tenant_id: str, current_user: User = Depends(get_current_user)):
    """Get tenant configuration"""
    if current_user.tenant_id != tenant_id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    tenant = await mongodb.database.tenants.find_one({"_id": ObjectId(tenant_id)})
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found"
        )
    
    return {
        "tenant_id": str(tenant["_id"]),
        "config": tenant["config"]
    }

@router.post("/{tenant_id}/sap-config")
async def set_sap_config(
    tenant_id: str,
    sap_config: SAPConfig,
    current_user: User = Depends(get_current_user)
):
    """Set SAP configuration for tenant"""
    if current_user.tenant_id != tenant_id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    sap_config_dict = sap_config.model_dump()
    # Optionally encrypt password before storing
    result = await mongodb.database.tenants.update_one(
        {"_id": ObjectId(tenant_id)},
        {"$set": {"sap_config": sap_config_dict, "updated_at": datetime.utcnow()}}
    )
    
    if result.matched_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found"
        )
    
    return {"message": "SAP configuration updated successfully"}

