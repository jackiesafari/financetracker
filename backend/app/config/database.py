from pymongo import MongoClient
from neo4j import GraphDatabase
import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Global database connections
mongodb_client: Optional[MongoClient] = None
neo4j_driver = None

class DatabaseConnections:
    """Singleton class to manage database connections"""
    
    def __init__(self):
        self.mongodb_client = None
        self.neo4j_driver = None
    
    async def connect_mongodb(self):
        """Connect to MongoDB"""
        try:
            mongodb_url = os.getenv("MONGODB_URL", "mongodb://financeuser:financepass@localhost:27017/finance_tracker?authSource=admin")
            self.mongodb_client = MongoClient(mongodb_url)
            # Test connection
            self.mongodb_client.admin.command('ping')
            print("✅ Connected to MongoDB")
            return self.mongodb_client
        except Exception as e:
            print(f"❌ MongoDB connection failed: {e}")
            return None
    
    async def connect_neo4j(self):
        """Connect to Neo4j"""
        try:
            neo4j_url = os.getenv("NEO4J_URL", "bolt://localhost:7687")
            neo4j_user = os.getenv("NEO4J_USER", "neo4j")
            neo4j_password = os.getenv("NEO4J_PASSWORD", "financepass")
            
            self.neo4j_driver = GraphDatabase.driver(
                neo4j_url, 
                auth=(neo4j_user, neo4j_password)
            )
            # Test connection
            with self.neo4j_driver.session() as session:
                session.run("RETURN 1")
            print("✅ Connected to Neo4j")
            return self.neo4j_driver
        except Exception as e:
            print(f"❌ Neo4j connection failed: {e}")
            return None
    

# Global database instance
db_connections = DatabaseConnections()

async def init_databases():
    """Initialize all database connections"""
    print("🔄 Initializing database connections...")
    
    # Connect to databases
    await db_connections.connect_mongodb()
    await db_connections.connect_neo4j()  
    
    print("✅ Database initialization complete")

def get_mongodb():
    """Get MongoDB client"""
    return db_connections.mongodb_client

def get_neo4j():
    """Get Neo4j driver"""
    return db_connections.neo4j_driver