from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Dict, Any
from enum import Enum
from bson import ObjectId

class TransactionType(str, Enum):
    INCOME = "income"
    EXPENSE = "expense" 
    TRANSFER = "transfer"

class CategoryType(str, Enum):
    FOOD = "food"
    TRANSPORT = "transport"
    ENTERTAINMENT = "entertainment"
    SHOPPING = "shopping"
    UTILITIES = "utilities"
    HEALTHCARE = "healthcare"
    EDUCATION = "education"
    SALARY = "salary"
    INVESTMENT = "investment"
    OTHER = "other"

class Transaction(BaseModel):
    """Transaction model for MongoDB storage"""
    id: Optional[str] = Field(None, alias="_id")
    user_id: str
    date: datetime
    amount: float
    description: str
    merchant: Optional[str] = None
    category: Optional[CategoryType] = None
    category_confidence: Optional[float] = None
    transaction_type: TransactionType
    account_id: str
    balance_after: Optional[float] = None
    original_data: Dict[str, Any] = Field(default_factory=dict)  # Store original CSV/PDF data
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        populate_by_name = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class TransactionCreate(BaseModel):
    """Model for creating new transactions"""
    user_id: str
    date: datetime
    amount: float
    description: str
    merchant: str = "Unknown"
    transaction_type: str  # Use string to match MongoDB schema
    original_data: Dict[str, Any] = Field(default_factory=dict)

class TransactionUpdate(BaseModel):
    """Model for updating transactions"""
    category: Optional[CategoryType] = None
    merchant: Optional[str] = None
    description: Optional[str] = None
    amount: Optional[float] = None
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class TransactionResponse(BaseModel):
    """Response model for transactions"""
    id: str
    user_id: str
    date: datetime
    amount: float
    description: str
    merchant: Optional[str] = None
    category: Optional[CategoryType] = None
    category_confidence: Optional[float] = None
    transaction_type: TransactionType
    account_id: str
    balance_after: Optional[float] = None
    created_at: datetime
    updated_at: datetime