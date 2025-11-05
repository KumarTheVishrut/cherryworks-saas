from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from typing import List, Optional
from bson import ObjectId
from app.core.database import mongodb
from app.core.dependencies import get_current_user, get_tenant_id
from app.models.invoice import Invoice, InvoiceCreate, InvoiceUpdate, InvoiceResponse, InvoiceStatus
from app.models.user import User
from datetime import datetime
from decimal import Decimal

router = APIRouter()

@router.get("", response_model=List[InvoiceResponse])
async def get_invoices(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    tenant_id: str = Depends(get_tenant_id)
):
    """Get all invoices"""
    query = {"tenant_id": tenant_id}
    if status:
        query["status"] = status
    
    cursor = mongodb.database.invoices.find(query).skip(skip).limit(limit).sort("created_at", -1)
    invoices = await cursor.to_list(length=limit)
    
    return [
        InvoiceResponse(
            id=str(inv["_id"]),
            tenant_id=inv["tenant_id"],
            invoice_number=inv["invoice_number"],
            vendor_id=inv["vendor_id"],
            amount=float(inv["amount"]),
            invoice_date=inv["invoice_date"],
            due_date=inv.get("due_date"),
            status=inv["status"],
            extracted_data=inv.get("extracted_data"),
            file_id=inv.get("file_id"),
            sap_document_number=inv.get("sap_document_number"),
            approval_workflow=inv.get("approval_workflow"),
            po_number=inv.get("po_number"),
            tax_amount=float(inv["tax_amount"]) if inv.get("tax_amount") else None,
            currency=inv.get("currency", "USD"),
            notes=inv.get("notes"),
            created_at=inv["created_at"],
            updated_at=inv["updated_at"]
        )
        for inv in invoices
    ]

@router.post("/upload")
async def upload_invoice(
    file: UploadFile = File(...),
    vendor_id: Optional[str] = None,
    tenant_id: str = Depends(get_tenant_id),
    current_user: User = Depends(get_current_user)
):
    """Upload invoice file for processing"""
    try:
        # Save file and trigger OCR processing
        # For now, return a placeholder
        file_id = str(ObjectId())
        
        # Get user ID - handle both ObjectId and string
        user_id = None
        if current_user.id:
            if isinstance(current_user.id, ObjectId):
                user_id = str(current_user.id)
            else:
                user_id = str(current_user.id)
        elif hasattr(current_user, '_id') and current_user._id:
            user_id = str(current_user._id)
        
        if not user_id:
            # Fallback: get user from database using email
            user_doc = await mongodb.database.users.find_one({"email": current_user.email})
            if user_doc and "_id" in user_doc:
                user_id = str(user_doc["_id"])
        
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User ID not found"
            )
        
        # Create invoice record
        # Convert Decimal to float for MongoDB storage
        invoice_dict = {
            "tenant_id": tenant_id,
            "invoice_number": f"INV-{file_id[:8]}",
            "vendor_id": vendor_id or "",
            "amount": float(Decimal("0.00")),
            "invoice_date": datetime.utcnow(),
            "status": InvoiceStatus.EXTRACTED,
            "file_id": file_id,
            "currency": "USD",  # Default currency
            "created_by": user_id,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        result = await mongodb.database.invoices.insert_one(invoice_dict)
        
        return {
            "invoice_id": str(result.inserted_id),
            "file_id": file_id,
            "message": "Invoice uploaded and processing started"
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error uploading invoice: {str(e)}"
        )

@router.get("/{invoice_id}", response_model=InvoiceResponse)
async def get_invoice(
    invoice_id: str,
    tenant_id: str = Depends(get_tenant_id)
):
    """Get invoice by ID"""
    invoice = await mongodb.database.invoices.find_one({
        "_id": ObjectId(invoice_id),
        "tenant_id": tenant_id
    })
    if not invoice:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found"
        )
    
    return InvoiceResponse(
        id=str(invoice["_id"]),
        tenant_id=invoice["tenant_id"],
        invoice_number=invoice["invoice_number"],
        vendor_id=invoice["vendor_id"],
        amount=float(invoice["amount"]),
        invoice_date=invoice["invoice_date"],
        due_date=invoice.get("due_date"),
        status=invoice["status"],
        extracted_data=invoice.get("extracted_data"),
        file_id=invoice.get("file_id"),
        sap_document_number=invoice.get("sap_document_number"),
        approval_workflow=invoice.get("approval_workflow"),
        po_number=invoice.get("po_number"),
        tax_amount=float(invoice["tax_amount"]) if invoice.get("tax_amount") else None,
        currency=invoice.get("currency", "USD"),
        notes=invoice.get("notes"),
        created_at=invoice["created_at"],
        updated_at=invoice["updated_at"]
    )

@router.put("/{invoice_id}", response_model=InvoiceResponse)
async def update_invoice(
    invoice_id: str,
    invoice_update: InvoiceUpdate,
    tenant_id: str = Depends(get_tenant_id)
):
    """Update invoice"""
    update_data = invoice_update.model_dump(exclude_unset=True)
    
    # Convert Decimal to float for MongoDB if amount is being updated
    if "amount" in update_data and update_data["amount"] is not None:
        update_data["amount"] = float(update_data["amount"])
    
    update_data["updated_at"] = datetime.utcnow()
    
    result = await mongodb.database.invoices.update_one(
        {"_id": ObjectId(invoice_id), "tenant_id": tenant_id},
        {"$set": update_data}
    )
    
    if result.matched_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found"
        )
    
    updated_invoice = await mongodb.database.invoices.find_one({"_id": ObjectId(invoice_id)})
    return InvoiceResponse(
        id=str(updated_invoice["_id"]),
        tenant_id=updated_invoice["tenant_id"],
        invoice_number=updated_invoice["invoice_number"],
        vendor_id=updated_invoice["vendor_id"],
        amount=float(updated_invoice["amount"]),
        invoice_date=updated_invoice["invoice_date"],
        due_date=updated_invoice.get("due_date"),
        status=updated_invoice["status"],
        extracted_data=updated_invoice.get("extracted_data"),
        file_id=updated_invoice.get("file_id"),
        sap_document_number=updated_invoice.get("sap_document_number"),
        approval_workflow=updated_invoice.get("approval_workflow"),
        po_number=updated_invoice.get("po_number"),
        tax_amount=float(updated_invoice["tax_amount"]) if updated_invoice.get("tax_amount") else None,
        currency=updated_invoice.get("currency", "USD"),
        notes=updated_invoice.get("notes"),
        created_at=updated_invoice["created_at"],
        updated_at=updated_invoice["updated_at"]
    )

