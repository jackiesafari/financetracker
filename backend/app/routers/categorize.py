from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Optional
from app.ml.categorizer import TransactionCategorizer
from app.ml.training_data import get_training_data

router = APIRouter()

# Global categorizer instance
categorizer = TransactionCategorizer()

class TransactionItem(BaseModel):
    description: str
    amount: Optional[float] = None
    date: Optional[str] = None

class TrainingData(BaseModel):
    transactions: List[Dict]

class BulkCategorizationRequest(BaseModel):
    transactions: List[Dict]

@router.post("/predict")
async def predict_category(transaction: TransactionItem):
    """Predict category for a single transaction"""
    try:
        prediction = categorizer.predict_category(transaction.description)
        
        return {
            "description": transaction.description,
            "predicted_category": prediction['category'],
            "confidence": prediction['confidence'],
            "method": prediction['method'],
            "alternatives": prediction['alternatives']
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Categorization error: {str(e)}")

@router.post("/predict-bulk")
async def predict_categories_bulk(request: BulkCategorizationRequest):
    """Predict categories for multiple transactions"""
    try:
        categorized_transactions = categorizer.bulk_categorize(request.transactions)
        
        # Calculate summary stats
        categories_count = {}
        methods_count = {}
        
        for transaction in categorized_transactions:
            category = transaction.get('predicted_category')
            method = transaction.get('categorization_method')
            
            categories_count[category] = categories_count.get(category, 0) + 1
            methods_count[method] = methods_count.get(method, 0) + 1
        
        return {
            "transactions": categorized_transactions,
            "summary": {
                "total_transactions": len(categorized_transactions),
                "categories_distribution": categories_count,
                "methods_used": methods_count
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Bulk categorization error: {str(e)}")

@router.post("/train")
async def train_model(training_data: TrainingData):
    """Train the ML model with labeled transaction data"""
    try:
        result = categorizer.train_model(training_data.transactions)
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Training error: {str(e)}")

@router.get("/model-info")
async def get_model_info():
    """Get information about the current categorization model"""
    try:
        return categorizer.get_model_info()
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Model info error: {str(e)}")

@router.get("/categories")
async def get_available_categories():
    """Get list of available transaction categories"""
    try:
        info = categorizer.get_model_info()
        
        return {
            "categories": info['categories'],
            "rule_based_categories": info['rule_based_categories'],
            "has_trained_model": info['is_trained']
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Categories error: {str(e)}")

@router.post("/suggest-merchant/{merchant}")
async def suggest_category_for_merchant(merchant: str):
    """Get category suggestion for a specific merchant name"""
    try:
        prediction = categorizer.predict_category(merchant)
        
        return {
            "merchant": merchant,
            "suggested_category": prediction['category'],
            "confidence": prediction['confidence'],
            "method": prediction['method']
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Merchant categorization error: {str(e)}")

@router.post("/train-default")
async def train_default_model():
    """Train the model with default sample data"""
    try:
        training_data = get_training_data()
        result = categorizer.train_model(training_data)
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Default training error: {str(e)}")

@router.get("/health")
async def categorization_health_check():
    """Health check for categorization service"""
    info = categorizer.get_model_info()
    return {
        "status": "healthy",
        "service": "categorization",
        "model_trained": info['is_trained'],
        "categories_available": len(info['categories'])
    }