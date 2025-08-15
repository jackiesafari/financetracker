import pytest
from unittest.mock import AsyncMock, patch
from datetime import datetime, timedelta
from bson import ObjectId
from app.services.user_service import UserService
from app.models.user import UserCreate, UserResponse
import secrets


@pytest.mark.asyncio
class TestUserService:
    """Test UserService functionality"""

    async def test_create_user_success(self, user_service, sample_user_data):
        """Test successful user creation"""
        with patch.object(user_service, 'send_verification_email') as mock_email:
            user = user_service.create_user(sample_user_data)
            
            assert isinstance(user, UserResponse)
            assert user.email == sample_user_data.email
            assert user.username == sample_user_data.username
            assert user.is_active is True
            assert user.is_verified is False
            assert hasattr(user, 'id')
            assert user.id is not None
            mock_email.assert_called_once_with(sample_user_data.email)

    async def test_create_user_duplicate_email(self, user_service, sample_user_data):
        """Test user creation with duplicate email"""
        with patch.object(user_service, 'send_verification_email', new=AsyncMock()):
            # Create first user
            await user_service.create_user(sample_user_data)
            
            # Try to create user with same email
            with pytest.raises(ValueError, match="User with this email already exists"):
                await user_service.create_user(sample_user_data)

    async def test_create_user_duplicate_username(self, user_service, sample_user_data, sample_user_data_2):
        """Test user creation with duplicate username"""
        with patch.object(user_service, 'send_verification_email', new=AsyncMock()):
            # Create first user
            await user_service.create_user(sample_user_data)
            
            # Try to create user with same username
            duplicate_username_data = UserCreate(
                email=sample_user_data_2.email,
                username=sample_user_data.username,  # Same username
                password=sample_user_data_2.password
            )
            
            with pytest.raises(ValueError, match="Username already taken"):
                await user_service.create_user(duplicate_username_data)

    async def test_authenticate_user_success(self, user_service, sample_user_data):
        """Test successful user authentication"""
        with patch.object(user_service, 'send_verification_email', new=AsyncMock()):
            # Create user first
            created_user = await user_service.create_user(sample_user_data)
            
            # Authenticate user
            auth_user = await user_service.authenticate_user(
                sample_user_data.email, 
                sample_user_data.password
            )
            
            assert auth_user is not None
            assert auth_user.email == created_user.email
            assert auth_user.id == created_user.id

    async def test_authenticate_user_wrong_email(self, user_service, sample_user_data):
        """Test authentication with wrong email"""
        with patch.object(user_service, 'send_verification_email', new=AsyncMock()):
            await user_service.create_user(sample_user_data)
            
            auth_user = await user_service.authenticate_user(
                "wrong@example.com", 
                sample_user_data.password
            )
            
            assert auth_user is None

    async def test_authenticate_user_wrong_password(self, user_service, sample_user_data):
        """Test authentication with wrong password"""
        with patch.object(user_service, 'send_verification_email', new=AsyncMock()):
            await user_service.create_user(sample_user_data)
            
            auth_user = await user_service.authenticate_user(
                sample_user_data.email, 
                "wrongpassword"
            )
            
            assert auth_user is None

    async def test_get_user_by_id_success(self, user_service, sample_user_data):
        """Test getting user by ID"""
        with patch.object(user_service, 'send_verification_email', new=AsyncMock()):
            created_user = await user_service.create_user(sample_user_data)
            
            retrieved_user = await user_service.get_user_by_id(created_user.id)
            
            assert retrieved_user is not None
            assert retrieved_user.id == created_user.id
            assert retrieved_user.email == created_user.email

    async def test_get_user_by_id_not_found(self, user_service):
        """Test getting user by non-existent ID"""
        fake_id = str(ObjectId())
        user = await user_service.get_user_by_id(fake_id)
        assert user is None

    async def test_get_user_by_id_invalid_id(self, user_service):
        """Test getting user by invalid ID format"""
        user = await user_service.get_user_by_id("invalid-id")
        assert user is None

    async def test_get_user_by_email_success(self, user_service, sample_user_data):
        """Test getting user by email"""
        with patch.object(user_service, 'send_verification_email', new=AsyncMock()):
            created_user = await user_service.create_user(sample_user_data)
            
            retrieved_user = await user_service.get_user_by_email(sample_user_data.email)
            
            assert retrieved_user is not None
            assert retrieved_user.email == created_user.email
            assert retrieved_user.id == created_user.id

    async def test_get_user_by_email_not_found(self, user_service):
        """Test getting user by non-existent email"""
        user = await user_service.get_user_by_email("notfound@example.com")
        assert user is None

    async def test_verify_email_success(self, user_service, sample_user_data):
        """Test email verification success"""
        with patch.object(user_service, 'send_verification_email', new=AsyncMock()):
            await user_service.create_user(sample_user_data)
            
            # Create a verification token manually with future expiry
            token = secrets.token_urlsafe(32)
            user_service.tokens_collection.insert_one({
                "email": sample_user_data.email,
                "token": token,
                "type": "email_verification",
                "expires_at": datetime.utcnow() + timedelta(hours=1),
                "created_at": datetime.utcnow()
            })
            
            # Verify email
            user_service.verify_email(token)
            
            # Check if user is verified
            user = user_service.get_user_by_email(sample_user_data.email)
            assert user.is_verified is True

    async def test_verify_email_invalid_token(self, user_service):
        """Test email verification with invalid token"""
        with pytest.raises(ValueError, match="Invalid or expired verification token"):
            await user_service.verify_email("invalid-token")

    async def test_send_password_reset_email_success(self, user_service, sample_user_data):
        """Test sending password reset email"""
        with patch.object(user_service, 'send_verification_email', new=AsyncMock()):
            await user_service.create_user(sample_user_data)
            
            # Should not raise exception
            await user_service.send_password_reset_email(sample_user_data.email)
            
            # Check token was created
            token_doc = user_service.tokens_collection.find_one({
                "email": sample_user_data.email,
                "type": "password_reset"
            })
            assert token_doc is not None

    async def test_send_password_reset_email_user_not_found(self, user_service):
        """Test sending password reset email for non-existent user"""
        with pytest.raises(ValueError, match="User not found"):
            await user_service.send_password_reset_email("notfound@example.com")

    async def test_reset_password_success(self, user_service, sample_user_data):
        """Test password reset success"""
        with patch.object(user_service, 'send_verification_email', new=AsyncMock()):
            await user_service.create_user(sample_user_data)
            
            # Create reset token
            await user_service.send_password_reset_email(sample_user_data.email)
            
            # Get the token
            token_doc = user_service.tokens_collection.find_one({
                "email": sample_user_data.email,
                "type": "password_reset"
            })
            
            new_password = "newpassword123"
            await user_service.reset_password(token_doc["token"], new_password)
            
            # Try to authenticate with new password
            auth_user = await user_service.authenticate_user(
                sample_user_data.email, 
                new_password
            )
            assert auth_user is not None

    async def test_reset_password_invalid_token(self, user_service):
        """Test password reset with invalid token"""
        with pytest.raises(ValueError, match="Invalid or expired reset token"):
            await user_service.reset_password("invalid-token", "newpassword123")

    async def test_resend_verification_email_success(self, user_service, sample_user_data):
        """Test resending verification email"""
        with patch.object(user_service, 'send_verification_email', new=AsyncMock()) as mock_send:
            await user_service.create_user(sample_user_data)
            
            # Resend verification
            await user_service.resend_verification_email(sample_user_data.email)
            
            # Should have been called twice (once during creation, once during resend)
            assert mock_send.call_count == 2

    async def test_resend_verification_email_user_not_found(self, user_service):
        """Test resending verification email for non-existent user"""
        with pytest.raises(ValueError, match="User not found"):
            await user_service.resend_verification_email("notfound@example.com")

    async def test_resend_verification_email_already_verified(self, user_service, sample_user_data):
        """Test resending verification email for already verified user"""
        with patch.object(user_service, 'send_verification_email', new=AsyncMock()):
            await user_service.create_user(sample_user_data)
            
            # Manually verify user
            user_service.users_collection.update_one(
                {"email": sample_user_data.email},
                {"$set": {"is_verified": True}}
            )
            
            with pytest.raises(ValueError, match="Email already verified"):
                await user_service.resend_verification_email(sample_user_data.email)