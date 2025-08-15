from neo4j import GraphDatabase
from typing import List, Dict, Any

class CategoryService:
    def __init__(self, neo4j_driver):
        self.driver = neo4j_driver

    async def get_all_categories(self) -> List[str]:
        """Get all available categories from Neo4j"""
        with self.driver.session() as session:
            result = session.run("""
                MATCH (c:Category)
                RETURN c.name as category
                ORDER BY c.name
            """)
            return [record["category"] for record in result]

    async def get_category_suggestions(self, merchant: str) -> List[Dict[str, Any]]:
        """Get category suggestions for a merchant based on graph relationships"""
        with self.driver.session() as session:
            # Find similar merchants and their categories
            result = session.run("""
                MATCH (m:Merchant {name: $merchant})-[r:CATEGORIZED_AS]->(c:Category)
                RETURN c.name as category, r.confidence as confidence
                ORDER BY r.confidence DESC
                LIMIT 5
                
                UNION
                
                // Find similar merchants by name similarity
                MATCH (m:Merchant)-[r:CATEGORIZED_AS]->(c:Category)
                WHERE m.name CONTAINS $merchant_partial OR $merchant_partial CONTAINS m.name
                RETURN c.name as category, AVG(r.confidence) as confidence
                ORDER BY confidence DESC
                LIMIT 3
            """, merchant=merchant, merchant_partial=merchant.lower())
            
            suggestions = []
            for record in result:
                suggestions.append({
                    "category": record["category"],
                    "confidence": float(record["confidence"])
                })
            
            return suggestions

    async def learn_category_relationship(self, merchant: str, category: str, confidence: float = 1.0) -> Dict[str, Any]:
        """Create or strengthen merchant-category relationship in Neo4j"""
        with self.driver.session() as session:
            # Create merchant and category nodes if they don't exist
            # Then create/update the relationship
            result = session.run("""
                MERGE (m:Merchant {name: $merchant})
                MERGE (c:Category {name: $category})
                MERGE (m)-[r:CATEGORIZED_AS]->(c)
                SET r.confidence = COALESCE(r.confidence, 0) + $confidence,
                    r.last_updated = datetime()
                RETURN m.name as merchant, c.name as category, r.confidence as confidence
            """, merchant=merchant, category=category, confidence=confidence)
            
            record = result.single()
            if record:
                return {
                    "merchant": record["merchant"],
                    "category": record["category"], 
                    "confidence": float(record["confidence"])
                }
            return {}

    async def initialize_categories(self):
        """Initialize default categories in Neo4j"""
        default_categories = [
            "food", "transport", "entertainment", "shopping", 
            "utilities", "healthcare", "education", "salary", 
            "investment", "other"
        ]
        
        with self.driver.session() as session:
            for category in default_categories:
                session.run("""
                    MERGE (c:Category {name: $category})
                    SET c.created_at = COALESCE(c.created_at, datetime())
                """, category=category)

    async def get_merchant_category_network(self, user_id: str = None) -> Dict[str, Any]:
        """Get the merchant-category network for visualization"""
        with self.driver.session() as session:
            query = """
            MATCH (m:Merchant)-[r:CATEGORIZED_AS]->(c:Category)
            RETURN m.name as merchant, c.name as category, r.confidence as confidence
            ORDER BY r.confidence DESC
            """
            
            result = session.run(query)
            
            nodes = {"merchants": set(), "categories": set()}
            edges = []
            
            for record in result:
                merchant = record["merchant"]
                category = record["category"]
                confidence = float(record["confidence"])
                
                nodes["merchants"].add(merchant)
                nodes["categories"].add(category)
                edges.append({
                    "source": merchant,
                    "target": category,
                    "confidence": confidence
                })
            
            return {
                "nodes": {
                    "merchants": list(nodes["merchants"]),
                    "categories": list(nodes["categories"])
                },
                "edges": edges
            }