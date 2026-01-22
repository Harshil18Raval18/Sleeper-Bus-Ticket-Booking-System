"""
Setup Verification Tests

These tests verify that the basic project setup is working correctly.
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.config import settings
from app.utils.validators import validate_email, validate_phone
from app.utils.date_utils import is_future_date, calculate_days_until
from datetime import date, timedelta


class TestProjectSetup:
    """Test basic project setup and configuration"""
    
    def test_settings_loaded(self):
        """Test that settings are loaded correctly"""
        assert settings.app_name == "Sleeper Bus Booking System"
        assert settings.app_version == "1.0.0"
        assert settings.api_prefix == "/api"
    
    def test_app_creation(self):
        """Test that FastAPI app is created successfully"""
        assert app is not None
        assert app.title == settings.app_name
        assert app.version == settings.app_version


class TestAPIEndpoints:
    """Test basic API endpoints"""
    
    def test_root_endpoint(self, client: TestClient):
        """Test root endpoint returns correct response"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == settings.app_name
        assert data["version"] == settings.app_version
        assert data["status"] == "running"
    
    def test_health_endpoint(self, client: TestClient):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "database" in data
        assert "cache" in data


class TestValidators:
    """Test validation utility functions"""
    
    def test_validate_email_valid(self):
        """Test email validation with valid emails"""
        assert validate_email("user@example.com") is True
        assert validate_email("test.user@domain.co.in") is True
        assert validate_email("name+tag@company.org") is True
    
    def test_validate_email_invalid(self):
        """Test email validation with invalid emails"""
        assert validate_email("invalid") is False
        assert validate_email("@example.com") is False
        assert validate_email("user@") is False
        assert validate_email("user @example.com") is False
    
    def test_validate_phone_valid(self):
        """Test phone validation with valid Indian phone numbers"""
        assert validate_phone("9876543210") is True
        assert validate_phone("+919876543210") is True
        assert validate_phone("919876543210") is True
        assert validate_phone("98765 43210") is True
    
    def test_validate_phone_invalid(self):
        """Test phone validation with invalid phone numbers"""
        assert validate_phone("123456789") is False  # Too short
        assert validate_phone("1234567890") is False  # Doesn't start with 6-9
        assert validate_phone("abcdefghij") is False  # Not numeric


class TestDateUtils:
    """Test date utility functions"""
    
    def test_is_future_date(self):
        """Test future date validation"""
        tomorrow = date.today() + timedelta(days=1)
        yesterday = date.today() - timedelta(days=1)
        
        assert is_future_date(tomorrow) is True
        assert is_future_date(yesterday) is False
        assert is_future_date(date.today()) is False
    
    def test_calculate_days_until(self):
        """Test days until calculation"""
        tomorrow = date.today() + timedelta(days=1)
        next_week = date.today() + timedelta(days=7)
        yesterday = date.today() - timedelta(days=1)
        
        assert calculate_days_until(tomorrow) == 1
        assert calculate_days_until(next_week) == 7
        assert calculate_days_until(yesterday) == -1
