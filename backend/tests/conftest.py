"""
pytest 공용 픽스처 및 테스트 DB 설정.

실행 순서:
  1. 환경변수 설정 (security.py 임포트 전 필수)
  2. database 모듈 패치 → MySQL 엔진을 SQLite로 교체
  3. Firebase 목(mock) → main.py 임포트 시 init_firebase() 실패 방지
  4. app 임포트 → Base.metadata.create_all 이 SQLite 에 테이블 생성
  5. get_db 오버라이드 → 모든 엔드포인트가 SQLite 세션 사용
"""
import os
import sys
import datetime

# ── 0. sys.path 보정 ─────────────────────────────────────────────────
# Docker PYTHONPATH=/app/app 만 설정돼 있어 'app.models.base' 등을
# 찾으려면 /app/ (backend/ 루트) 도 필요함.
# 절대 경로로 강제 삽입 (pytest 가 '' 를 다른 경로로 변경할 수 있어서)
_backend_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, _backend_root)  # 중복이어도 무관, 앞에 있어야 함

# ── 1. 환경변수 (다른 임포트 전에 반드시 설정) ──────────────────────
os.environ.setdefault("SECRET_KEY", "test-secret-key-for-pytest-only")
os.environ.setdefault("DB_PASSWORD", "dummy")
os.environ.setdefault("GROQ_API_KEY", "test-groq-key-for-pytest-only")

import pytest
from unittest.mock import patch
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

# ── 2. SQLite 인메모리 DB 설정 ──────────────────────────────────────
# StaticPool: 단일 커넥션 공유 → 세션 간 데이터 유지
test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

# database 모듈을 미리 임포트하여 engine/SessionLocal 교체
import database as _db_module

_db_module.engine = test_engine
_db_module.SessionLocal = TestSessionLocal

# ── 3. Firebase 목 + app 임포트 ─────────────────────────────────────
with patch("core.firebase_config.init_firebase", return_value=None):
    from app.main import app

from app.models.base import Base
from database import get_db
from utils.security import create_access_token, get_password_hash
from models.user import User

# ── 4. SQLite 에 테이블 생성 ────────────────────────────────────────
Base.metadata.create_all(bind=test_engine)

# ── 5. get_db 의존성 오버라이드 ─────────────────────────────────────
def _override_get_db():
    db = TestSessionLocal()
    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

app.dependency_overrides[get_db] = _override_get_db

# ── 테스트 상수 ─────────────────────────────────────────────────────
TEST_BRANCH = "br_test"
TEST_USER_ID = 100
TEST_ADMIN_ID = 101


# ── 픽스처 ──────────────────────────────────────────────────────────

@pytest.fixture(scope="session")
def setup_db():
    """세션 전체에서 1회만 실행: 테스트 유저 생성."""
    db = TestSessionLocal()
    try:
        user = User(
            id=TEST_USER_ID,
            name="테스트직원",
            email="testuser@example.com",
            hashed_password=get_password_hash("testpass123"),
            auth_provider="LOCAL",
            role="USER",
            branch_id=TEST_BRANCH,
            hire_date=datetime.date(2023, 1, 1),
        )
        admin = User(
            id=TEST_ADMIN_ID,
            name="테스트관리자",
            email="testadmin@example.com",
            hashed_password=get_password_hash("adminpass123"),
            auth_provider="LOCAL",
            role="ADMIN",
            branch_id=TEST_BRANCH,
            hire_date=datetime.date(2020, 1, 1),
        )
        db.add_all([user, admin])
        db.commit()
    finally:
        db.close()
    return {"user_id": TEST_USER_ID, "admin_id": TEST_ADMIN_ID, "branch_id": TEST_BRANCH}


@pytest.fixture(scope="session")
def client():
    return TestClient(app)


@pytest.fixture
def user_token():
    return create_access_token(TEST_USER_ID, TEST_BRANCH)


@pytest.fixture
def admin_token():
    return create_access_token(TEST_ADMIN_ID, TEST_BRANCH)


@pytest.fixture
def user_headers(user_token):
    return {"Authorization": f"Bearer {user_token}"}


@pytest.fixture
def admin_headers(admin_token):
    return {"Authorization": f"Bearer {admin_token}"}
