from fastapi.testclient import TestClient
from main import app
import pytest
import os
import psycopg2
import httpx
from httpx import ASGITransport
import asyncio

client = TestClient(app)

@pytest.fixture(autouse=True)
def clear_db():
    """Automatically clear the database before each test"""
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        user=os.getenv("DB_USER", "user"),
        password=os.getenv("DB_PASSWORD", "password"),
        dbname=os.getenv("DB_NAME", "app"),
    )
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM users")
        conn.commit()
    finally:
        conn.close()

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "OK"}

def test_create_user():
    user_data = {
        "email": "test@example.com",
        "password": "testpassword"
    }

    response = client.post("/users", json=user_data)
    assert response.status_code == 200
    assert "id" in response.json()
    assert response.json()["email"] == user_data["email"]

def test_create_duplicate_user():
    user_data = {
        "email": "test2@example.com",
        "password": "testpassword"
    }

    # Create the user first
    response = client.post("/users", json=user_data)
    assert response.status_code == 200

    # Try to create the same user again
    response = client.post("/users", json=user_data)
    assert response.status_code == 400
    assert response.json()["detail"] == "User already exists"

def test_list_users():
    response = client.get("/users")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

async def test_list_users_with_search():
    # Create a few users using async client
    user1 = {"email": "alice@example.com", "password": "password1"}
    user2 = {"email": "bob@example.com", "password": "password2"}
    user3 = {"email": "charlie@test.com", "password": "password3"}

    transport = ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as ac:
        # Ensure users are created successfully
        r1 = await ac.post("/users", json=user1)
        assert r1.status_code == 200, f"Failed to create user1: {r1.text}"
        
        r2 = await ac.post("/users", json=user2)
        assert r2.status_code == 200, f"Failed to create user2: {r2.text}"
        
        r3 = await ac.post("/users", json=user3)
        assert r3.status_code == 200, f"Failed to create user3: {r3.text}"

        # Search for users with "example" in their email
        response = await ac.get("/users", params={"search": "example"})
        assert response.status_code == 200, f"Search failed: {response.text}"
        
        users = response.json()
        assert len(users) == 2, f"Expected 2 users, got {len(users)}: {users}"

        # Verify that all returned users have "example" in their email
        for user in users:
            assert "example" in user["email"]
