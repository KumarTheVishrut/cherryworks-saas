from fastapi import APIRouter, Depends, HTTPException, status
from app.core.database import mongodb
from app.core.dependencies import get_current_user, get_tenant_id
from app.models.user import User
from datetime import datetime
from bson import ObjectId

router = APIRouter()

@router.post("/sync-vendors")
async def sync_vendors_from_sap(
    tenant_id: str = Depends(get_tenant_id),
    current_user: User = Depends(get_current_user)
):
    """Sync vendors from SAP"""
    # Get tenant SAP config
    tenant = await mongodb.database.tenants.find_one({"_id": ObjectId(tenant_id)})
    if not tenant or not tenant.get("sap_config"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="SAP configuration not found for tenant"
        )
    
    # This would call SAP API to fetch vendors
    # For now, return placeholder
    return {
        "message": "Vendor sync initiated",
        "status": "processing",
        "synced_count": 0
    }

@router.post("/sync-gl-accounts")
async def sync_gl_accounts(
    tenant_id: str = Depends(get_tenant_id),
    current_user: User = Depends(get_current_user)
):
    """Sync GL accounts from SAP"""
    tenant = await mongodb.database.tenants.find_one({"_id": ObjectId(tenant_id)})
    if not tenant or not tenant.get("sap_config"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="SAP configuration not found for tenant"
        )
    
    return {
        "message": "GL accounts sync initiated",
        "status": "processing",
        "synced_count": 0
    }

@router.post("/sync-cost-centers")
async def sync_cost_centers(
    tenant_id: str = Depends(get_tenant_id),
    current_user: User = Depends(get_current_user)
):
    """Sync cost centers from SAP"""
    tenant = await mongodb.database.tenants.find_one({"_id": ObjectId(tenant_id)})
    if not tenant or not tenant.get("sap_config"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="SAP configuration not found for tenant"
        )
    
    return {
        "message": "Cost centers sync initiated",
        "status": "processing",
        "synced_count": 0
    }

@router.post("/post-invoice")
async def post_invoice_to_sap(
    invoice_id: str,
    tenant_id: str = Depends(get_tenant_id),
    current_user: User = Depends(get_current_user)
):
    """Post invoice to SAP (FB60 equivalent)"""
    invoice = await mongodb.database.invoices.find_one({
        "_id": ObjectId(invoice_id),
        "tenant_id": tenant_id,
        "status": "approved"
    })
    
    if not invoice:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found or not approved"
        )
    
    tenant = await mongodb.database.tenants.find_one({"_id": ObjectId(tenant_id)})
    if not tenant or not tenant.get("sap_config"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="SAP configuration not found"
        )
    
    # This would call SAP API to post invoice
    # For now, simulate posting
    sap_doc_number = f"SAP-{invoice_id[:8]}"
    
    await mongodb.database.invoices.update_one(
        {"_id": ObjectId(invoice_id)},
        {"$set": {
            "sap_document_number": sap_doc_number,
            "status": "posted",
            "updated_at": datetime.utcnow()
        }}
    )
    
    return {
        "message": "Invoice posted to SAP",
        "invoice_id": invoice_id,
        "sap_document_number": sap_doc_number
    }

@router.get("/invoice-status/{sap_doc_number}")
async def get_invoice_status(
    sap_doc_number: str,
    tenant_id: str = Depends(get_tenant_id)
):
    """Get invoice status from SAP"""
    invoice = await mongodb.database.invoices.find_one({
        "sap_document_number": sap_doc_number,
        "tenant_id": tenant_id
    })
    
    if not invoice:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found"
        )
    
    return {
        "sap_document_number": sap_doc_number,
        "invoice_id": str(invoice["_id"]),
        "status": invoice["status"],
        "amount": float(invoice["amount"])
    }

@router.post("/post-payment")
async def post_payment_to_sap(
    payment_id: str,
    tenant_id: str = Depends(get_tenant_id),
    current_user: User = Depends(get_current_user)
):
    """Post payment to SAP (F110 equivalent)"""
    payment = await mongodb.database.payments.find_one({
        "_id": ObjectId(payment_id),
        "tenant_id": tenant_id,
        "status": "approved"
    })
    
    if not payment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment not found or not approved"
        )
    
    tenant = await mongodb.database.tenants.find_one({"_id": ObjectId(tenant_id)})
    if not tenant or not tenant.get("sap_config"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="SAP configuration not found"
        )
    
    # This would call SAP API to post payment
    sap_payment_doc = f"PAY-{payment_id[:8]}"
    
    await mongodb.database.payments.update_one(
        {"_id": ObjectId(payment_id)},
        {"$set": {
            "sap_payment_doc": sap_payment_doc,
            "status": "processing",
            "updated_at": datetime.utcnow()
        }}
    )
    
    return {
        "message": "Payment posted to SAP",
        "payment_id": payment_id,
        "sap_payment_doc": sap_payment_doc
    }

@router.get("/payment-status/{payment_doc_number}")
async def get_payment_status(
    payment_doc_number: str,
    tenant_id: str = Depends(get_tenant_id)
):
    """Get payment status from SAP"""
    payment = await mongodb.database.payments.find_one({
        "sap_payment_doc": payment_doc_number,
        "tenant_id": tenant_id
    })
    
    if not payment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment not found"
        )
    
    return {
        "sap_payment_doc": payment_doc_number,
        "payment_id": str(payment["_id"]),
        "status": payment["status"],
        "amount": float(payment["amount"])
    }

