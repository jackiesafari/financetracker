from fastapi import APIRouter, HTTPException, Depends
from typing import List, Dict
from app.config.database import get_neo4j
from app.services.category_service import CategoryService

router = APIRouter()

def get_category_service():
    """Dependency to get category service"""
    neo4j = get_neo4j()
    if not neo4j:
        raise HTTPException(status_code=500, detail="Neo4j connection not available")
    return CategoryService(neo4j)

@router.get("/", response_model=List[str])
async def get_all_categories(
    service: CategoryService = Depends(get_category_service)
):
    """Get all available categories"""
    try:
        categories = await service.get_all_categories()
        return categories
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/suggestions/{merchant}")
async def get_category_suggestions(
    merchant: str,
    service: CategoryService = Depends(get_category_service)
):
    """Get category suggestions for a merchant"""
    try:
        suggestions = await service.get_category_suggestions(merchant)
        return {"merchant": merchant, "suggestions": suggestions}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/learn")
async def learn_category_relationship(
    merchant: str,
    category: str,
    confidence: float = 1.0,
    service: CategoryService = Depends(get_category_service)
):
    """Learn/strengthen merchant-category relationship"""
    try:
        result = await service.learn_category_relationship(merchant, category, confidence)
        return {"message": "Relationship learned", "result": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))