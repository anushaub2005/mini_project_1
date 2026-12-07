"""
DemandCast Test Configuration
Shared fixtures for all test modules.
"""

import pytest
import httpx

BASE_URL = "http://localhost:8000"


@pytest.fixture(scope="session")
def auth_token():
    response = httpx.post(
        f"{BASE_URL}/api/auth/login",
        json={"email": "admin@demandcast.com", "password": "Admin@123"},
    )
    assert response.status_code == 200, f"Login failed: {response.text}"
    return response.json()["access_token"]


@pytest.fixture(scope="session")
def auth_headers(auth_token):
    return {"Authorization": f"Bearer {auth_token}"}
