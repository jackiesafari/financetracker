import pytest
import asyncio
from pymongo import MongoClient
from mongomock import MongoClient as MockMongoClient
from app.services.user_service import UserService
from app.models.user import UserCreate
from datetime import datetime


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def mock_mongodb():
    """Mock MongoDB client for testing"""
    return MockMongoClient()


@pytest.fixture
def user_service(mock_mongodb):
    """UserService with mocked MongoDB"""
    return UserService(mock_mongodb)


@pytest.fixture
def sample_user_data():
    """Sample user data for testing"""
    return UserCreate(
        email="test@example.com",
        username="testuser",
        password="testpassword123"
    )


@pytest.fixture
def sample_user_data_2():
    """Second sample user data for testing"""
    return UserCreate(
        email="test2@example.com", 
        username="testuser2",
        password="testpassword456"
    )


@pytest.fixture
def invalid_user_data():
    """Invalid user data for testing"""
    return {
        "email": "invalid-email",
        "username": "",
        "password": "123"
    }