import pytest
from fastapi.testclient import TestClient
from fastapi import status
from unittest.mock import AsyncMock, patch, MagicMock
from app.main import app
from app.models.user import UserResponse
from datetime import datetime
import json


@pytest.fixture
def client():
    """Test client"""
    return TestClient(app)


@pytest.fixture
def mock_user_response():
    """Mock UserResponse object"""
    return UserResponse(
        id="60f1b5b5e4b0f5b5e4b0f5b5",
        email="test@example.com",
        username="testuser",
        is_active=True,
        is_verified=False,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )


class TestAuthRouter:
    """Test authentication router endpoints"""

    @patch('app.routers.auth.get_user_service')
    def test_register_success(self, mock_get_service, client, mock_user_response):
        """Test successful user registration"""
        # Setup mock
        mock_service = AsyncMock()
        mock_service.create_user.return_value = mock_user_response
        mock_get_service.return_value = mock_service
        
        # Test data
        user_data = {
            "email": "test@example.com",
            "username": "testuser", 
            "password": "testpassword123"
        }
        
        response = client.post("/api/v1/auth/register", json=user_data)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert "user" in data
        assert data["user"]["email"] == "test@example.com"

    @patch('app.routers.auth.get_user_service')
    def test_register_duplicate_user(self, mock_get_service, client):
        """Test registration with duplicate user"""
        # Setup mock to raise ValueError
        mock_service = AsyncMock()
        mock_service.create_user.side_effect = ValueError("User with this email already exists")
        mock_get_service.return_value = mock_service
        
        user_data = {
            "email": "test@example.com",
            "username": "testuser",
            "password": "testpassword123"
        }
        
        response = client.post("/api/v1/auth/register", json=user_data)
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "User with this email already exists" in response.json()["detail"]

    def test_register_invalid_data(self, client):
        """Test registration with invalid data"""
        user_data = {
            "email": "invalid-email",
            "username": "",
            "password": "123"
        }
        
        response = client.post("/api/v1/auth/register", json=user_data)
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    @patch('app.routers.auth.get_user_service')
    def test_login_success(self, mock_get_service, client, mock_user_response):
        """Test successful login"""
        # Setup mock
        mock_service = AsyncMock()
        mock_service.authenticate_user.return_value = mock_user_response
        mock_get_service.return_value = mock_service
        
        login_data = {
            "email": "test@example.com",
            "password": "testpassword123"
        }
        
        response = client.post("/api/v1/auth/login", json=login_data)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert "user" in data

    @patch('app.routers.auth.get_user_service')
    def test_login_invalid_credentials(self, mock_get_service, client):
        """Test login with invalid credentials"""
        # Setup mock to return None (invalid credentials)
        mock_service = AsyncMock()
        mock_service.authenticate_user.return_value = None
        mock_get_service.return_value = mock_service
        
        login_data = {
            "email": "test@example.com",
            "password": "wrongpassword"
        }
        
        response = client.post("/api/v1/auth/login", json=login_data)
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert "Incorrect email or password" in response.json()["detail"]

    def test_login_invalid_data(self, client):
        """Test login with invalid data format"""
        login_data = {
            "email": "invalid-email",
            "password": ""
        }
        
        response = client.post("/api/v1/auth/login", json=login_data)
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    @patch('app.routers.auth.get_user_service')
    def test_forgot_password_success(self, mock_get_service, client):
        """Test forgot password success"""
        mock_service = AsyncMock()
        mock_service.send_password_reset_email.return_value = None
        mock_get_service.return_value = mock_service
        
        email_data = {"email": "test@example.com"}
        
        response = client.post("/api/v1/auth/forgot-password", json=email_data)
        
        assert response.status_code == status.HTTP_200_OK
        assert "Password reset email sent successfully" in response.json()["message"]

    @patch('app.routers.auth.get_user_service')
    def test_forgot_password_user_not_found(self, mock_get_service, client):
        """Test forgot password with non-existent user"""
        mock_service = AsyncMock()
        mock_service.send_password_reset_email.side_effect = ValueError("User not found")
        mock_get_service.return_value = mock_service
        
        email_data = {"email": "notfound@example.com"}
        
        response = client.post("/api/v1/auth/forgot-password", json=email_data)
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "User not found" in response.json()["detail"]

    @patch('app.routers.auth.get_user_service')
    def test_reset_password_success(self, mock_get_service, client):
        """Test password reset success"""
        mock_service = AsyncMock()
        mock_service.reset_password.return_value = None
        mock_get_service.return_value = mock_service
        
        reset_data = {
            "token": "valid.reset.token",
            "new_password": "newpassword123"
        }
        
        response = client.post("/api/v1/auth/reset-password", json=reset_data)
        
        assert response.status_code == status.HTTP_200_OK
        assert "Password reset successfully" in response.json()["message"]

    @patch('app.routers.auth.get_user_service')
    def test_reset_password_invalid_token(self, mock_get_service, client):
        """Test password reset with invalid token"""
        mock_service = AsyncMock()
        mock_service.reset_password.side_effect = ValueError("Invalid or expired reset token")
        mock_get_service.return_value = mock_service
        
        reset_data = {
            "token": "invalid.token",
            "new_password": "newpassword123"
        }
        
        response = client.post("/api/v1/auth/reset-password", json=reset_data)
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "Invalid or expired reset token" in response.json()["detail"]

    @patch('app.routers.auth.get_user_service')
    def test_verify_email_success(self, mock_get_service, client):
        """Test email verification success"""
        mock_service = AsyncMock()
        mock_service.verify_email.return_value = None
        mock_get_service.return_value = mock_service
        
        verification_data = {"token": "valid.verification.token"}
        
        response = client.post("/api/v1/auth/verify-email", json=verification_data)
        
        assert response.status_code == status.HTTP_200_OK
        assert "Email verified successfully" in response.json()["message"]

    @patch('app.routers.auth.get_user_service')
    def test_verify_email_invalid_token(self, mock_get_service, client):
        """Test email verification with invalid token"""
        mock_service = AsyncMock()
        mock_service.verify_email.side_effect = ValueError("Invalid or expired verification token")
        mock_get_service.return_value = mock_service
        
        verification_data = {"token": "invalid.token"}
        
        response = client.post("/api/v1/auth/verify-email", json=verification_data)
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "Invalid or expired verification token" in response.json()["detail"]

    @patch('app.routers.auth.get_current_user')
    def test_get_current_user_info_success(self, mock_get_current_user, client, mock_user_response):
        """Test getting current user info"""
        mock_get_current_user.return_value = mock_user_response
        
        response = client.get("/api/v1/auth/me", headers={"Authorization": "Bearer valid.token"})
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["email"] == "test@example.com"
        assert data["username"] == "testuser"

    def test_get_current_user_info_no_token(self, client):
        """Test getting current user info without token"""
        response = client.get("/api/v1/auth/me")
        
        assert response.status_code == status.HTTP_403_FORBIDDEN

    @patch('app.routers.auth.get_current_user')
    def test_verify_token_success(self, mock_get_current_user, client, mock_user_response):
        """Test token verification success"""
        mock_get_current_user.return_value = mock_user_response
        
        response = client.get("/api/v1/auth/verify", headers={"Authorization": "Bearer valid.token"})
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["valid"] is True
        assert data["user_id"] == mock_user_response.id

    def test_verify_token_invalid(self, client):
        """Test token verification with invalid token"""
        response = client.get("/api/v1/auth/verify", headers={"Authorization": "Bearer invalid.token"})
        
        # This should fail due to token verification
        assert response.status_code in [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN]

    @patch('app.routers.auth.get_user_service')
    def test_resend_verification_success(self, mock_get_service, client):
        """Test resend verification email success"""
        mock_service = AsyncMock()
        mock_service.resend_verification_email.return_value = None
        mock_get_service.return_value = mock_service
        
        email_data = {"email": "test@example.com"}
        
        response = client.post("/api/v1/auth/resend-verification", json=email_data)
        
        assert response.status_code == status.HTTP_200_OK
        assert "Verification email sent successfully" in response.json()["message"]

    @patch('app.routers.auth.get_user_service')
    def test_database_connection_error(self, mock_get_service, client):
        """Test behavior when database connection fails"""
        # Mock database connection failure
        mock_get_service.side_effect = Exception("Database connection not available")
        
        user_data = {
            "email": "test@example.com",
            "username": "testuser",
            "password": "testpassword123"
        }
        
        response = client.post("/api/v1/auth/register", json=user_data)
        
        # Should return 500 error for database connection issues
        assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR