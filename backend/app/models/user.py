from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional
from bson import ObjectId

class User(BaseModel):
    """User model for MongoDB storage"""
    id: Optional[str] = Field(None, alias="_id")
    email: EmailStr
    username: str
    password_hash: str
    is_active: bool = True
    is_verified: bool = False
    created_at: datetime
    updated_at: datetime

class UserCreate(BaseModel):
    """Model for user registration"""
    email: EmailStr
    username: str
    password: str

class UserLogin(BaseModel):
    """Model for user login"""
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    """Model for user response (without password)"""
    id: str
    email: EmailStr
    username: str
    is_active: bool
    is_verified: bool
    created_at: datetime
    updated_at: datetime

class Token(BaseModel):
    """Model for authentication token"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse

class ForgotPassword(BaseModel):
    """Model for forgot password request"""
    email: EmailStr

class ResetPassword(BaseModel):
    """Model for password reset"""
    token: str
    new_password: str

class EmailVerification(BaseModel):
    """Model for email verification"""
    token: str