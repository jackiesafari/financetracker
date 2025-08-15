#!/usr/bin/env python3
"""
MongoDB Atlas Database Initialization Script
This script sets up the finance_tracker database in MongoDB Atlas
"""

import os
import sys
from pymongo import MongoClient
from datetime import datetime

# Atlas connection string
ATLAS_URL = "mongodb+srv://JaneDoe5:Lqc0FyQVAwWXJk2P@openfinance.mfrgefe.mongodb.net/?retryWrites=true&w=majority&appName=openfinance"

def init_atlas_database():
    """Initialize the finance_tracker database in MongoDB Atlas"""
    try:
        # Connect to Atlas
        client = MongoClient(ATLAS_URL)
        
        # Test connection
        client.admin.command('ping')
        print("✅ Connected to MongoDB Atlas successfully")
        
        # Get or create database
        db = client['finance_tracker']
        
        # Create collections with validation
        create_collections_with_validation(db)
        
        # Create indexes
        create_indexes(db)
        
        # Insert default categories
        insert_default_categories(db)
        
        print("✅ MongoDB Atlas finance_tracker database initialized successfully")
        print("✅ Collections created with data validation")
        print("✅ Performance indexes created")
        print("✅ Default categories inserted")
        print("🔒 Database ready for use")
        
    except Exception as e:
        print(f"❌ Error initializing Atlas database: {e}")
        sys.exit(1)
    finally:
        client.close()

def create_collections_with_validation(db):
    """Create collections with JSON schema validation"""
    
    # Users collection
    try:
        db.create_collection("users", validator={
            "$jsonSchema": {
                "bsonType": "object",
                "required": ["email", "username", "created_at"],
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
                    "created_at": {"bsonType": "date"},
                    "updated_at": {"bsonType": "date"},
                    "is_active": {"bsonType": "bool"}
                }
            }
        })
        print("✅ Users collection created")
    except Exception as e:
        print(f"ℹ️  Users collection: {e}")
    
    # Transactions collection
    try:
        db.create_collection("transactions", validator={
            "$jsonSchema": {
                "bsonType": "object",
                "required": ["user_id", "amount", "date", "description"],
                "properties": {
                    "user_id": {"bsonType": "objectId"},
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
                    "tags": {
                        "bsonType": "array",
                        "items": {"bsonType": "string"}
                    }
                }
            }
        })
        print("✅ Transactions collection created")
    except Exception as e:
        print(f"ℹ️  Transactions collection: {e}")
    
    # Categories collection
    try:
        db.create_collection("categories", validator={
            "$jsonSchema": {
                "bsonType": "object",
                "required": ["name", "type"],
                "properties": {
                    "name": {
                        "bsonType": "string",
                        "minLength": 1,
                        "maxLength": 50
                    },
                    "type": {"enum": ["income", "expense"]},
                    "color": {"bsonType": "string"},
                    "icon": {"bsonType": "string"},
                    "parent_category": {"bsonType": "objectId"}
                }
            }
        })
        print("✅ Categories collection created")
    except Exception as e:
        print(f"ℹ️  Categories collection: {e}")
    
    # Audit logs collection
    try:
        db.create_collection("audit_logs", validator={
            "$jsonSchema": {
                "bsonType": "object",
                "required": ["user_id", "action", "timestamp"],
                "properties": {
                    "user_id": {"bsonType": "objectId"},
                    "action": {
                        "enum": ["login", "logout", "create", "update", "delete", "export"]
                    },
                    "timestamp": {"bsonType": "date"},
                    "ip_address": {"bsonType": "string"},
                    "user_agent": {"bsonType": "string"},
                    "details": {"bsonType": "object"}
                }
            }
        })
        print("✅ Audit logs collection created")
    except Exception as e:
        print(f"ℹ️  Audit logs collection: {e}")

def create_indexes(db):
    """Create performance indexes"""
    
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
        db.transactions.create_index("tags")
        print("✅ Transactions indexes created")
    except Exception as e:
        print(f"ℹ️  Transactions indexes: {e}")
    
    try:
        # Categories indexes
        db.categories.create_index("name", unique=True)
        db.categories.create_index("type")
        print("✅ Categories indexes created")
    except Exception as e:
        print(f"ℹ️  Categories indexes: {e}")
    
    try:
        # Audit logs indexes
        db.audit_logs.create_index([("user_id", 1), ("timestamp", -1)])
        db.audit_logs.create_index([("action", 1), ("timestamp", -1)])
        print("✅ Audit logs indexes created")
    except Exception as e:
        print(f"ℹ️  Audit logs indexes: {e}")

def insert_default_categories(db):
    """Insert default categories"""
    default_categories = [
        {"name": "Food & Dining", "type": "expense", "color": "#FF6B6B", "icon": "🍽️"},
        {"name": "Transportation", "type": "expense", "color": "#4ECDC4", "icon": "🚗"},
        {"name": "Shopping", "type": "expense", "color": "#45B7D1", "icon": "🛍️"},
        {"name": "Entertainment", "type": "expense", "color": "#96CEB4", "icon": "🎬"},
        {"name": "Utilities", "type": "expense", "color": "#FFEAA7", "icon": "⚡"},
        {"name": "Salary", "type": "income", "color": "#DDA0DD", "icon": "💰"},
        {"name": "Freelance", "type": "income", "color": "#98D8C8", "icon": "💼"}
    ]
    
    # Only insert if categories don't exist
    existing_categories = db.categories.find({}, {"name": 1})
    existing_names = [cat["name"] for cat in existing_categories]
    
    categories_to_insert = [
        cat for cat in default_categories 
        if cat["name"] not in existing_names
    ]
    
    if categories_to_insert:
        db.categories.insert_many(categories_to_insert)
        print(f"✅ Inserted {len(categories_to_insert)} default categories")
    else:
        print("✅ Default categories already exist")

if __name__ == "__main__":
    init_atlas_database()
