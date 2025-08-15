from fastapi import Request, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional
from app.utils.auth import verify_token
from app.services.user_service import UserService
from app.config.database import get_mongodb
import logging

logger = logging.getLogger(__name__)

security = HTTPBearer(auto_error=False)

async def get_current_user_optional(request: Request) -> Optional[dict]:
    """
    Get current user from token, but don't raise error if no token
    Used for routes that work both with and without authentication
    """
    try:
        authorization = request.headers.get("Authorization")
        if not authorization:
            return None
        
        if not authorization.startswith("Bearer "):
            return None
        
        token = authorization.split(" ")[1]
        payload = verify_token(token)
        
        # Get user from database to ensure they still exist
        mongodb = get_mongodb()
        if not mongodb:
            logger.warning("Database connection not available")
            return None
        
        user_service = UserService(mongodb)
        user = await user_service.get_user_by_id(payload.get("sub"))
        
        if not user:
            logger.debug(f"User not found: {payload.get('sub')}")
            return None
        
        if not user or not user.is_active:
            return None
        
        return {
            "id": user.id,
            "email": user.email,
            "username": user.username,
            "is_verified": user.is_verified
        }
        
    except Exception as e:
        logger.debug(f"Optional auth failed: {str(e)}")
        return None

async def require_verified_user(request: Request) -> dict:
    """
    Require authenticated and verified user
    """
    user = await get_current_user_optional(request)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.get("is_verified", False):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Email verification required"
        )
    
    return user

async def require_authenticated_user(request: Request) -> dict:
    """
    Require authenticated user (verified or not)
    """
    user = await get_current_user_optional(request)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return user