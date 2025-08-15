from fastapi import APIRouter, HTTPException, Depends, UploadFile, File
from typing import List, Optional
from datetime import datetime, timedelta
from app.models.transaction import Transaction, TransactionCreate, TransactionUpdate, TransactionResponse
from app.models.user import UserResponse
from app.config.database import get_mongodb
from app.services.transaction_service import TransactionService
from app.routers.auth import get_current_user
import json

router = APIRouter()

def get_transaction_service():
    """Dependency to get transaction service"""
    mongodb = get_mongodb()
    if not mongodb:
        raise HTTPException(status_code=500, detail="Database connection not available")
    return TransactionService(mongodb)

@router.post("/upload", response_model=List[dict])
async def upload_transactions(
    file: UploadFile = File(...),
    current_user: UserResponse = Depends(get_current_user),
    service: TransactionService = Depends(get_transaction_service)
):
    """Upload and process bank statement (CSV/PDF)"""
    # Check if user is verified for financial data upload
    if not current_user.is_verified:
        raise HTTPException(
            status_code=403,
            detail="Email verification required for file uploads"
        )
    
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")
    
    # Check file type
    allowed_types = ['.csv', '.pdf', '.xlsx', '.xls']
    file_extension = '.' + file.filename.split('.')[-1].lower()
    
    if file_extension not in allowed_types:
        raise HTTPException(
            status_code=400, 
            detail=f"Unsupported file type. Allowed: {', '.join(allowed_types)}"
        )
    
    try:
        # Read file content
        content = await file.read()
        
        # Process file based on type
        transactions = await service.process_uploaded_file(
            content, file.filename, current_user.id
        )
        
        return transactions
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")

@router.get("/", response_model=List[dict])
async def get_transactions(
    current_user: UserResponse = Depends(get_current_user),
    limit: int = 100,
    skip: int = 0,
    category: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    service: TransactionService = Depends(get_transaction_service)
):
    """Get user transactions with filtering"""
    
    try:
        transactions = await service.get_transactions(
            user_id=current_user.id,
            limit=limit,
            skip=skip,
            category=category,
            start_date=start_date,
            end_date=end_date
        )
        return transactions
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{transaction_id}", response_model=TransactionResponse)
async def get_transaction(
    transaction_id: str,
    service: TransactionService = Depends(get_transaction_service)
):
    """Get specific transaction by ID"""
    try:
        transaction = await service.get_transaction_by_id(transaction_id)
        if not transaction:
            raise HTTPException(status_code=404, detail="Transaction not found")
        return transaction
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/{transaction_id}", response_model=TransactionResponse)
async def update_transaction(
    transaction_id: str,
    transaction_update: TransactionUpdate,
    service: TransactionService = Depends(get_transaction_service)
):
    """Update transaction (e.g., change category)"""
    try:
        updated_transaction = await service.update_transaction(
            transaction_id, transaction_update
        )
        if not updated_transaction:
            raise HTTPException(status_code=404, detail="Transaction not found")
        return updated_transaction
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/{transaction_id}")
async def delete_transaction(
    transaction_id: str,
    service: TransactionService = Depends(get_transaction_service)
):
    """Delete transaction"""
    try:
        deleted = await service.delete_transaction(transaction_id)
        if not deleted:
            raise HTTPException(status_code=404, detail="Transaction not found")
        return {"message": "Transaction deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))