#!/usr/bin/env python3
"""
Test Authentication System with Atlas Database
This script demonstrates the complete authentication flow
"""

import requests
import json
from datetime import datetime

# Configuration
API_BASE_URL = "http://localhost:8000"

def test_authentication_flow():
    """Test the complete authentication flow"""
    print("🔐 Testing Authentication System")
    print("=" * 50)
    
    # Test 1: Register a new user
    print("\n1️⃣ Testing User Registration")
    register_data = {
        "email": "demo@example.com",
        "username": "demo_user",
        "password": "securepass123"
    }
    
    try:
        response = requests.post(f"{API_BASE_URL}/api/v1/auth/register", json=register_data)
        if response.status_code == 200:
            register_result = response.json()
            print("✅ User registered successfully")
            print(f"   User ID: {register_result['user']['id']}")
            print(f"   Email: {register_result['user']['email']}")
            access_token = register_result['access_token']
        else:
            print(f"❌ Registration failed: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Registration error: {e}")
        return None
    
    # Test 2: Login with the user
    print("\n2️⃣ Testing User Login")
    login_data = {
        "email": "demo@example.com",
        "password": "securepass123"
    }
    
    try:
        response = requests.post(f"{API_BASE_URL}/api/v1/auth/login", json=login_data)
        if response.status_code == 200:
            login_result = response.json()
            print("✅ User logged in successfully")
            access_token = login_result['access_token']
        else:
            print(f"❌ Login failed: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Login error: {e}")
        return None
    
    # Test 3: Get current user info
    print("\n3️⃣ Testing Protected Endpoint")
    headers = {"Authorization": f"Bearer {access_token}"}
    
    try:
        response = requests.get(f"{API_BASE_URL}/api/v1/auth/me", headers=headers)
        if response.status_code == 200:
            user_info = response.json()
            print("✅ Protected endpoint accessed successfully")
            print(f"   Current user: {user_info['username']}")
        else:
            print(f"❌ Protected endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Protected endpoint error: {e}")
    
    # Test 4: Test transactions endpoint (requires auth)
    print("\n4️⃣ Testing Authenticated Transactions")
    try:
        response = requests.get(f"{API_BASE_URL}/api/v1/transactions/", headers=headers)
        if response.status_code == 200:
            transactions = response.json()
            print("✅ Transactions endpoint accessed successfully")
            print(f"   Found {len(transactions)} transactions")
        else:
            print(f"❌ Transactions endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Transactions endpoint error: {e}")
    
    return access_token

def test_file_upload_with_auth(token):
    """Test file upload with authentication"""
    print("\n5️⃣ Testing File Upload with Authentication")
    
    # Create a sample CSV content
    sample_csv = """Date,Description,Amount,Type
2024-01-15,Chipotle Lunch,-45.67,expense
2024-01-16,Salary Deposit,2500.00,income
2024-01-17,Amazon Shopping,-125.50,expense"""
    
    # Save to temporary file
    with open("temp_test.csv", "w") as f:
        f.write(sample_csv)
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        with open("temp_test.csv", "rb") as f:
            files = {"file": ("test_transactions.csv", f, "text/csv")}
            response = requests.post(
                f"{API_BASE_URL}/api/v1/transactions/upload",
                headers=headers,
                files=files
            )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ File upload with auth successful")
            print(f"   Uploaded {len(result)} transactions")
        else:
            print(f"❌ File upload failed: {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"❌ File upload error: {e}")
    finally:
        # Clean up
        import os
        if os.path.exists("temp_test.csv"):
            os.remove("temp_test.csv")

def show_api_documentation():
    """Show available API endpoints"""
    print("\n📚 Available API Endpoints")
    print("=" * 50)
    print("🔐 Authentication:")
    print("   POST /api/v1/auth/register - Register new user")
    print("   POST /api/v1/auth/login - Login user")
    print("   GET  /api/v1/auth/me - Get current user info")
    print("   GET  /api/v1/auth/verify - Verify token")
    
    print("\n📊 Transactions (requires auth):")
    print("   GET  /api/v1/transactions/ - Get user transactions")
    print("   POST /api/v1/transactions/upload - Upload bank statement")
    print("   GET  /api/v1/transactions/{id} - Get specific transaction")
    print("   PUT  /api/v1/transactions/{id} - Update transaction")
    
    print("\n📁 File Processing:")
    print("   POST /api/v1/upload/upload - Upload and parse file")
    print("   POST /api/v1/categorize/predict-bulk - Categorize transactions")
    
    print("\n🌐 Documentation:")
    print(f"   {API_BASE_URL}/docs - Interactive API documentation")

def show_frontend_integration():
    """Show how to integrate with frontend"""
    print("\n🎯 Frontend Integration Guide")
    print("=" * 50)
    print("1. Store JWT token in localStorage after login")
    print("2. Include token in Authorization header for API calls")
    print("3. Handle token expiration and refresh")
    print("4. Redirect to login if token is invalid")
    
    print("\n📝 Example Frontend Code:")
    print("""
// Login
const login = async (email, password) => {
  const response = await fetch('/api/v1/auth/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password })
  });
  const data = await response.json();
  localStorage.setItem('token', data.access_token);
  return data;
};

// Authenticated API call
const getTransactions = async () => {
  const token = localStorage.getItem('token');
  const response = await fetch('/api/v1/transactions/', {
    headers: { 'Authorization': `Bearer ${token}` }
  });
  return response.json();
};
    """)

if __name__ == "__main__":
    print("🚀 Finance Tracker Authentication System Test")
    print("=" * 60)
    
    # Test authentication flow
    token = test_authentication_flow()
    
    if token:
        # Test file upload with authentication
        test_file_upload_with_auth(token)
    
    # Show documentation and integration guide
    show_api_documentation()
    show_frontend_integration()
    
    print("\n✅ Authentication system test completed!")
    print("\n🎯 Next steps:")
    print("1. Visit http://localhost:8000/docs to explore the API")
    print("2. Update your frontend to handle authentication")
    print("3. Test file uploads with authenticated users")
    print("4. Implement user-specific data isolation")
