import pytest
from pydantic import ValidationError
from datetime import datetime
from app.models.user import (
    User, UserCreate, UserLogin, UserResponse, 
    Token, ForgotPassword, ResetPassword, EmailVerification
)


class TestUserModels:
    """Test user data models"""

    def test_user_create_valid(self):
        """Test UserCreate with valid data"""
        user_data = UserCreate(
            email="test@example.com",
            username="testuser",
            password="testpassword123"
        )
        
        assert user_data.email == "test@example.com"
        assert user_data.username == "testuser"
        assert user_data.password == "testpassword123"

    def test_user_create_invalid_email(self):
        """Test UserCreate with invalid email"""
        with pytest.raises(ValidationError):
            UserCreate(
                email="invalid-email",
                username="testuser", 
                password="testpassword123"
            )

    def test_user_create_empty_fields(self):
        """Test UserCreate with empty fields"""
        with pytest.raises(ValidationError):
            UserCreate(
                email="",
                username="",
                password=""
            )

    def test_user_login_valid(self):
        """Test UserLogin with valid data"""
        login_data = UserLogin(
            email="test@example.com",
            password="testpassword123"
        )
        
        assert login_data.email == "test@example.com"
        assert login_data.password == "testpassword123"

    def test_user_login_invalid_email(self):
        """Test UserLogin with invalid email"""
        with pytest.raises(ValidationError):
            UserLogin(
                email="invalid-email",
                password="testpassword123"
            )

    def test_user_response_valid(self):
        """Test UserResponse with valid data"""
        user_response = UserResponse(
            id="60f1b5b5e4b0f5b5e4b0f5b5",
            email="test@example.com",
            username="testuser",
            is_active=True,
            is_verified=False,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        assert user_response.id == "60f1b5b5e4b0f5b5e4b0f5b5"
        assert user_response.email == "test@example.com"
        assert user_response.username == "testuser"
        assert user_response.is_active is True
        assert user_response.is_verified is False

    def test_user_response_missing_required_fields(self):
        """Test UserResponse with missing required fields"""
        with pytest.raises(ValidationError):
            UserResponse(
                email="test@example.com",
                username="testuser"
                # Missing id, is_active, is_verified, created_at, updated_at
            )

    def test_user_model_with_id_alias(self):
        """Test User model with _id alias"""
        user = User(
            _id="60f1b5b5e4b0f5b5e4b0f5b5",
            email="test@example.com",
            username="testuser",
            password_hash="hashed_password",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        # Test that _id is mapped to id
        assert user.id == "60f1b5b5e4b0f5b5e4b0f5b5"

    def test_token_model(self):
        """Test Token model"""
        user_response = UserResponse(
            id="60f1b5b5e4b0f5b5e4b0f5b5",
            email="test@example.com",
            username="testuser",
            is_active=True,
            is_verified=False,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        token = Token(
            access_token="jwt.token.here",
            user=user_response
        )
        
        assert token.access_token == "jwt.token.here"
        assert token.token_type == "bearer"
        assert token.user.id == user_response.id

    def test_forgot_password_model(self):
        """Test ForgotPassword model"""
        forgot_password = ForgotPassword(email="test@example.com")
        assert forgot_password.email == "test@example.com"
        
        with pytest.raises(ValidationError):
            ForgotPassword(email="invalid-email")

    def test_reset_password_model(self):
        """Test ResetPassword model"""
        reset_password = ResetPassword(
            token="reset.token.here",
            new_password="newpassword123"
        )
        
        assert reset_password.token == "reset.token.here"
        assert reset_password.new_password == "newpassword123"

    def test_email_verification_model(self):
        """Test EmailVerification model"""
        verification = EmailVerification(token="verification.token.here")
        assert verification.token == "verification.token.here"

    def test_user_response_id_field_issue(self):
        """Test the specific ID field issue mentioned"""
        # This test specifically checks for the ID field mismatch issue
        user_data = {
            "_id": "60f1b5b5e4b0f5b5e4b0f5b5",
            "email": "test@example.com",
            "username": "testuser",
            "password_hash": "hashed_password",
            "is_active": True,
            "is_verified": False,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        # Test User model (has alias)
        user = User(**user_data)
        assert user.id == "60f1b5b5e4b0f5b5e4b0f5b5"
        
        # Test UserResponse model (no alias, requires explicit id)
        user_response_data = user_data.copy()
        user_response_data["id"] = user_response_data.pop("_id")
        del user_response_data["password_hash"]  # UserResponse doesn't have password_hash
        
        user_response = UserResponse(**user_response_data)
        assert user_response.id == "60f1b5b5e4b0f5b5e4b0f5b5"

    def test_user_response_creation_from_mongodb_document(self):
        """Test creating UserResponse from MongoDB document (simulating the issue)"""
        # Simulating what happens in UserService
        mongo_doc = {
            "_id": "60f1b5b5e4b0f5b5e4b0f5b5",
            "email": "test@example.com", 
            "username": "testuser",
            "password_hash": "hashed_password",
            "is_active": True,
            "is_verified": False,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        # This is what UserService currently does - convert _id to id
        mongo_doc["id"] = str(mongo_doc["_id"])
        
        # Remove fields not in UserResponse
        user_response_data = {k: v for k, v in mongo_doc.items() 
                             if k in UserResponse.model_fields}
        
        user_response = UserResponse(**user_response_data)
        assert user_response.id == "60f1b5b5e4b0f5b5e4b0f5b5"