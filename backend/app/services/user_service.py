from pymongo import MongoClient
from typing import Optional
from datetime import datetime, timedelta
from bson import ObjectId
from app.models.user import User, UserCreate, UserResponse
from app.utils.auth import get_password_hash, verify_password
from app.services.email_service import email_service
import secrets
import logging

logger = logging.getLogger(__name__)

class UserService:
    def __init__(self, mongodb_client: MongoClient):
        self.mongodb_client = mongodb_client
        self.db = mongodb_client.finance_tracker
        self.users_collection = self.db.users
        self.tokens_collection = self.db.verification_tokens

    async def create_user(self, user_data: UserCreate) -> UserResponse:
        """Create a new user"""
        # Check if user already exists
        existing_user = self.users_collection.find_one({"email": user_data.email})
        if existing_user:
            raise ValueError("User with this email already exists")
        
        existing_username = self.users_collection.find_one({"username": user_data.username})
        if existing_username:
            raise ValueError("Username already taken")

        # Validate password strength
        if len(user_data.password) < 8:
            raise ValueError("Password must be at least 8 characters long")

        # Hash password
        password_hash = get_password_hash(user_data.password)
        
        # Create user document
        user_doc = {
            "email": user_data.email,
            "username": user_data.username,
            "password_hash": password_hash,
            "is_active": True,
            "is_verified": False,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        result = self.users_collection.insert_one(user_doc)
        user_doc["_id"] = result.inserted_id
        
        # Send verification email
        try:
            await self.send_verification_email(user_data.email)
            logger.info(f"Verification email sent to {user_data.email}")
        except Exception as e:
            logger.error(f"Failed to send verification email to {user_data.email}: {str(e)}")
        
        return self._convert_user_doc_to_response(user_doc)

    async def authenticate_user(self, email: str, password: str) -> Optional[UserResponse]:
        """Authenticate user with email and password"""
        user_doc = self.users_collection.find_one({"email": email})
        if not user_doc:
            return None
        
        if not verify_password(password, user_doc["password_hash"]):
            return None
        
        return self._convert_user_doc_to_response(user_doc)

    async def get_user_by_id(self, user_id: str) -> Optional[UserResponse]:
        """Get user by ID"""
        try:
            user_doc = self.users_collection.find_one({"_id": ObjectId(user_id)})
            if not user_doc:
                return None
            
            return self._convert_user_doc_to_response(user_doc)
        except:
            return None

    async def get_user_by_email(self, email: str) -> Optional[UserResponse]:
        """Get user by email"""
        user_doc = self.users_collection.find_one({"email": email})
        if user_doc:
            return self._convert_user_doc_to_response(user_doc)
        return None

    async def send_verification_email(self, email: str):
        """Send email verification"""
        # Generate verification token
        token = secrets.token_urlsafe(32)
        expires_at = datetime.utcnow() + timedelta(hours=24)  # 24 hours
        
        # Delete old verification tokens for this email
        self.tokens_collection.delete_many({
            "email": email,
            "type": "email_verification"
        })
        
        # Store token
        self.tokens_collection.insert_one({
            "email": email,
            "token": token,
            "type": "email_verification",
            "expires_at": expires_at,
            "created_at": datetime.utcnow()
        })
        
        # Send email
        success = email_service.send_verification_email(email, token)
        if not success:
            logger.warning(f"Failed to send verification email to {email}")
            
        return token

    async def send_password_reset_email(self, email: str):
        """Send password reset email"""
        # Check if user exists
        user = self.users_collection.find_one({"email": email})
        if not user:
            raise ValueError("User not found")
        
        # Generate reset token
        token = secrets.token_urlsafe(32)
        expires_at = datetime.utcnow() + timedelta(hours=1)  # 1 hour
        
        # Delete old password reset tokens for this email
        self.tokens_collection.delete_many({
            "email": email,
            "type": "password_reset"
        })
        
        # Store token
        self.tokens_collection.insert_one({
            "email": email,
            "token": token,
            "type": "password_reset",
            "expires_at": expires_at,
            "created_at": datetime.utcnow()
        })
        
        # Send email
        success = email_service.send_password_reset_email(email, token)
        if not success:
            logger.warning(f"Failed to send password reset email to {email}")
            
        return token

    def verify_email(self, token: str):
        """Verify email with token"""
        # Find token
        token_doc = self.tokens_collection.find_one({
            "token": token,
            "type": "email_verification",
            "expires_at": {"$gt": datetime.utcnow()}
        })
        
        if not token_doc:
            raise ValueError("Invalid or expired verification token")
        
        # Update user
        self.users_collection.update_one(
            {"email": token_doc["email"]},
            {"$set": {"is_verified": True, "updated_at": datetime.utcnow()}}
        )
        
        # Delete token
        self.tokens_collection.delete_one({"_id": token_doc["_id"]})

    def reset_password(self, token: str, new_password: str):
        """Reset password with token"""
        # Find token
        token_doc = self.tokens_collection.find_one({
            "token": token,
            "type": "password_reset",
            "expires_at": {"$gt": datetime.utcnow()}
        })
        
        if not token_doc:
            raise ValueError("Invalid or expired reset token")
        
        # Hash new password
        password_hash = get_password_hash(new_password)
        
        # Update user
        self.users_collection.update_one(
            {"email": token_doc["email"]},
            {"$set": {"password_hash": password_hash, "updated_at": datetime.utcnow()}}
        )
        
        # Delete token
        self.tokens_collection.delete_one({"_id": token_doc["_id"]})

    async def resend_verification_email(self, email: str):
        """Resend verification email"""
        # Check if user exists and is not verified
        user = self.users_collection.find_one({"email": email})
        if not user:
            raise ValueError("User not found")
        
        if user.get("is_verified", False):
            raise ValueError("Email already verified")
        
        # Send new verification email
        return await self.send_verification_email(email)

    def _convert_user_doc_to_response(self, user_doc) -> UserResponse:
        """Convert MongoDB document to UserResponse model"""
        user_doc["id"] = str(user_doc["_id"])
        # Remove fields not in UserResponse model
        user_response_data = {k: v for k, v in user_doc.items() 
                             if k in UserResponse.model_fields}
        return UserResponse(**user_response_data)