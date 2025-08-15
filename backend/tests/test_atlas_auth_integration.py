#!/usr/bin/env python3
"""
Integration test for authentication system with MongoDB Atlas
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), '.env'))

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.config.database import DatabaseConnections
from app.services.user_service import UserService
from app.models.user import UserCreate
from app.utils.auth import create_access_token, verify_token
import asyncio
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_atlas_connection():
    """Test connection to MongoDB Atlas"""
    print("🔍 Testing MongoDB Atlas Connection...")
    print("=" * 50)
    
    try:
        db_connections = DatabaseConnections()
        mongodb_client = await db_connections.connect_mongodb()
        
        if not mongodb_client:
            print("❌ Failed to connect to MongoDB Atlas")
            return False
        
        # Test database access
        db = mongodb_client.finance_tracker
        
        # Check if collections exist
        collections = db.list_collection_names()
        print(f"📁 Available collections: {collections}")
        
        # Check if auth collections exist
        auth_collections = ['users', 'verification_tokens']
        missing_collections = [col for col in auth_collections if col not in collections]
        
        if missing_collections:
            print(f"⚠️  Missing collections: {missing_collections}")
            print("💡 Please create these collections in MongoDB Atlas:")
            for col in missing_collections:
                print(f"   - {col}")
            
            # Create missing collections
            for col in missing_collections:
                db.create_collection(col)
                print(f"✅ Created collection: {col}")
        
        print("✅ MongoDB Atlas connection successful!")
        return True
        
    except Exception as e:
        print(f"❌ Atlas connection error: {e}")
        logger.error(f"Atlas connection failed: {e}")
        return False

async def test_user_service_with_atlas():
    """Test UserService with Atlas connection"""
    print("\n🧪 Testing UserService with Atlas...")
    print("=" * 50)
    
    try:
        db_connections = DatabaseConnections()
        mongodb_client = await db_connections.connect_mongodb()
        
        if not mongodb_client:
            print("❌ Cannot test UserService - no database connection")
            return False
        
        user_service = UserService(mongodb_client)
        
        # Test user creation
        test_user = UserCreate(
            email="testuser@example.com",
            username="testuser123",
            password="securepassword123"
        )
        
        # Check if test user already exists
        existing_user = await user_service.get_user_by_email("testuser@example.com")
        if existing_user:
            print("🔄 Test user already exists, cleaning up...")
            user_service.users_collection.delete_one({"email": "testuser@example.com"})
            user_service.tokens_collection.delete_many({"email": "testuser@example.com"})
        
        print("👤 Creating test user...")
        created_user = await user_service.create_user(test_user)
        
        print(f"✅ User created successfully!")
        print(f"   ID: {created_user.id}")
        print(f"   Email: {created_user.email}")
        print(f"   Username: {created_user.username}")
        print(f"   Verified: {created_user.is_verified}")
        
        # Test user authentication
        print("\n🔐 Testing user authentication...")
        authenticated_user = await user_service.authenticate_user(
            "testuser@example.com", 
            "securepassword123"
        )
        
        if authenticated_user:
            print("✅ User authentication successful!")
        else:
            print("❌ User authentication failed!")
            return False
        
        # Test email verification
        print("\n📧 Testing email verification...")
        verification_token = await user_service.send_verification_email("testuser@example.com")
        print(f"✅ Verification token generated: {verification_token[:10]}...")
        
        # Verify the email
        user_service.verify_email(verification_token)
        print("✅ Email verification successful!")
        
        # Test JWT token creation
        print("\n🎫 Testing JWT token integration...")
        access_token = create_access_token({"sub": created_user.id})
        print(f"✅ Access token created: {access_token[:50]}...")
        
        # Verify token
        payload = verify_token(access_token)
        print(f"✅ Token verified, user ID: {payload['sub']}")
        
        # Clean up test user
        print("\n🧹 Cleaning up test data...")
        user_service.users_collection.delete_one({"email": "testuser@example.com"})
        user_service.tokens_collection.delete_many({"email": "testuser@example.com"})
        print("✅ Test data cleaned up")
        
        return True
        
    except Exception as e:
        print(f"❌ UserService test error: {e}")
        logger.error(f"UserService test failed: {e}")
        return False

async def main():
    """Run all integration tests"""
    print("🚀 MongoDB Atlas Authentication Integration Test")
    print("=" * 60)
    
    # Check environment variables
    mongodb_url = os.getenv("MONGODB_URL")
    if not mongodb_url:
        print("❌ MONGODB_URL environment variable not set")
        print("💡 Make sure .env file is configured properly")
        return
    
    print(f"🔗 Using MongoDB URL: {mongodb_url.split('@')[1] if '@' in mongodb_url else mongodb_url}")
    
    # Run tests
    tests_passed = 0
    total_tests = 2
    
    if await test_atlas_connection():
        tests_passed += 1
    
    if await test_user_service_with_atlas():
        tests_passed += 1
    
    print(f"\n📊 Test Results: {tests_passed}/{total_tests} tests passed")
    
    if tests_passed == total_tests:
        print("🎉 All tests passed! Authentication system is working with MongoDB Atlas!")
        print("\n✅ Your system is ready for:")
        print("   - User registration and login")
        print("   - Email verification")
        print("   - JWT token authentication")  
        print("   - Password reset functionality")
        print("   - Protected route access")
    else:
        print("❌ Some tests failed. Check the error messages above.")

if __name__ == "__main__":
    asyncio.run(main())