#!/usr/bin/env python3
"""Test database connections"""
import os
from pymongo import MongoClient
from neo4j import GraphDatabase

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

def test_mongodb():
    """Test MongoDB connection"""
    try:
        mongodb_url = os.getenv("MONGODB_URL", "mongodb://financeuser:financepass@localhost:27017/finance_tracker?authSource=admin")
        client = MongoClient(mongodb_url)
        # Test connection
        client.admin.command('ping')
        print("✅ MongoDB: Connected successfully!")
        
        # Test database access
        db = client.finance_tracker
        collections = db.list_collection_names()
        print(f"✅ MongoDB: Available collections: {collections}")
        
        client.close()
        return True
    except Exception as e:
        print(f"❌ MongoDB connection failed: {e}")
        return False

def test_neo4j():
    """Test Neo4j connection"""
    try:
        neo4j_url = os.getenv("NEO4J_URL", "bolt://localhost:7687")
        neo4j_user = os.getenv("NEO4J_USER", "neo4j")
        neo4j_password = os.getenv("NEO4J_PASSWORD", "financepass")
        
        driver = GraphDatabase.driver(neo4j_url, auth=(neo4j_user, neo4j_password))
        
        # Test connection
        with driver.session() as session:
            result = session.run("RETURN 'Neo4j Connected!' as message")
            message = result.single()["message"]
            print(f"✅ Neo4j: {message}")
        
        driver.close()
        return True
    except Exception as e:
        print(f"❌ Neo4j connection failed: {e}")
        return False

if __name__ == "__main__":
    print("🔄 Testing database connections...")
    print()
    
    mongodb_ok = test_mongodb()
    neo4j_ok = test_neo4j()
    
    print()
    if mongodb_ok and neo4j_ok:
        print("🎉 All database connections successful!")
        print("Ready to start the backend server!")
    else:
        print("⚠️  Some database connections failed. Check Docker containers.")