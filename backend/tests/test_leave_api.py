"""
휴가 API 엔드포인트 통합 테스트.

검증 대상:
  - POST   /api/leave/request      : 휴가 신청 (연차/반차/병가)
  - GET    /api/leave/my           : 내 신청 목록
  - GET    /api/leave/my/balance   : 연차 잔여 조회
  - GET    /api/leave/calc-days    : 영업일 수 미리보기
  - DELETE /api/leave/{id}         : 신청 취소
  - GET    /api/leave/admin/all    : 전체 목록 (관리자)
  - PATCH  /api/leave/admin/{id}/approve : 승인 (관리자)
  - PATCH  /api/leave/admin/{id}/reject  : 반려 (관리자)
  - PATCH  /api/leave/admin/balance/{uid}: 연차 수동 조정 (관리자)
"""
import pytest


class TestCalcDays:
    """영업일 수 미리보기 (인증 불필요)."""

    def test_weekday_range(self, client, user_headers):
        res = client.get(
            "/api/leave/calc-days",
            params={"start": "2026-07-13", "end": "2026-07-17", "leave_type": "ANNUAL"},
            headers=user_headers,
        )
        assert res.status_code == 200
        assert res.json()["days"] == 5.0

    def test_half_day_always_0_5(self, client, user_headers):
        res = client.get(
            "/api/leave/calc-days",
            params={"start": "2026-07-15", "end": "2026-07-15", "leave_type": "HALF_AM"},
            headers=user_headers,
        )
        assert res.status_code == 200
        assert res.json()["days"] == 0.5

    def test_weekend_only_returns_0(self, client, user_headers):
        # 토~일
        res = client.get(
            "/api/leave/calc-days",
            params={"start": "2026-07-11", "end": "2026-07-12", "leave_type": "ANNUAL"},
            headers=user_headers,
        )
        assert res.status_code == 200
        assert res.json()["days"] == 0.0


class TestLeaveBalance:
    def test_balance_returned(self, client, user_headers, setup_db):
        res = client.get("/api/leave/my/balance", headers=user_headers)
        assert res.status_code == 200
        data = res.json()
        assert "total_days" in data
        assert "used_days" in data
        assert "remaining_days" in data
        assert data["remaining_days"] == data["total_days"] - data["used_days"]

    def test_balance_year_param(self, client, user_headers, setup_db):
        res = client.get("/api/leave/my/balance", params={"year": 2026}, headers=user_headers)
        assert res.status_code == 200
        assert res.json()["year"] == 2026


class TestLeaveRequest:
    def test_create_annual_leave(self, client, user_headers, setup_db):
        res = client.post("/api/leave/request", json={
            "leave_type": "ANNUAL",
            "start_date": "2026-08-03",
            "end_date": "2026-08-03",
            "reason": "개인 사유",
        }, headers=user_headers)
        assert res.status_code == 200
        data = res.json()
        assert data["leave_type"] == "ANNUAL"
        assert data["status"] == "PENDING"
        assert data["days"] == 1.0

    def test_create_half_day(self, client, user_headers, setup_db):
        res = client.post("/api/leave/request", json={
            "leave_type": "HALF_AM",
            "start_date": "2026-08-04",
            "end_date": "2026-08-04",
            "reason": "오전 반차",
        }, headers=user_headers)
        assert res.status_code == 200
        assert res.json()["days"] == 0.5

    def test_create_sick_leave(self, client, user_headers, setup_db):
        res = client.post("/api/leave/request", json={
            "leave_type": "SICK",
            "start_date": "2026-08-05",
            "end_date": "2026-08-05",
            "reason": "몸이 안 좋아서",
        }, headers=user_headers)
        assert res.status_code == 200
        assert res.json()["leave_type"] == "SICK"

    def test_weekend_only_rejected(self, client, user_headers, setup_db):
        # 토~일 범위는 영업일 0 → 400
        res = client.post("/api/leave/request", json={
            "leave_type": "ANNUAL",
            "start_date": "2026-08-08",
            "end_date": "2026-08-09",
            "reason": "주말 신청",
        }, headers=user_headers)
        assert res.status_code == 400

    def test_end_before_start_rejected(self, client, user_headers, setup_db):
        res = client.post("/api/leave/request", json={
            "leave_type": "ANNUAL",
            "start_date": "2026-08-10",
            "end_date": "2026-08-07",
            "reason": "날짜 역순",
        }, headers=user_headers)
        assert res.status_code == 400


