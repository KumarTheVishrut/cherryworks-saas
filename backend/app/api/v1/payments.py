from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Optional
from bson import ObjectId
from app.core.database import mongodb
from app.core.dependencies import get_current_user, get_tenant_id
from app.models.payment import Payment, PaymentProposal, PaymentProposalCreate, PaymentResponse, PaymentStatus, PaymentMethod
from app.models.user import User
from datetime import datetime
from decimal import Decimal

router = APIRouter()

@router.post("/proposals", response_model=dict)
async def create_payment_proposal(
    proposal_data: PaymentProposalCreate,
    tenant_id: str = Depends(get_tenant_id),
    current_user: User = Depends(get_current_user)
):
    """Create payment proposal"""
    # Calculate total amount from invoices
    total_amount = Decimal("0.00")
    invoice_ids = []
    
    for invoice_id in proposal_data.invoice_ids:
        invoice = await mongodb.database.invoices.find_one({
            "_id": ObjectId(invoice_id),
            "tenant_id": tenant_id,
            "status": "approved"
        })
        if invoice:
            total_amount += Decimal(str(invoice["amount"]))
            invoice_ids.append(invoice_id)
    
    if total_amount == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No valid invoices found for payment"
        )
    
    payment_run_id = f"PAY-RUN-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
    
    proposal_dict = {
        "tenant_id": tenant_id,
        "payment_run_id": payment_run_id,
        "invoice_ids": invoice_ids,
        "total_amount": total_amount,
        "payment_method": proposal_data.payment_method,
        "payment_date": proposal_data.payment_date,
        "status": PaymentStatus.PENDING,
        "created_by": str(current_user.id),
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    result = await mongodb.database.payment_proposals.insert_one(proposal_dict)
    
    return {
        "proposal_id": str(result.inserted_id),
        "payment_run_id": payment_run_id,
        "total_amount": float(total_amount),
        "invoice_count": len(invoice_ids)
    }

@router.get("/proposals/{proposal_id}")
async def get_payment_proposal(
    proposal_id: str,
    tenant_id: str = Depends(get_tenant_id)
):
    """Get payment proposal"""
    proposal = await mongodb.database.payment_proposals.find_one({
        "_id": ObjectId(proposal_id),
        "tenant_id": tenant_id
    })
    
    if not proposal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment proposal not found"
        )
    
    return {
        "id": str(proposal["_id"]),
        "payment_run_id": proposal["payment_run_id"],
        "invoice_ids": proposal["invoice_ids"],
        "total_amount": float(proposal["total_amount"]),
        "payment_method": proposal["payment_method"],
        "payment_date": proposal["payment_date"],
        "status": proposal["status"],
        "created_at": proposal["created_at"]
    }

@router.post("/execute")
async def execute_payment(
    proposal_id: str,
    tenant_id: str = Depends(get_tenant_id),
    current_user: User = Depends(get_current_user)
):
    """Execute payment proposal"""
    proposal = await mongodb.database.payment_proposals.find_one({
        "_id": ObjectId(proposal_id),
        "tenant_id": tenant_id,
        "status": PaymentStatus.PENDING
    })
    
    if not proposal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment proposal not found"
        )
    
    # Create payment records for each invoice
    payment_run_id = proposal["payment_run_id"]
    payments_created = []
    
    for invoice_id in proposal["invoice_ids"]:
        invoice = await mongodb.database.invoices.find_one({"_id": ObjectId(invoice_id)})
        if invoice:
            payment_dict = {
                "tenant_id": tenant_id,
                "payment_run_id": payment_run_id,
                "invoice_id": invoice_id,
                "vendor_id": invoice["vendor_id"],
                "amount": invoice["amount"],
                "payment_method": proposal["payment_method"],
                "payment_date": proposal["payment_date"],
                "status": PaymentStatus.APPROVED,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }
            
            result = await mongodb.database.payments.insert_one(payment_dict)
            payments_created.append(str(result.inserted_id))
            
            # Update invoice status
            await mongodb.database.invoices.update_one(
                {"_id": ObjectId(invoice_id)},
                {"$set": {"status": "paid", "updated_at": datetime.utcnow()}}
            )
    
    # Update proposal status
    await mongodb.database.payment_proposals.update_one(
        {"_id": ObjectId(proposal_id)},
        {"$set": {"status": PaymentStatus.APPROVED, "updated_at": datetime.utcnow()}}
    )
    
    return {
        "message": "Payment executed",
        "payment_run_id": payment_run_id,
        "payments_created": len(payments_created)
    }

