from fastapi import APIRouter, HTTPException, Depends
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from app.config.database import get_mongodb
from app.services.analytics_service import AnalyticsService

router = APIRouter()

def get_analytics_service():
    """Dependency to get analytics service"""
    mongodb = get_mongodb()
    snowflake = get_snowflake()
    if not mongodb:
        raise HTTPException(status_code=500, detail="Database connection not available")
    return AnalyticsService(mongodb, snowflake)

@router.get("/spending-summary/{user_id}")
async def get_spending_summary(
    user_id: str,
    months: int = 6,
    service: AnalyticsService = Depends(get_analytics_service)
):
    """Get spending summary for last N months"""
    try:
        summary = await service.get_spending_summary(user_id, months)
        return summary
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/category-breakdown/{user_id}")
async def get_category_breakdown(
    user_id: str,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    service: AnalyticsService = Depends(get_analytics_service)
):
    """Get spending breakdown by category"""
    try:
        breakdown = await service.get_category_breakdown(user_id, start_date, end_date)
        return breakdown
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/trends/{user_id}")
async def get_spending_trends(
    user_id: str,
    period: str = "monthly",  # monthly, weekly, daily
    months: int = 12,
    service: AnalyticsService = Depends(get_analytics_service)
):
    """Get spending trends over time"""
    try:
        trends = await service.get_spending_trends(user_id, period, months)
        return trends
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/budget-recommendations/{user_id}")
async def get_budget_recommendations(
    user_id: str,
    service: AnalyticsService = Depends(get_analytics_service)
):
    """Get AI-powered budget recommendations"""
    try:
        recommendations = await service.get_budget_recommendations(user_id)
        return recommendations
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))