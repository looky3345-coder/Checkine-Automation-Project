from fastapi import APIRouter, Depends, Header, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
import datetime

from database import get_db
from services import leave_service
from crud import crud_user
from utils.security import jwt, SECRET_KEY, ALGORITHM

router = APIRouter(prefix="/api/leave", tags=["Leave"])


def _get_user_id(authorization: str = Header(...)) -> int:
    token = authorization.split(" ")[1]
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    return int(payload.get("sub"))


def _require_admin(db: Session = Depends(get_db), user_id: int = Depends(_get_user_id)):
    user = crud_user.get_user_by_id(db, user_id)
    if not user or user.role != "ADMIN":
        from fastapi import HTTPException
        raise HTTPException(status_code=403, detail="관리자 권한이 필요합니다.")
    return user


class LeaveCreateRequest(BaseModel):
    leave_type: str
    start_date: str
    end_date: str
    reason: Optional[str] = None


class LeaveActionRequest(BaseModel):
    admin_comment: Optional[str] = None


class BalanceSetRequest(BaseModel):
    total_days: float


# ── 직원 ──────────────────────────────────────────────────

@router.post("/request")
def create_leave(body: LeaveCreateRequest, db: Session = Depends(get_db), user_id: int = Depends(_get_user_id)):
    return leave_service.create_leave_request(db, user_id, body.leave_type, body.start_date, body.end_date, body.reason)


@router.get("/my")
def get_my_leaves(db: Session = Depends(get_db), user_id: int = Depends(_get_user_id)):
    return leave_service.get_my_leave_requests(db, user_id)


@router.get("/my/approved")
def get_my_approved(db: Session = Depends(get_db), user_id: int = Depends(_get_user_id)):
    return leave_service.get_my_approved_leaves(db, user_id)


@router.get("/my/balance")
def get_my_balance(
    year: int = Query(default=None),
    db: Session = Depends(get_db),
    user_id: int = Depends(_get_user_id),
):
    y = year or datetime.date.today().year
    return leave_service.get_balance_summary(db, user_id, y)


@router.get("/calc-days")
def calc_days(start: str, end: str, leave_type: str):
    """프론트에서 신청 전 차감 일수 미리 계산"""
    s = datetime.date.fromisoformat(start)
    e = datetime.date.fromisoformat(end)
    if leave_type in ("HALF_AM", "HALF_PM"):
        return {"days": 0.5}
    return {"days": leave_service.calc_business_days(s, e)}


@router.delete("/{leave_id}")
def cancel_leave(leave_id: int, db: Session = Depends(get_db), user_id: int = Depends(_get_user_id)):
    return leave_service.cancel_leave_request(db, user_id, leave_id)


# ── 관리자 ──────────────────────────────────────────────────

@router.get("/admin/all")
def get_all_leaves(db: Session = Depends(get_db), _=Depends(_require_admin)):
    return leave_service.get_all_leave_requests(db)


@router.get("/admin/balances")
def get_all_balances(
    year: int = Query(default=None),
    db: Session = Depends(get_db),
    _=Depends(_require_admin),
):
    y = year or datetime.date.today().year
    return leave_service.get_all_balances(db, y)


@router.patch("/admin/balance/{user_id}")
def set_balance(user_id: int, body: BalanceSetRequest, year: int = Query(...), db: Session = Depends(get_db), _=Depends(_require_admin)):
    return leave_service.set_balance(db, user_id, year, body.total_days)


@router.patch("/admin/{leave_id}/approve")
def approve_leave(leave_id: int, body: LeaveActionRequest, db: Session = Depends(get_db), _=Depends(_require_admin)):
    return leave_service.approve_leave_request(db, leave_id, body.admin_comment)


@router.patch("/admin/{leave_id}/reject")
def reject_leave(leave_id: int, body: LeaveActionRequest, db: Session = Depends(get_db), _=Depends(_require_admin)):
    return leave_service.reject_leave_request(db, leave_id, body.admin_comment)
