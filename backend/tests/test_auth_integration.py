import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock
from mongomock import MongoClient as MockMongoClient
from app.main import app
from app.services.user_service import UserService
from app.models.user import UserCreate
from app.utils.auth import create_access_token
import asyncio


@pytest.fixture
def mock_mongodb():
    """Mock MongoDB for integration testing"""
    return MockMongoClient()


@pytest.fixture  
def integration_client():
    """Test client for integration tests"""
    return TestClient(app)


@pytest.mark.asyncio
class TestAuthIntegration:
    """Integration tests for authentication system"""

    @patch('app.routers.auth.get_mongodb')
    def test_full_registration_flow(self, mock_get_mongodb, integration_client):
        """Test complete user registration flow"""
        # Setup mock database
        mock_db = MockMongoClient()
        mock_get_mongodb.return_value = mock_db
        
        user_data = {
            "email": "integration@example.com",
            "username": "integrationuser",
            "password": "integrationpass123"
        }
        
        # Register user
        with patch('app.services.user_service.UserService.send_verification_email', new=AsyncMock()):
            response = integration_client.post("/api/v1/auth/register", json=user_data)
        
        assert response.status_code == 200
        response_data = response.json()
        
        # Check response structure
        assert "access_token" in response_data
        assert "user" in response_data
        assert response_data["user"]["email"] == user_data["email"]
        assert response_data["user"]["username"] == user_data["username"]
        assert "id" in response_data["user"]

    @patch('app.routers.auth.get_mongodb')
    def test_full_login_flow(self, mock_get_mongodb, integration_client):
        """Test complete login flow"""
        # Setup mock database
        mock_db = MockMongoClient()
        mock_get_mongodb.return_value = mock_db
        
        # First register a user
        user_data = {
            "email": "logintest@example.com",
            "username": "loginuser",
            "password": "loginpass123"
        }
        
        with patch('app.services.user_service.UserService.send_verification_email', new=AsyncMock()):
            register_response = integration_client.post("/api/v1/auth/register", json=user_data)
        
        assert register_response.status_code == 200
        
        # Now try to login
        login_data = {
            "email": user_data["email"],
            "password": user_data["password"]
        }
        
        login_response = integration_client.post("/api/v1/auth/login", json=login_data)
        
        assert login_response.status_code == 200
        login_response_data = login_response.json()
        
        assert "access_token" in login_response_data
        assert "user" in login_response_data
        assert login_response_data["user"]["email"] == user_data["email"]

    @patch('app.routers.auth.get_mongodb')
    def test_protected_endpoint_access(self, mock_get_mongodb, integration_client):
        """Test accessing protected endpoints with token"""
        # Setup mock database
        mock_db = MockMongoClient()
        mock_get_mongodb.return_value = mock_db
        
        # Register and get token
        user_data = {
            "email": "protected@example.com",
            "username": "protecteduser", 
            "password": "protectedpass123"
        }
        
        with patch('app.services.user_service.UserService.send_verification_email', new=AsyncMock()):
            register_response = integration_client.post("/api/v1/auth/register", json=user_data)
        
        token = register_response.json()["access_token"]
        
        # Access protected endpoint
        headers = {"Authorization": f"Bearer {token}"}
        response = integration_client.get("/api/v1/auth/me", headers=headers)
        
        assert response.status_code == 200
        user_info = response.json()
        assert user_info["email"] == user_data["email"]
        assert user_info["username"] == user_data["username"]

    def test_protected_endpoint_no_token(self, integration_client):
        """Test accessing protected endpoints without token"""
        response = integration_client.get("/api/v1/auth/me")
        assert response.status_code == 403

    def test_protected_endpoint_invalid_token(self, integration_client):
        """Test accessing protected endpoints with invalid token"""
        headers = {"Authorization": "Bearer invalid.token.here"}
        response = integration_client.get("/api/v1/auth/me", headers=headers)
        assert response.status_code == 401

    @patch('app.routers.auth.get_mongodb')
    def test_duplicate_user_registration(self, mock_get_mongodb, integration_client):
        """Test registering duplicate users"""
        # Setup mock database
        mock_db = MockMongoClient()
        mock_get_mongodb.return_value = mock_db
        
        user_data = {
            "email": "duplicate@example.com",
            "username": "duplicateuser",
            "password": "duplicatepass123"
        }
        
        # Register first user
        with patch('app.services.user_service.UserService.send_verification_email', new=AsyncMock()):
            first_response = integration_client.post("/api/v1/auth/register", json=user_data)
        
        assert first_response.status_code == 200
        
        # Try to register same user again
        with patch('app.services.user_service.UserService.send_verification_email', new=AsyncMock()):
            second_response = integration_client.post("/api/v1/auth/register", json=user_data)
        
        assert second_response.status_code == 400
        assert "User with this email already exists" in second_response.json()["detail"]

    @patch('app.routers.auth.get_mongodb')
    def test_login_wrong_credentials(self, mock_get_mongodb, integration_client):
        """Test login with wrong credentials"""
        # Setup mock database
        mock_db = MockMongoClient()
        mock_get_mongodb.return_value = mock_db
        
        # Register user
        user_data = {
            "email": "wrongcreds@example.com",
            "username": "wronguser",
            "password": "correctpass123"
        }
        
        with patch('app.services.user_service.UserService.send_verification_email', new=AsyncMock()):
            register_response = integration_client.post("/api/v1/auth/register", json=user_data)
        
        assert register_response.status_code == 200
        
        # Try to login with wrong password
        login_data = {
            "email": user_data["email"],
            "password": "wrongpassword"
        }
        
        login_response = integration_client.post("/api/v1/auth/login", json=login_data)
        
        assert login_response.status_code == 401
        assert "Incorrect email or password" in login_response.json()["detail"]

    @patch('app.routers.auth.get_mongodb')
    def test_user_service_id_field_consistency(self, mock_get_mongodb, integration_client):
        """Test that user ID field is consistent throughout the flow"""
        # Setup mock database
        mock_db = MockMongoClient()
        mock_get_mongodb.return_value = mock_db
        
        user_data = {
            "email": "idtest@example.com",
            "username": "idtestuser",
            "password": "idtestpass123"
        }
        
        # Register user
        with patch('app.services.user_service.UserService.send_verification_email', new=AsyncMock()):
            register_response = integration_client.post("/api/v1/auth/register", json=user_data)
        
        assert register_response.status_code == 200
        register_data = register_response.json()
        
        # Check that user has ID
        assert "id" in register_data["user"]
        user_id = register_data["user"]["id"]
        assert user_id is not None
        assert len(user_id) > 0
        
        # Login and check ID consistency
        login_data = {
            "email": user_data["email"],
            "password": user_data["password"]  
        }
        
        login_response = integration_client.post("/api/v1/auth/login", json=login_data)
        assert login_response.status_code == 200
        login_data_response = login_response.json()
        
        # ID should be the same
        assert login_data_response["user"]["id"] == user_id
        
        # Check token verification with same ID
        token = register_data["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        verify_response = integration_client.get("/api/v1/auth/verify", headers=headers)
        assert verify_response.status_code == 200
        verify_data = verify_response.json()
        
        assert verify_data["user_id"] == user_id

    def test_error_handling_database_connection(self, integration_client):
        """Test error handling when database connection fails"""
        user_data = {
            "email": "dbfail@example.com",
            "username": "dbfailuser",
            "password": "dbfailpass123"
        }
        
        # Mock database connection to return None (simulating connection failure)
        with patch('app.routers.auth.get_mongodb', return_value=None):
            response = integration_client.post("/api/v1/auth/register", json=user_data)
        
        assert response.status_code == 500
        assert "Database connection not available" in response.json()["detail"]