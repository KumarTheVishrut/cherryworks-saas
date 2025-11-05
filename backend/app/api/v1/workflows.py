from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from bson import ObjectId
from app.core.database import mongodb
from app.core.dependencies import get_current_user, get_tenant_id
from app.models.workflow import Workflow, WorkflowCreate, WorkflowUpdate, WorkflowResponse
from datetime import datetime

router = APIRouter()

@router.get("", response_model=List[WorkflowResponse])
async def get_workflows(
    skip: int = 0,
    limit: int = 100,
    tenant_id: str = Depends(get_tenant_id)
):
    """Get all workflows"""
    cursor = mongodb.database.workflows.find({"tenant_id": tenant_id}).skip(skip).limit(limit)
    workflows = await cursor.to_list(length=limit)
    
    return [
        WorkflowResponse(
            id=str(w["_id"]),
            tenant_id=w["tenant_id"],
            name=w["name"],
            description=w.get("description"),
            rules=w.get("rules", []),
            default_approvers=w.get("default_approvers", []),
            is_active=w["is_active"],
            created_at=w["created_at"],
            updated_at=w["updated_at"]
        )
        for w in workflows
    ]

@router.post("", response_model=WorkflowResponse)
async def create_workflow(
    workflow_data: WorkflowCreate,
    tenant_id: str = Depends(get_tenant_id)
):
    """Create a new workflow"""
    workflow_dict = {
        "tenant_id": tenant_id,
        "name": workflow_data.name,
        "description": workflow_data.description,
        "rules": workflow_data.rules,
        "default_approvers": workflow_data.default_approvers,
        "is_active": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    result = await mongodb.database.workflows.insert_one(workflow_dict)
    workflow_dict["_id"] = result.inserted_id
    
    return WorkflowResponse(
        id=str(workflow_dict["_id"]),
        tenant_id=workflow_dict["tenant_id"],
        name=workflow_dict["name"],
        description=workflow_dict.get("description"),
        rules=workflow_dict["rules"],
        default_approvers=workflow_dict["default_approvers"],
        is_active=workflow_dict["is_active"],
        created_at=workflow_dict["created_at"],
        updated_at=workflow_dict["updated_at"]
    )

@router.get("/{workflow_id}", response_model=WorkflowResponse)
async def get_workflow(
    workflow_id: str,
    tenant_id: str = Depends(get_tenant_id)
):
    """Get workflow by ID"""
    workflow = await mongodb.database.workflows.find_one({
        "_id": ObjectId(workflow_id),
        "tenant_id": tenant_id
    })
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found"
        )
    
    return WorkflowResponse(
        id=str(workflow["_id"]),
        tenant_id=workflow["tenant_id"],
        name=workflow["name"],
        description=workflow.get("description"),
        rules=workflow.get("rules", []),
        default_approvers=workflow.get("default_approvers", []),
        is_active=workflow["is_active"],
        created_at=workflow["created_at"],
        updated_at=workflow["updated_at"]
    )

@router.put("/{workflow_id}", response_model=WorkflowResponse)
async def update_workflow(
    workflow_id: str,
    workflow_update: WorkflowUpdate,
    tenant_id: str = Depends(get_tenant_id)
):
    """Update workflow"""
    update_data = workflow_update.model_dump(exclude_unset=True)
    update_data["updated_at"] = datetime.utcnow()
    
    result = await mongodb.database.workflows.update_one(
        {"_id": ObjectId(workflow_id), "tenant_id": tenant_id},
        {"$set": update_data}
    )
    
    if result.matched_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found"
        )
    
    updated_workflow = await mongodb.database.workflows.find_one({"_id": ObjectId(workflow_id)})
    return WorkflowResponse(
        id=str(updated_workflow["_id"]),
        tenant_id=updated_workflow["tenant_id"],
        name=updated_workflow["name"],
        description=updated_workflow.get("description"),
        rules=updated_workflow.get("rules", []),
        default_approvers=updated_workflow.get("default_approvers", []),
        is_active=updated_workflow["is_active"],
        created_at=updated_workflow["created_at"],
        updated_at=updated_workflow["updated_at"]
    )