class TestMyLeaves:
    def test_get_my_leaves_list(self, client, user_headers, setup_db):
        res = client.get("/api/leave/my", headers=user_headers)
        assert res.status_code == 200
        assert isinstance(res.json(), list)

    def test_get_my_approved(self, client, user_headers, setup_db):
        res = client.get("/api/leave/my/approved", headers=user_headers)
        assert res.status_code == 200
        assert isinstance(res.json(), list)


class TestAdminLeave:
    def test_admin_get_all_requires_admin(self, client, user_headers, setup_db):
        # 일반 직원은 403
        res = client.get("/api/leave/admin/all", headers=user_headers)
        assert res.status_code == 403

    def test_admin_get_all(self, client, admin_headers, setup_db):
        res = client.get("/api/leave/admin/all", headers=admin_headers)
        assert res.status_code == 200
        assert isinstance(res.json(), list)

    def test_admin_approve_then_reject_not_allowed(self, client, admin_headers, user_headers, setup_db):
        # 신청 생성
        create_res = client.post("/api/leave/request", json={
            "leave_type": "ANNUAL",
            "start_date": "2026-09-01",
            "end_date": "2026-09-01",
            "reason": "승인 테스트",
        }, headers=user_headers)
        assert create_res.status_code == 200
        leave_id = create_res.json()["id"]

        # 승인
        approve_res = client.patch(
            f"/api/leave/admin/{leave_id}/approve",
            json={"admin_comment": "승인합니다."},
            headers=admin_headers,
        )
        assert approve_res.status_code == 200
        assert approve_res.json()["status"] == "APPROVED"

        # 승인된 건을 다시 반려 시도 → 400
        reject_res = client.patch(
            f"/api/leave/admin/{leave_id}/reject",
            json={"admin_comment": "취소"},
            headers=admin_headers,
        )
        assert reject_res.status_code == 400

    def test_admin_reject(self, client, admin_headers, user_headers, setup_db):
        # 신청 생성
        create_res = client.post("/api/leave/request", json={
            "leave_type": "ANNUAL",
            "start_date": "2026-09-02",
            "end_date": "2026-09-02",
            "reason": "반려 테스트",
        }, headers=user_headers)
        assert create_res.status_code == 200
        leave_id = create_res.json()["id"]

        # 반려
        res = client.patch(
            f"/api/leave/admin/{leave_id}/reject",
            json={"admin_comment": "반려합니다."},
            headers=admin_headers,
        )
        assert res.status_code == 200
        assert res.json()["status"] == "REJECTED"

    def test_admin_balance_adjust(self, client, admin_headers, setup_db):
        user_id = 100  # TEST_USER_ID
        res = client.patch(
            f"/api/leave/admin/balance/{user_id}",
            params={"year": 2026},
            json={"total_days": 20.0},
            headers=admin_headers,
        )
        assert res.status_code == 200
        assert res.json()["total_days"] == 20.0

    def test_admin_get_all_balances(self, client, admin_headers, setup_db):
        res = client.get("/api/leave/admin/balances", params={"year": 2026}, headers=admin_headers)
        assert res.status_code == 200
        assert isinstance(res.json(), list)


class TestCancelLeave:
    def test_cancel_pending_leave(self, client, user_headers, setup_db):
        # 신청
        create_res = client.post("/api/leave/request", json={
            "leave_type": "SICK",
            "start_date": "2026-10-01",
            "end_date": "2026-10-01",
            "reason": "취소 테스트",
        }, headers=user_headers)
        assert create_res.status_code == 200
        leave_id = create_res.json()["id"]

        # 취소
        cancel_res = client.delete(f"/api/leave/{leave_id}", headers=user_headers)
        assert cancel_res.status_code == 200

    def test_cancel_nonexistent_leave(self, client, user_headers, setup_db):
        res = client.delete("/api/leave/99999", headers=user_headers)
        assert res.status_code == 404