@router.post("/{invoice_id}/process")
async def process_invoice(
    invoice_id: str,
    tenant_id: str = Depends(get_tenant_id)
):
    """Process invoice (OCR extraction)"""
    invoice = await mongodb.database.invoices.find_one({
        "_id": ObjectId(invoice_id),
        "tenant_id": tenant_id
    })
    if not invoice:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found"
        )
    
    # Trigger OCR processing
    # Update status
    await mongodb.database.invoices.update_one(
        {"_id": ObjectId(invoice_id)},
        {"$set": {"status": InvoiceStatus.EXTRACTED, "updated_at": datetime.utcnow()}}
    )
    
    return {"message": "Invoice processing started", "invoice_id": invoice_id}

@router.post("/{invoice_id}/validate")
async def validate_invoice(
    invoice_id: str,
    tenant_id: str = Depends(get_tenant_id)
):
    """Validate invoice data"""
    invoice = await mongodb.database.invoices.find_one({
        "_id": ObjectId(invoice_id),
        "tenant_id": tenant_id
    })
    if not invoice:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found"
        )
    
    # Perform validation checks
    validation_errors = []
    
    # Check vendor exists
    vendor = await mongodb.database.vendors.find_one({
        "_id": ObjectId(invoice["vendor_id"]),
        "tenant_id": tenant_id
    })
    if not vendor:
        validation_errors.append("Vendor not found")
    
    # Update status
    status_to_set = InvoiceStatus.VALIDATED if not validation_errors else InvoiceStatus.EXTRACTED
    await mongodb.database.invoices.update_one(
        {"_id": ObjectId(invoice_id)},
        {"$set": {"status": status_to_set, "updated_at": datetime.utcnow()}}
    )
    
    return {
        "invoice_id": invoice_id,
        "valid": len(validation_errors) == 0,
        "errors": validation_errors
    }

@router.get("/{invoice_id}/extracted-data")
async def get_extracted_data(
    invoice_id: str,
    tenant_id: str = Depends(get_tenant_id)
):
    """Get extracted invoice data"""
    invoice = await mongodb.database.invoices.find_one({
        "_id": ObjectId(invoice_id),
        "tenant_id": tenant_id
    })
    if not invoice:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found"
        )
    
    return {
        "invoice_id": invoice_id,
        "extracted_data": invoice.get("extracted_data")
    }

@router.put("/{invoice_id}/extracted-data")
async def update_extracted_data(
    invoice_id: str,
    extracted_data: dict,
    tenant_id: str = Depends(get_tenant_id)
):
    """Update extracted invoice data"""
    result = await mongodb.database.invoices.update_one(
        {"_id": ObjectId(invoice_id), "tenant_id": tenant_id},
        {"$set": {"extracted_data": extracted_data, "updated_at": datetime.utcnow()}}
    )
    
    if result.matched_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found"
        )
    
    return {"message": "Extracted data updated"}

@router.post("/{invoice_id}/submit-approval")
async def submit_for_approval(
    invoice_id: str,
    workflow_id: Optional[str] = None,
    tenant_id: str = Depends(get_tenant_id),
    current_user: User = Depends(get_current_user)
):
    """Submit invoice for approval"""
    invoice = await mongodb.database.invoices.find_one({
        "_id": ObjectId(invoice_id),
        "tenant_id": tenant_id
    })
    if not invoice:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found"
        )
    
    # Find workflow or use default
    if workflow_id:
        workflow = await mongodb.database.workflows.find_one({
            "_id": ObjectId(workflow_id),
            "tenant_id": tenant_id
        })
    else:
        workflow = await mongodb.database.workflows.find_one({
            "tenant_id": tenant_id,
            "is_active": True
        })
    
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found"
        )
    
    # Create approval workflow entry
    approval_workflow = {
        "workflow_id": str(workflow["_id"]),
        "current_step": 0,
        "approvers": workflow.get("default_approvers", []),
        "status": "pending",
        "submitted_at": datetime.utcnow()
    }
    
    await mongodb.database.invoices.update_one(
        {"_id": ObjectId(invoice_id)},
        {"$set": {
            "status": InvoiceStatus.PENDING_APPROVAL,
            "approval_workflow": approval_workflow,
            "updated_at": datetime.utcnow()
        }}
    )
    
    # Create approval record
    approval_dict = {
        "tenant_id": tenant_id,
        "invoice_id": invoice_id,
        "workflow_id": str(workflow["_id"]),
        "current_approver": workflow.get("default_approvers", [""])[0] if workflow.get("default_approvers") else "",
        "step_number": 0,
        "status": "pending",
        "actions": [],
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    await mongodb.database.approvals.insert_one(approval_dict)
    
    return {"message": "Invoice submitted for approval", "invoice_id": invoice_id}

