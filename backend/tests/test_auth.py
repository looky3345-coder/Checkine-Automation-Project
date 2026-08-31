"""
인증 API 테스트.

검증 대상:
  - POST /api/auth/login/local: 로컬 로그인 성공/실패
  - POST /api/auth/refresh: 토큰 갱신
"""
import pytest
from utils.security import create_refresh_token

TEST_USER_ID = 100
TEST_BRANCH = "br_test"


class TestLocalLogin:
    def test_login_success(self, client, setup_db):
        res = client.post("/api/auth/login/local", json={
            "email": "testuser@example.com",
            "password": "testpass123",
        })
        assert res.status_code == 200
        data = res.json()
        assert data["message"] == "로그인 성공"
        assert "token" in data
        assert "refresh_token" in data
        assert data["email"] == "testuser@example.com"

    def test_login_wrong_password(self, client, setup_db):
        res = client.post("/api/auth/login/local", json={
            "email": "testuser@example.com",
            "password": "wrongpassword",
        })
        assert res.status_code == 401

    def test_login_unknown_email(self, client, setup_db):
        res = client.post("/api/auth/login/local", json={
            "email": "nobody@example.com",
            "password": "testpass123",
        })
        assert res.status_code == 401

    def test_login_returns_role(self, client, setup_db):
        res = client.post("/api/auth/login/local", json={
            "email": "testadmin@example.com",
            "password": "adminpass123",
        })
        assert res.status_code == 200
        assert res.json()["role"] == "ADMIN"


class TestRefreshToken:
    def test_refresh_success(self, client, setup_db):
        refresh = create_refresh_token(TEST_USER_ID, TEST_BRANCH)
        res = client.post("/api/auth/refresh", json={"refresh_token": refresh})
        assert res.status_code == 200
        assert "token" in res.json()

    def test_refresh_with_access_token_fails(self, client, user_token, setup_db):
        # access token을 refresh endpoint에 쓰면 거부
        res = client.post("/api/auth/refresh", json={"refresh_token": user_token})
        assert res.status_code == 401

    def test_refresh_with_garbage_fails(self, client, setup_db):
        res = client.post("/api/auth/refresh", json={"refresh_token": "notavalidtoken"})
        assert res.status_code == 401


class TestProtectedRoute:
    def test_no_token_returns_401(self, client):
        res = client.get("/api/leave/my")
        assert res.status_code == 401

    def test_invalid_token_returns_401(self, client):
        res = client.get("/api/leave/my", headers={"Authorization": "Bearer garbage"})
        assert res.status_code == 401

    def test_valid_token_passes_middleware(self, client, user_headers, setup_db):
        res = client.get("/api/leave/my", headers=user_headers)
        # 인증은 통과, 결과는 빈 리스트이거나 데이터
        assert res.status_code == 200
