from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from app.core.security import verify_password, get_password_hash, create_access_token, create_refresh_token, decode_token
from app.core.database import mongodb
from app.core.dependencies import get_current_user
from app.models.user import User, UserCreate, UserResponse
from datetime import timedelta
from app.core.config import settings
from bson import ObjectId
from typing import Optional

router = APIRouter()

@router.post("/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """Login endpoint"""
    user = await mongodb.database.users.find_one({"email": form_data.username})
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    user_obj = User(**user)
    
    if not user_obj.password_hash or not verify_password(form_data.password, user_obj.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    if not user_obj.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user_obj.id), "tenant_id": user_obj.tenant_id},
        expires_delta=access_token_expires
    )
    refresh_token = create_refresh_token(
        data={"sub": str(user_obj.id), "tenant_id": user_obj.tenant_id}
    )
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }

@router.post("/refresh")
async def refresh_token(request: dict):
    """Refresh access token"""
    refresh_token = request.get("refresh_token")
    if not refresh_token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Refresh token is required"
        )
    
    payload = decode_token(refresh_token)
    
    if payload is None or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )
    
    user_id = payload.get("sub")
    tenant_id = payload.get("tenant_id")
    
    user = await mongodb.database.users.find_one({"_id": user_id})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user_id, "tenant_id": tenant_id},
        expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

@router.post("/register", response_model=dict)
async def register(user_data: UserCreate):
    """Public registration endpoint - creates user, organization, and auto-login"""
    from datetime import datetime
    
    # Check if user already exists
    existing_user = await mongodb.database.users.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists"
        )
    
    # Check if there's a pending invitation for this email
    invitation = await mongodb.database.invitations.find_one({
        "email": user_data.email,
        "status": "pending"
    })
    
    tenant_id = None
    user_role = user_data.role
    is_first_user = False
    
    if invitation:
        # User has an invitation - join the existing organization
        tenant_id = invitation["tenant_id"]
        user_role = invitation.get("role", "user")
        
        # Mark invitation as accepted
        await mongodb.database.invitations.update_one(
            {"_id": invitation["_id"]},
            {
                "$set": {
                    "status": "accepted",
                    "accepted_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow()
                }
            }
        )
    else:
        # No invitation - create a new organization
        # Check if this is the first user
        user_count = await mongodb.database.users.count_documents({})
        is_first_user = user_count == 0
        
        if is_first_user:
            # Create organization for first user
            org_name = user_data.organization_name or f"{user_data.email.split('@')[0]}'s Organization"
            tenant_dict = {
                "name": org_name,
                "domain": None,
                "config": {},
                "sap_config": None,
                "is_active": True,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }
            tenant_result = await mongodb.database.tenants.insert_one(tenant_dict)
            tenant_id = str(tenant_result.inserted_id)
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="To join an existing organization, please contact your administrator to send you an invitation."
            )
    
    # Create new user - first user is admin, others use role from invitation or provided role
    user_dict = {
        "tenant_id": tenant_id,
        "email": user_data.email,
        "password_hash": get_password_hash(user_data.password),
        "role": "admin" if is_first_user else user_role,
        "permissions": user_data.permissions or [],
        "sap_username": user_data.sap_username,
        "is_active": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    result = await mongodb.database.users.insert_one(user_dict)
    user_id = str(result.inserted_id)
    
    # Auto-login: Generate tokens
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user_id, "tenant_id": tenant_id},
        expires_delta=access_token_expires
    )
    refresh_token = create_refresh_token(
        data={"sub": user_id, "tenant_id": tenant_id}
    )
    
    return {
        "user": {
            "id": user_id,
            "tenant_id": tenant_id,
            "email": user_dict["email"],
            "role": user_dict["role"],
            "permissions": user_dict["permissions"],
        },
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }

@router.post("/logout")
async def logout(current_user: User = Depends(get_current_user)):
    """Logout endpoint (client should discard tokens)"""
    return {"message": "Successfully logged out"}