@router.get("", response_model=List[PaymentResponse])
async def get_payments(
    skip: int = 0,
    limit: int = 100,
    payment_run_id: Optional[str] = None,
    tenant_id: str = Depends(get_tenant_id)
):
    """Get all payments"""
    query = {"tenant_id": tenant_id}
    if payment_run_id:
        query["payment_run_id"] = payment_run_id
    
    cursor = mongodb.database.payments.find(query).skip(skip).limit(limit).sort("created_at", -1)
    payments = await cursor.to_list(length=limit)
    
    return [
        PaymentResponse(
            id=str(p["_id"]),
            tenant_id=p["tenant_id"],
            payment_run_id=p["payment_run_id"],
            invoice_id=p["invoice_id"],
            vendor_id=p["vendor_id"],
            amount=float(p["amount"]),
            payment_method=p["payment_method"],
            payment_date=p["payment_date"],
            status=p["status"],
            sap_payment_doc=p.get("sap_payment_doc"),
            bank_reference=p.get("bank_reference"),
            transaction_id=p.get("transaction_id"),
            created_at=p["created_at"],
            updated_at=p["updated_at"]
        )
        for p in payments
    ]

@router.get("/{payment_id}", response_model=PaymentResponse)
async def get_payment(
    payment_id: str,
    tenant_id: str = Depends(get_tenant_id)
):
    """Get payment by ID"""
    payment = await mongodb.database.payments.find_one({
        "_id": ObjectId(payment_id),
        "tenant_id": tenant_id
    })
    
    if not payment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment not found"
        )
    
    return PaymentResponse(
        id=str(payment["_id"]),
        tenant_id=payment["tenant_id"],
        payment_run_id=payment["payment_run_id"],
        invoice_id=payment["invoice_id"],
        vendor_id=payment["vendor_id"],
        amount=float(payment["amount"]),
        payment_method=payment["payment_method"],
        payment_date=payment["payment_date"],
        status=payment["status"],
        sap_payment_doc=payment.get("sap_payment_doc"),
        bank_reference=payment.get("bank_reference"),
        transaction_id=payment.get("transaction_id"),
        created_at=payment["created_at"],
        updated_at=payment["updated_at"]
    )

@router.post("/{payment_id}/export")
async def export_payment_file(
    payment_id: str,
    tenant_id: str = Depends(get_tenant_id)
):
    """Export payment file for bank"""
    payment = await mongodb.database.payments.find_one({
        "_id": ObjectId(payment_id),
        "tenant_id": tenant_id
    })
    
    if not payment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment not found"
        )
    
    # Generate payment file based on payment method
    # For now, return placeholder
    return {
        "message": "Payment file generated",
        "payment_id": payment_id,
        "file_url": f"/files/payment-{payment_id}.txt"
    }

@router.get("/status/{payment_run_id}")
async def get_payment_run_status(
    payment_run_id: str,
    tenant_id: str = Depends(get_tenant_id)
):
    """Get payment run status"""
    payments = await mongodb.database.payments.find({
        "payment_run_id": payment_run_id,
        "tenant_id": tenant_id
    }).to_list(length=100)
    
    if not payments:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment run not found"
        )
    
    total_amount = sum(float(p["amount"]) for p in payments)
    statuses = [p["status"] for p in payments]
    
    return {
        "payment_run_id": payment_run_id,
        "total_payments": len(payments),
        "total_amount": total_amount,
        "statuses": {
            "pending": statuses.count(PaymentStatus.PENDING),
            "approved": statuses.count(PaymentStatus.APPROVED),
            "processing": statuses.count(PaymentStatus.PROCESSING),
            "completed": statuses.count(PaymentStatus.COMPLETED),
            "failed": statuses.count(PaymentStatus.FAILED)
        }
    }

