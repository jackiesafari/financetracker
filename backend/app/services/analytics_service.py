from pymongo import MongoClient
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import pandas as pd

class AnalyticsService:
    def __init__(self, mongodb_client: MongoClient, snowflake_connection=None):
        self.mongodb_client = mongodb_client
        self.snowflake_connection = snowflake_connection
        self.db = mongodb_client.finance_tracker
        self.transactions_collection = self.db.transactions

    async def get_spending_summary(self, user_id: str, months: int = 6) -> Dict[str, Any]:
        """Get spending summary for the last N months"""
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=months * 30)
        
        pipeline = [
            {
                "$match": {
                    "user_id": user_id,
                    "date": {"$gte": start_date, "$lte": end_date},
                    "transaction_type": "debit"
                }
            },
            {
                "$group": {
                    "_id": None,
                    "total_spending": {"$sum": "$amount"},
                    "transaction_count": {"$sum": 1},
                    "avg_transaction": {"$avg": "$amount"},
                    "max_transaction": {"$max": "$amount"},
                    "min_transaction": {"$min": "$amount"}
                }
            }
        ]
        
        result = list(self.transactions_collection.aggregate(pipeline))
        
        if result:
            summary = result[0]
            summary.pop("_id", None)
            
            # Calculate monthly average
            summary["monthly_average"] = summary["total_spending"] / months
            
            return summary
        
        return {
            "total_spending": 0,
            "transaction_count": 0,
            "avg_transaction": 0,
            "max_transaction": 0,
            "min_transaction": 0,
            "monthly_average": 0
        }

    async def get_category_breakdown(
        self, 
        user_id: str, 
        start_date: Optional[datetime] = None, 
        end_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """Get spending breakdown by category"""
        
        if not start_date:
            start_date = datetime.utcnow() - timedelta(days=30)  # Last 30 days
        if not end_date:
            end_date = datetime.utcnow()
        
        pipeline = [
            {
                "$match": {
                    "user_id": user_id,
                    "date": {"$gte": start_date, "$lte": end_date},
                    "transaction_type": "debit"
                }
            },
            {
                "$group": {
                    "_id": "$category",
                    "total_amount": {"$sum": "$amount"},
                    "transaction_count": {"$sum": 1},
                    "avg_amount": {"$avg": "$amount"}
                }
            },
            {
                "$sort": {"total_amount": -1}
            }
        ]
        
        results = list(self.transactions_collection.aggregate(pipeline))
        
        # Calculate total for percentages
        total_spending = sum([r["total_amount"] for r in results])
        
        breakdown = []
        for result in results:
            category = result["_id"] or "uncategorized"
            breakdown.append({
                "category": category,
                "amount": result["total_amount"],
                "transaction_count": result["transaction_count"],
                "avg_amount": result["avg_amount"],
                "percentage": (result["total_amount"] / total_spending * 100) if total_spending > 0 else 0
            })
        
        return {
            "breakdown": breakdown,
            "total_spending": total_spending,
            "period": {
                "start_date": start_date,
                "end_date": end_date
            }
        }

    async def get_spending_trends(self, user_id: str, period: str = "monthly", months: int = 12) -> Dict[str, Any]:
        """Get spending trends over time"""
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=months * 30)
        
        # Group by period (daily, weekly, monthly)
        if period == "daily":
            date_format = "%Y-%m-%d"
        elif period == "weekly":
            date_format = "%Y-W%U"  # Year-Week
        else:  # monthly
            date_format = "%Y-%m"
        
        pipeline = [
            {
                "$match": {
                    "user_id": user_id,
                    "date": {"$gte": start_date, "$lte": end_date},
                    "transaction_type": "debit"
                }
            },
            {
                "$group": {
                    "_id": {
                        "$dateToString": {
                            "format": date_format,
                            "date": "$date"
                        }
                    },
                    "total_spending": {"$sum": "$amount"},
                    "transaction_count": {"$sum": 1}
                }
            },
            {
                "$sort": {"_id": 1}
            }
        ]
        
        results = list(self.transactions_collection.aggregate(pipeline))
        
        trends = []
        for result in results:
            trends.append({
                "period": result["_id"],
                "spending": result["total_spending"],
                "transaction_count": result["transaction_count"]
            })
        
        # Calculate trend metrics
        if len(trends) >= 2:
            recent_avg = sum([t["spending"] for t in trends[-3:]]) / min(3, len(trends))
            older_avg = sum([t["spending"] for t in trends[:-3]]) / max(1, len(trends) - 3)
            trend_direction = "increasing" if recent_avg > older_avg else "decreasing"
            trend_percentage = ((recent_avg - older_avg) / older_avg * 100) if older_avg > 0 else 0
        else:
            trend_direction = "stable"
            trend_percentage = 0
        
        return {
            "trends": trends,
            "period_type": period,
            "trend_analysis": {
                "direction": trend_direction,
                "percentage_change": trend_percentage
            }
        }

    async def get_budget_recommendations(self, user_id: str) -> Dict[str, Any]:
        """Generate AI-powered budget recommendations"""
        
        # Get recent spending patterns
        category_breakdown = await self.get_category_breakdown(user_id)
        spending_trends = await self.get_spending_trends(user_id, "monthly", 6)
        
        recommendations = []
        
        # Analyze category spending
        for item in category_breakdown["breakdown"]:
            category = item["category"]
            percentage = item["percentage"]
            amount = item["amount"]
            
            # Generate recommendations based on percentage of total spending
            if percentage > 30 and category != "salary":
                recommendations.append({
                    "category": category,
                    "type": "reduce",
                    "current_amount": amount,
                    "suggested_amount": amount * 0.8,  # Suggest 20% reduction
                    "reason": f"{category} represents {percentage:.1f}% of your spending. Consider reducing by 20%.",
                    "priority": "high"
                })
            elif percentage > 20:
                recommendations.append({
                    "category": category,
                    "type": "monitor",
                    "current_amount": amount,
                    "reason": f"Monitor {category} spending - it's {percentage:.1f}% of your budget.",
                    "priority": "medium"
                })
        
        # Analyze trends
        if spending_trends["trend_analysis"]["direction"] == "increasing":
            change = spending_trends["trend_analysis"]["percentage_change"]
            if change > 15:
                recommendations.append({
                    "category": "overall",
                    "type": "alert",
                    "reason": f"Your spending has increased by {change:.1f}% recently. Review your budget.",
                    "priority": "high"
                })
        
        # Generate savings opportunities
        total_monthly = category_breakdown["total_spending"]
        suggested_savings = total_monthly * 0.1  # Suggest saving 10%
        
        return {
            "recommendations": recommendations,
            "savings_opportunity": {
                "current_monthly_spending": total_monthly,
                "suggested_monthly_savings": suggested_savings,
                "suggested_budget": total_monthly - suggested_savings
            },
            "analysis_period": "last_30_days"
        }