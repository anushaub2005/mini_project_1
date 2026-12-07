"""
Tests for Authentication Endpoints
Covers: login, register, /api/auth/me
"""

import pytest
import httpx

BASE_URL = "http://localhost:8000"


class TestLogin:
    """POST /api/auth/login"""

    def test_login_success_admin(self):
        """Successful login with admin credentials returns 200 and access_token."""
        response = httpx.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": "admin@demandcast.com", "password": "Admin@123"},
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert len(data["access_token"]) > 10

    def test_login_wrong_password(self):
        """Login with wrong password returns 401."""
        response = httpx.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": "admin@demandcast.com", "password": "WrongPassword!"},
        )
        assert response.status_code == 401

    def test_login_nonexistent_email(self):
        """Login with nonexistent email returns 401."""
        response = httpx.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": "nobody@nowhere.com", "password": "SomePass@1"},
        )
        assert response.status_code == 401

    def test_login_missing_email_field(self):
        """Login without email field returns 422."""
        response = httpx.post(
            f"{BASE_URL}/api/auth/login",
            json={"password": "Admin@123"},
        )
        assert response.status_code == 422

    def test_login_missing_password_field(self):
        """Login without password field returns 422."""
        response = httpx.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": "admin@demandcast.com"},
        )
        assert response.status_code == 422


class TestMe:
    """GET /api/auth/me"""

    def test_me_with_valid_token(self, auth_headers):
        """GET /api/auth/me with valid token returns user data."""
        response = httpx.get(f"{BASE_URL}/api/auth/me", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "id" in data
        assert "email" in data
        assert data["email"] == "admin@demandcast.com"
        assert "is_active" in data
        assert "is_admin" in data

    def test_me_without_token(self):
        """GET /api/auth/me without token returns 401."""
        response = httpx.get(f"{BASE_URL}/api/auth/me")
        assert response.status_code == 401

    def test_me_with_invalid_token(self):
        """GET /api/auth/me with invalid token returns 401."""
        bad_headers = {"Authorization": "Bearer this.is.not.a.valid.jwt.token"}
        response = httpx.get(f"{BASE_URL}/api/auth/me", headers=bad_headers)
        assert response.status_code == 401


class TestRegister:
    """POST /api/auth/register"""

    def test_register_new_user(self):
        """POST /api/auth/register creates a new user and returns 201 or 200."""
        import time
        unique_email = f"testuser_{int(time.time())}@demandcast.com"
        response = httpx.post(
            f"{BASE_URL}/api/auth/register",
            json={
                "email": unique_email,
                "password": "TestPass@123",
                "username": "testuser",
            },
        )
        # Accept 200 or 201
        assert response.status_code in (200, 201)
        data = response.json()
        # Should return token or user object
        assert "access_token" in data or "email" in data

    def test_register_duplicate_email(self):
        """Registering with an existing email returns 400 or 409."""
        response = httpx.post(
            f"{BASE_URL}/api/auth/register",
            json={
                "email": "admin@demandcast.com",
                "password": "Admin@123",
                "username": "admin2",
            },
        )
        assert response.status_code in (400, 409)
