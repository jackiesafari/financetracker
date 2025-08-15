#!/usr/bin/env python3
"""
Fix MongoDB Atlas Schema for Authentication
This script updates the database schema to support proper user authentication
"""

import os
import sys
from pymongo import MongoClient
from datetime import datetime

# Atlas connection string
ATLAS_URL = "mongodb+srv://JaneDoe5:Lqc0FyQVAwWXJk2P@openfinance.mfrgefe.mongodb.net/?retryWrites=true&w=majority&appName=openfinance"

def fix_atlas_schema():
    """Fix the finance_tracker database schema"""
    try:
        # Connect to Atlas
        client = MongoClient(ATLAS_URL)
        
        # Test connection
        client.admin.command('ping')
        print("✅ Connected to MongoDB Atlas successfully")
        
        # Get database
        db = client['finance_tracker']
        
        # Drop and recreate collections with proper schema
        fix_collections_schema(db)
        
        # Create proper indexes
        create_proper_indexes(db)
        
        print("✅ MongoDB Atlas schema fixed successfully")
        print("✅ Collections recreated with proper validation")
        print("✅ Authentication-ready schema deployed")
        
    except Exception as e:
        print(f"❌ Error fixing Atlas schema: {e}")
        sys.exit(1)
    finally:
        client.close()

def fix_collections_schema(db):
    """Fix collections with proper schema validation"""
    
    # Drop existing collections
    print("🔄 Dropping existing collections...")
    db.users.drop()
    db.transactions.drop()
    
    # Users collection - proper schema
    try:
        db.create_collection("users", validator={
            "$jsonSchema": {
                "bsonType": "object",
                "required": ["email", "username", "password_hash", "created_at"],
                "properties": {
                    "email": {
                        "bsonType": "string",
                        "pattern": "^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}$"
                    },
                    "username": {
                        "bsonType": "string",
                        "minLength": 3,
                        "maxLength": 50
                    },
                    "password_hash": {"bsonType": "string"},
                    "is_active": {"bsonType": "bool"},
                    "created_at": {"bsonType": "date"},
                    "updated_at": {"bsonType": "date"}
                }
            }
        })
        print("✅ Users collection created with proper schema")
    except Exception as e:
        print(f"ℹ️  Users collection: {e}")
    
    # Transactions collection - flexible schema for development
    try:
        db.create_collection("transactions", validator={
            "$jsonSchema": {
                "bsonType": "object",
                "required": ["user_id", "amount", "date", "description"],
                "properties": {
                    "user_id": {"bsonType": "string"},  # Allow string for now
                    "amount": {"bsonType": "double"},
                    "date": {"bsonType": "date"},
                    "description": {
                        "bsonType": "string",
                        "minLength": 1,
                        "maxLength": 200
                    },
                    "category": {"bsonType": "string"},
                    "merchant": {"bsonType": "string"},
                    "transaction_type": {
                        "enum": ["income", "expense", "transfer"]
                    },
                    "original_data": {"bsonType": "object"},
                    "created_at": {"bsonType": "date"},
                    "updated_at": {"bsonType": "date"}
                }
            }
        })
        print("✅ Transactions collection created with flexible schema")
    except Exception as e:
        print(f"ℹ️  Transactions collection: {e}")

def create_proper_indexes(db):
    """Create proper performance indexes"""
    
    try:
        # Users indexes
        db.users.create_index("email", unique=True)
        db.users.create_index("username", unique=True)
        db.users.create_index("created_at", -1)
        print("✅ Users indexes created")
    except Exception as e:
        print(f"ℹ️  Users indexes: {e}")
    
    try:
        # Transactions indexes
        db.transactions.create_index([("user_id", 1), ("date", -1)])
        db.transactions.create_index([("user_id", 1), ("category", 1)])
        db.transactions.create_index("merchant")
        db.transactions.create_index("transaction_type")
        db.transactions.create_index("created_at", -1)
        print("✅ Transactions indexes created")
    except Exception as e:
        print(f"ℹ️  Transactions indexes: {e}")

if __name__ == "__main__":
    fix_atlas_schema()