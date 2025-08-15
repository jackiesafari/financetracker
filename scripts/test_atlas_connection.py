#!/usr/bin/env python3
"""
Test script to demonstrate Atlas database usage with the Finance Tracker
"""

import requests
import json
from datetime import datetime
from pymongo import MongoClient

# Configuration
API_BASE_URL = "http://localhost:8000"
ATLAS_URI = "mongodb+srv://JaneDoe5:Lqc0FyQVAwWXJk2P@openfinance.mfrgefe.mongodb.net/?retryWrites=true&w=majority&appName=openfinance"

def test_api_endpoints():
    """Test the API endpoints"""
    print("🔍 Testing API Endpoints")
    print("=" * 50)
    
    # Test main endpoint
    try:
        response = requests.get(f"{API_BASE_URL}/")
        print(f"✅ Main endpoint: {response.status_code}")
        data = response.json()
        print(f"   MongoDB: {data['databases']['mongodb']}")
        print(f"   Neo4j: {data['databases']['neo4j']}")
    except Exception as e:
        print(f"❌ Main endpoint error: {e}")
    
    # Test health endpoint
    try:
        response = requests.get(f"{API_BASE_URL}/health")
        print(f"✅ Health endpoint: {response.status_code}")
    except Exception as e:
        print(f"❌ Health endpoint error: {e}")
    
    # Test transactions endpoint
    try:
        response = requests.get(f"{API_BASE_URL}/api/v1/transactions/")
        print(f"✅ Transactions endpoint: {response.status_code}")
        transactions = response.json()
        print(f"   Found {len(transactions)} transactions")
    except Exception as e:
        print(f"❌ Transactions endpoint error: {e}")

def test_direct_atlas_connection():
    """Test direct connection to Atlas"""
    print("\n🔍 Testing Direct Atlas Connection")
    print("=" * 50)
    
    try:
        # Connect to Atlas
        client = MongoClient(ATLAS_URI)
        db = client['finance_tracker']
        
        # Test connection
        client.admin.command('ping')
        print("✅ Connected to MongoDB Atlas successfully")
        
        # Get collection info
        collections = db.list_collection_names()
        print(f"📁 Collections: {collections}")
        
        # Check document counts
        for collection in collections:
            count = db[collection].count_documents({})
            print(f"   {collection}: {count} documents")
        
        # Show sample data from categories
        if 'categories' in collections:
            categories = list(db.categories.find({}, {'name': 1, 'type': 1, 'icon': 1}))
            print(f"\n🏷️  Sample Categories:")
            for cat in categories[:5]:
                print(f"   {cat['icon']} {cat['name']} ({cat['type']})")
        
        client.close()
        
    except Exception as e:
        print(f"❌ Atlas connection error: {e}")

def test_file_upload_simulation():
    """Simulate file upload process"""
    print("\n📁 Testing File Upload Simulation")
    print("=" * 50)
    
    # Create a sample CSV content
    sample_csv = """Date,Description,Amount,Type
2024-01-15,Chipotle Lunch,-45.67,expense
2024-01-15,Gas Station,-89.99,expense
2024-01-16,Salary Deposit,2500.00,income
2024-01-17,Amazon Shopping,-125.50,expense
2024-01-18,Netflix Subscription,-15.99,expense"""
    
    print("📄 Sample CSV content created:")
    print(sample_csv)
    print("\n💡 To test file upload:")
    print("1. Save this as 'sample_transactions.csv'")
    print("2. Use the API endpoint: POST /api/v1/transactions/upload")
    print("3. Upload the file through the Swagger UI at http://localhost:8000/docs")

def show_usage_examples():
    """Show usage examples"""
    print("\n📚 Usage Examples")
    print("=" * 50)
    
    print("🌐 API Usage:")
    print("1. Open http://localhost:8000/docs in your browser")
    print("2. Test endpoints interactively")
    print("3. Upload bank statements (CSV/PDF)")
    print("4. View and manage transactions")
    
    print("\n🔧 Direct Database Access:")
    print("1. Use MongoDB Compass with connection string:")
    print(f"   {ATLAS_URI}")
    print("2. Use the Jupyter notebook: notebooks/finance_tracker_atlas_quickstart.ipynb")
    print("3. Use the test script: python scripts/test_atlas_connection.py")
    
    print("\n🎯 Frontend Integration:")
    print("1. Frontend sends requests to API endpoints")
    print("2. API processes data and stores in Atlas")
    print("3. Data flows: Frontend → API → MongoDB Atlas")
    print("4. Categories and relationships stored in Neo4j")

if __name__ == "__main__":
    print("🚀 Finance Tracker Atlas Database Test")
    print("=" * 60)
    
    test_api_endpoints()
    test_direct_atlas_connection()
    test_file_upload_simulation()
    show_usage_examples()
    
    print("\n✅ Test completed!")
    print("\n🎯 Next steps:")
    print("1. Visit http://localhost:8000/docs to explore the API")
    print("2. Install MongoDB Compass to view your Atlas database")
    print("3. Start building your frontend to interact with the API")
    print("4. Upload real bank statements to test the full workflow")
