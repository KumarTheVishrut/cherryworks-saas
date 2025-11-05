from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Optional
from bson import ObjectId
from app.core.database import mongodb
from app.core.dependencies import get_current_user, get_tenant_id
from app.models.approval import Approval, ApprovalResponse, ApprovalActionRequest, ApprovalStatus
from app.models.user import User
from datetime import datetime

router = APIRouter()

@router.get("/pending", response_model=List[ApprovalResponse])
async def get_pending_approvals(
    current_user: User = Depends(get_current_user),
    tenant_id: str = Depends(get_tenant_id)
):
    """Get pending approvals for current user"""
    cursor = mongodb.database.approvals.find({
        "tenant_id": tenant_id,
        "current_approver": str(current_user.id),
        "status": ApprovalStatus.PENDING
    }).sort("created_at", -1)
    
    approvals = await cursor.to_list(length=100)
    
    return [
        ApprovalResponse(
            id=str(a["_id"]),
            tenant_id=a["tenant_id"],
            invoice_id=a["invoice_id"],
            workflow_id=a["workflow_id"],
            current_approver=a["current_approver"],
            step_number=a["step_number"],
            status=a["status"],
            actions=a.get("actions", []),
            sla_deadline=a.get("sla_deadline"),
            created_at=a["created_at"],
            updated_at=a["updated_at"]
        )
        for a in approvals
    ]

@router.post("/{approval_id}/approve")
async def approve(
    approval_id: str,
    action_request: ApprovalActionRequest,
    current_user: User = Depends(get_current_user),
    tenant_id: str = Depends(get_tenant_id)
):
    """Approve an invoice"""
    approval = await mongodb.database.approvals.find_one({
        "_id": ObjectId(approval_id),
        "tenant_id": tenant_id,
        "current_approver": str(current_user.id)
    })
    
    if not approval:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Approval not found or not authorized"
        )
    
    # Add approval action
    action = {
        "user_id": str(current_user.id),
        "action": "approve",
        "comment": action_request.comment,
        "timestamp": datetime.utcnow()
    }
    
    # Check if there are more steps
    workflow = await mongodb.database.workflows.find_one({"_id": ObjectId(approval["workflow_id"])})
    if workflow:
        approvers = workflow.get("default_approvers", [])
        current_step = approval["step_number"]
        
        if current_step + 1 < len(approvers):
            # Move to next approver
            next_approver = approvers[current_step + 1]
            await mongodb.database.approvals.update_one(
                {"_id": ObjectId(approval_id)},
                {"$set": {
                    "current_approver": next_approver,
                    "step_number": current_step + 1,
                    "updated_at": datetime.utcnow()
                }, "$push": {"actions": action}}
            )
        else:
            # All approvals complete
            await mongodb.database.approvals.update_one(
                {"_id": ObjectId(approval_id)},
                {"$set": {
                    "status": ApprovalStatus.APPROVED,
                    "updated_at": datetime.utcnow()
                }, "$push": {"actions": action}}
            )
            
            # Update invoice status
            await mongodb.database.invoices.update_one(
                {"_id": ObjectId(approval["invoice_id"])},
                {"$set": {"status": "approved", "updated_at": datetime.utcnow()}}
            )
    else:
        # Single approval
        await mongodb.database.approvals.update_one(
            {"_id": ObjectId(approval_id)},
            {"$set": {
                "status": ApprovalStatus.APPROVED,
                "updated_at": datetime.utcnow()
            }, "$push": {"actions": action}}
        )
        
        await mongodb.database.invoices.update_one(
            {"_id": ObjectId(approval["invoice_id"])},
            {"$set": {"status": "approved", "updated_at": datetime.utcnow()}}
        )
    
    return {"message": "Invoice approved", "approval_id": approval_id}

@router.post("/{approval_id}/reject")
async def reject(
    approval_id: str,
    action_request: ApprovalActionRequest,
    current_user: User = Depends(get_current_user),
    tenant_id: str = Depends(get_tenant_id)
):
    """Reject an invoice"""
    approval = await mongodb.database.approvals.find_one({
        "_id": ObjectId(approval_id),
        "tenant_id": tenant_id,
        "current_approver": str(current_user.id)
    })
    
    if not approval:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Approval not found or not authorized"
        )
    
    action = {
        "user_id": str(current_user.id),
        "action": "reject",
        "comment": action_request.comment,
        "timestamp": datetime.utcnow()
    }
    
    await mongodb.database.approvals.update_one(
        {"_id": ObjectId(approval_id)},
        {"$set": {
            "status": ApprovalStatus.REJECTED,
            "updated_at": datetime.utcnow()
        }, "$push": {"actions": action}}
    )
    
    # Update invoice status
    await mongodb.database.invoices.update_one(
        {"_id": ObjectId(approval["invoice_id"])},
        {"$set": {"status": "rejected", "updated_at": datetime.utcnow()}}
    )
    
    return {"message": "Invoice rejected", "approval_id": approval_id}

@router.post("/{approval_id}/escalate")
async def escalate(
    approval_id: str,
    action_request: ApprovalActionRequest,
    current_user: User = Depends(get_current_user),
    tenant_id: str = Depends(get_tenant_id)
):
    """Escalate an approval"""
    approval = await mongodb.database.approvals.find_one({
        "_id": ObjectId(approval_id),
        "tenant_id": tenant_id
    })
    
    if not approval:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Approval not found"
        )
    
    action = {
        "user_id": str(current_user.id),
        "action": "escalate",
        "comment": action_request.comment,
        "timestamp": datetime.utcnow()
    }
    
    await mongodb.database.approvals.update_one(
        {"_id": ObjectId(approval_id)},
        {"$set": {
            "status": ApprovalStatus.ESCALATED,
            "updated_at": datetime.utcnow()
        }, "$push": {"actions": action}}
    )
    
    return {"message": "Approval escalated", "approval_id": approval_id}

@router.get("/history")
async def get_approval_history(
    invoice_id: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    tenant_id: str = Depends(get_tenant_id)
):
    """Get approval history"""
    query = {"tenant_id": tenant_id}
    if invoice_id:
        query["invoice_id"] = invoice_id
    
    cursor = mongodb.database.approvals.find(query).skip(skip).limit(limit).sort("created_at", -1)
    approvals = await cursor.to_list(length=limit)
    
    return [
        ApprovalResponse(
            id=str(a["_id"]),
            tenant_id=a["tenant_id"],
            invoice_id=a["invoice_id"],
            workflow_id=a["workflow_id"],
            current_approver=a["current_approver"],
            step_number=a["step_number"],
            status=a["status"],
            actions=a.get("actions", []),
            sla_deadline=a.get("sla_deadline"),
            created_at=a["created_at"],
            updated_at=a["updated_at"]
        )
        for a in approvals
    ]

