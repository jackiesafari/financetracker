import pytest
from datetime import datetime, timedelta
from app.utils.auth import (
    verify_password, 
    get_password_hash, 
    create_access_token, 
    verify_token
)
from fastapi import HTTPException


class TestAuthUtils:
    """Test authentication utilities"""

    def test_password_hashing(self):
        """Test password hashing and verification"""
        password = "testpassword123"
        
        # Hash password
        hashed = get_password_hash(password)
        
        # Verify correct password
        assert verify_password(password, hashed) is True
        
        # Verify incorrect password
        assert verify_password("wrongpassword", hashed) is False
    
    def test_password_hash_unique(self):
        """Test that same password produces different hashes"""
        password = "testpassword123"
        
        hash1 = get_password_hash(password)
        hash2 = get_password_hash(password)
        
        # Hashes should be different due to salt
        assert hash1 != hash2
        
        # But both should verify correctly
        assert verify_password(password, hash1) is True
        assert verify_password(password, hash2) is True

    def test_create_access_token(self):
        """Test JWT token creation"""
        data = {"sub": "user123"}
        
        token = create_access_token(data)
        
        assert isinstance(token, str)
        assert len(token) > 0

    def test_create_access_token_with_expiry(self):
        """Test JWT token creation with custom expiry"""
        data = {"sub": "user123"}
        expires_delta = timedelta(minutes=60)
        
        token = create_access_token(data, expires_delta)
        
        assert isinstance(token, str)
        assert len(token) > 0

    def test_verify_token_success(self):
        """Test successful token verification"""
        data = {"sub": "user123"}
        token = create_access_token(data)
        
        payload = verify_token(token)
        
        assert payload["sub"] == "user123"
        assert "exp" in payload

    def test_verify_token_invalid(self):
        """Test token verification with invalid token"""
        with pytest.raises(HTTPException) as exc_info:
            verify_token("invalid.token.here")
        
        assert exc_info.value.status_code == 401
        assert "Could not validate credentials" in str(exc_info.value.detail)

    def test_verify_token_missing_sub(self):
        """Test token verification with missing sub claim"""
        data = {"user": "user123"}  # Wrong key
        token = create_access_token(data)
        
        with pytest.raises(HTTPException) as exc_info:
            verify_token(token)
        
        assert exc_info.value.status_code == 401

    def test_verify_token_expired(self):
        """Test token verification with expired token"""
        data = {"sub": "user123"}
        # Create token that expires immediately
        expires_delta = timedelta(seconds=-1)
        token = create_access_token(data, expires_delta)
        
        with pytest.raises(HTTPException) as exc_info:
            verify_token(token)
        
        assert exc_info.value.status_code == 401

    def test_token_roundtrip(self):
        """Test full token creation and verification roundtrip"""
        original_data = {
            "sub": "user123",
            "username": "testuser",
            "email": "test@example.com"
        }
        
        token = create_access_token(original_data)
        payload = verify_token(token)
        
        # Check that original data is preserved
        assert payload["sub"] == original_data["sub"]
        assert payload["username"] == original_data["username"] 
        assert payload["email"] == original_data["email"]
        assert "exp" in payload