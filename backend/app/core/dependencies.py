from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from typing import Optional
from bson import ObjectId
from app.core.security import decode_token
from app.core.database import mongodb
from app.models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

async def get_current_user(token: str = Depends(oauth2_scheme)) -> User:
    """Get current authenticated user"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    payload = decode_token(token)
    if payload is None:
        raise credentials_exception
    
    user_id: str = payload.get("sub")
    token_type: str = payload.get("type")
    
    if user_id is None or token_type != "access":
        raise credentials_exception
    
    try:
        user = await mongodb.database.users.find_one({"_id": ObjectId(user_id)})
    except Exception:
        raise credentials_exception
    
    if user is None:
        raise credentials_exception
    
    # Ensure _id is properly mapped to id for the User model
    # The User model's __init__ should handle this, but we ensure it here too
    if "_id" in user and "id" not in user:
        user["id"] = user["_id"]
    
    user_obj = User(**user)
    
    # Double-check that id is set
    if user_obj.id is None:
        if "_id" in user:
            object.__setattr__(user_obj, "id", user["_id"])
        else:
            raise credentials_exception
    
    return user_obj

async def get_current_tenant_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """Get current user with tenant context"""
    return current_user

def get_tenant_id(current_user: User = Depends(get_current_tenant_user)) -> str:
    """Extract tenant ID from current user"""
    return current_user.tenant_id

