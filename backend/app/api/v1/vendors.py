from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from bson import ObjectId
from app.core.database import mongodb
from app.core.dependencies import get_current_user, get_tenant_id
from app.models.user import User
from app.models.vendor import Vendor, VendorCreate, VendorUpdate, VendorResponse
from datetime import datetime

router = APIRouter()

@router.get("", response_model=List[VendorResponse])
async def get_vendors(
    skip: int = 0,
    limit: int = 100,
    tenant_id: str = Depends(get_tenant_id)
):
    """Get all vendors for tenant"""
    cursor = mongodb.database.vendors.find({"tenant_id": tenant_id}).skip(skip).limit(limit)
    vendors = await cursor.to_list(length=limit)
    
    return [
        VendorResponse(
            id=str(v["_id"]),
            tenant_id=v["tenant_id"],
            vendor_code=v["vendor_code"],
            name=v["name"],
            sap_vendor_id=v.get("sap_vendor_id"),
            email=v.get("email"),
            phone=v.get("phone"),
            address=v.get("address"),
            tax_id=v.get("tax_id"),
            payment_terms=v.get("payment_terms"),
            payment_method=v.get("payment_method"),
            bank_details=v.get("bank_details"),
            is_active=v["is_active"],
            created_at=v["created_at"],
            updated_at=v["updated_at"]
        )
        for v in vendors
    ]

@router.post("", response_model=VendorResponse)
async def create_vendor(
    vendor_data: VendorCreate,
    tenant_id: str = Depends(get_tenant_id)
):
    """Create a new vendor"""
    # Check if vendor code already exists
    existing = await mongodb.database.vendors.find_one({
        "tenant_id": tenant_id,
        "vendor_code": vendor_data.vendor_code
    })
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Vendor with this code already exists"
        )
    
    vendor_dict = vendor_data.model_dump()
    vendor_dict["tenant_id"] = tenant_id
    vendor_dict["is_active"] = True
    vendor_dict["synced_from_sap"] = False
    vendor_dict["created_at"] = datetime.utcnow()
    vendor_dict["updated_at"] = datetime.utcnow()
    
    result = await mongodb.database.vendors.insert_one(vendor_dict)
    vendor_dict["_id"] = result.inserted_id
    
    return VendorResponse(
        id=str(vendor_dict["_id"]),
        tenant_id=vendor_dict["tenant_id"],
        vendor_code=vendor_dict["vendor_code"],
        name=vendor_dict["name"],
        sap_vendor_id=vendor_dict.get("sap_vendor_id"),
        email=vendor_dict.get("email"),
        phone=vendor_dict.get("phone"),
        address=vendor_dict.get("address"),
        tax_id=vendor_dict.get("tax_id"),
        payment_terms=vendor_dict.get("payment_terms"),
        payment_method=vendor_dict.get("payment_method"),
        bank_details=vendor_dict.get("bank_details"),
        is_active=vendor_dict["is_active"],
        created_at=vendor_dict["created_at"],
        updated_at=vendor_dict["updated_at"]
    )

@router.get("/{vendor_id}", response_model=VendorResponse)
async def get_vendor(
    vendor_id: str,
    tenant_id: str = Depends(get_tenant_id)
):
    """Get vendor by ID"""
    vendor = await mongodb.database.vendors.find_one({
        "_id": ObjectId(vendor_id),
        "tenant_id": tenant_id
    })
    if not vendor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vendor not found"
        )
    
    return VendorResponse(
        id=str(vendor["_id"]),
        tenant_id=vendor["tenant_id"],
        vendor_code=vendor["vendor_code"],
        name=vendor["name"],
        sap_vendor_id=vendor.get("sap_vendor_id"),
        email=vendor.get("email"),
        phone=vendor.get("phone"),
        address=vendor.get("address"),
        tax_id=vendor.get("tax_id"),
        payment_terms=vendor.get("payment_terms"),
        payment_method=vendor.get("payment_method"),
        bank_details=vendor.get("bank_details"),
        is_active=vendor["is_active"],
        created_at=vendor["created_at"],
        updated_at=vendor["updated_at"]
    )

@router.put("/{vendor_id}", response_model=VendorResponse)
async def update_vendor(
    vendor_id: str,
    vendor_update: VendorUpdate,
    tenant_id: str = Depends(get_tenant_id)
):
    """Update vendor"""
    update_data = vendor_update.model_dump(exclude_unset=True)
    update_data["updated_at"] = datetime.utcnow()
    
    result = await mongodb.database.vendors.update_one(
        {"_id": ObjectId(vendor_id), "tenant_id": tenant_id},
        {"$set": update_data}
    )
    
    if result.matched_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vendor not found"
        )
    
    updated_vendor = await mongodb.database.vendors.find_one({"_id": ObjectId(vendor_id)})
    return VendorResponse(
        id=str(updated_vendor["_id"]),
        tenant_id=updated_vendor["tenant_id"],
        vendor_code=updated_vendor["vendor_code"],
        name=updated_vendor["name"],
        sap_vendor_id=updated_vendor.get("sap_vendor_id"),
        email=updated_vendor.get("email"),
        phone=updated_vendor.get("phone"),
        address=updated_vendor.get("address"),
        tax_id=updated_vendor.get("tax_id"),
        payment_terms=updated_vendor.get("payment_terms"),
        payment_method=updated_vendor.get("payment_method"),
        bank_details=updated_vendor.get("bank_details"),
        is_active=updated_vendor["is_active"],
        created_at=updated_vendor["created_at"],
        updated_at=updated_vendor["updated_at"]
    )

@router.delete("/{vendor_id}")
async def delete_vendor(
    vendor_id: str,
    tenant_id: str = Depends(get_tenant_id)
):
    """Delete vendor (soft delete)"""
    result = await mongodb.database.vendors.update_one(
        {"_id": ObjectId(vendor_id), "tenant_id": tenant_id},
        {"$set": {"is_active": False, "updated_at": datetime.utcnow()}}
    )
    
    if result.matched_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vendor not found"
        )
    
    return {"message": "Vendor deleted successfully"}

@router.post("/sync-sap")
async def sync_vendors_from_sap(
    tenant_id: str = Depends(get_tenant_id),
    current_user: User = Depends(get_current_user)
):
    """Sync vendors from SAP"""
    # This would integrate with SAP API to fetch vendors
    # For now, return a placeholder response
    return {
        "message": "Vendor sync initiated",
        "status": "processing",
        "synced_count": 0
    }

@router.get("/{vendor_id}/invoices")
async def get_vendor_invoices(
    vendor_id: str,
    skip: int = 0,
    limit: int = 100,
    tenant_id: str = Depends(get_tenant_id)
):
    """Get all invoices for a vendor"""
    cursor = mongodb.database.invoices.find({
        "tenant_id": tenant_id,
        "vendor_id": vendor_id
    }).skip(skip).limit(limit)
    
    invoices = await cursor.to_list(length=limit)
    return [{"id": str(inv["_id"]), **inv} for inv in invoices]

