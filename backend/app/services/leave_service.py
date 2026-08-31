from fastapi import HTTPException
from sqlalchemy.orm import Session
import datetime
import holidays as kr_holidays

from models.leave_request import LeaveRequest
from models.leave_balance import LeaveBalance
from models.user import User


LEAVE_TYPE_LABELS = {
    "ANNUAL": "연차",
    "HALF_AM": "오전반차",
    "HALF_PM": "오후반차",
    "SICK": "병가",
}


# ── 유틸 ──────────────────────────────────────────────────────

def _get_kr_holidays(start: datetime.date, end: datetime.date):
    years = range(start.year, end.year + 1)
    return kr_holidays.country_holidays("KR", years=years)


def calc_business_days(start: datetime.date, end: datetime.date) -> float:
    """토·일 및 한국 법정공휴일 제외 영업일 수 계산"""
    kr = _get_kr_holidays(start, end)
    days = 0
    cur = start
    while cur <= end:
        if cur.weekday() < 5 and cur not in kr:
            days += 1
        cur += datetime.timedelta(days=1)
    return float(days)


def calc_leave_days(req: LeaveRequest) -> float:
    """휴가 신청 1건의 차감 일수 (반차=0.5, 나머지=영업일 수)"""
    if req.leave_type in ("HALF_AM", "HALF_PM"):
        return 0.5
    return calc_business_days(req.start_date, req.end_date)


def calc_entitlement(hire_date: datetime.date, reference: datetime.date = None) -> float:
    """근로기준법 제60조 기준 연차 일수 계산"""
    if reference is None:
        reference = datetime.date.today()
    delta_days = (reference - hire_date).days
    years = delta_days / 365.25
    if years < 1:
        months = (reference.year - hire_date.year) * 12 + (reference.month - hire_date.month)
        return float(min(months, 11))
    elif years < 3:
        return 15.0
    else:
        extra = int((years - 1) / 2)
        return float(min(15 + extra, 25))


def get_or_create_balance(db: Session, user_id: int, year: int) -> LeaveBalance:
    balance = db.query(LeaveBalance).filter_by(user_id=user_id, year=year).first()
    if not balance:
        user = db.query(User).filter(User.id == user_id).first()
        total = calc_entitlement(user.hire_date) if user and user.hire_date else 15.0
        balance = LeaveBalance(user_id=user_id, year=year, total_days=total)
        db.add(balance)
        db.commit()
        db.refresh(balance)
    return balance


def get_used_days(db: Session, user_id: int, year: int) -> float:
    approved = db.query(LeaveRequest).filter(
        LeaveRequest.user_id == user_id,
        LeaveRequest.status == "APPROVED",
        LeaveRequest.start_date >= datetime.date(year, 1, 1),
        LeaveRequest.start_date <= datetime.date(year, 12, 31),
    ).all()
    return sum(calc_leave_days(r) for r in approved)


def get_balance_summary(db: Session, user_id: int, year: int) -> dict:
    balance = get_or_create_balance(db, user_id, year)
    used = get_used_days(db, user_id, year)
    return {
        "year": year,
        "total_days": balance.total_days,
        "used_days": used,
        "remaining_days": round(balance.total_days - used, 1),
    }


# ── 포맷 ──────────────────────────────────────────────────────

def _format(req, user=None, used_days: float = None):
    result = {
        "id": req.id,
        "user_id": req.user_id,
        "user_name": user.name if user else None,
        "leave_type": req.leave_type,
        "leave_type_label": LEAVE_TYPE_LABELS.get(req.leave_type, req.leave_type),
        "start_date": req.start_date.isoformat(),
        "end_date": req.end_date.isoformat(),
        "days": calc_leave_days(req),
        "reason": req.reason,
        "status": req.status,
        "admin_comment": req.admin_comment,
        "created_at": req.created_at.isoformat() if req.created_at else None,
    }
    return result


# ── 직원 ──────────────────────────────────────────────────────

def create_leave_request(db: Session, user_id: int, leave_type: str, start_date: str, end_date: str, reason: str):
    start = datetime.date.fromisoformat(start_date)
    end = datetime.date.fromisoformat(end_date)

    if end < start:
        raise HTTPException(status_code=400, detail="종료일이 시작일보다 빠를 수 없습니다.")

    # 영업일 0일 체크 (주말만 선택한 경우)
    if leave_type not in ("HALF_AM", "HALF_PM"):
        bdays = calc_business_days(start, end)
        if bdays == 0:
            raise HTTPException(status_code=400, detail="선택한 기간에 영업일이 없습니다. (주말 제외)")

    # 잔여 연차 확인 (병가 제외)
    if leave_type in ("ANNUAL", "HALF_AM", "HALF_PM"):
        year = start.year
        balance = get_or_create_balance(db, user_id, year)
        used = get_used_days(db, user_id, year)
        remaining = balance.total_days - used
        requested = 0.5 if leave_type in ("HALF_AM", "HALF_PM") else calc_business_days(start, end)
        if requested > remaining:
            raise HTTPException(
                status_code=400,
                detail=f"잔여 연차가 부족합니다. (잔여: {remaining}일, 신청: {requested}일)"
            )

    # 중복 신청 방지
    overlap = db.query(LeaveRequest).filter(
        LeaveRequest.user_id == user_id,
        LeaveRequest.status != "REJECTED",
        LeaveRequest.start_date <= end,
        LeaveRequest.end_date >= start,
    ).first()
    if overlap:
        raise HTTPException(status_code=400, detail="해당 기간에 이미 신청된 휴가가 있습니다.")

    req = LeaveRequest(
        user_id=user_id,
        leave_type=leave_type,
        start_date=start,
        end_date=end,
        reason=reason,
        status="PENDING",
    )
    db.add(req)
    db.commit()
    db.refresh(req)
    return _format(req)


def get_my_leave_requests(db: Session, user_id: int):
    reqs = db.query(LeaveRequest).filter(
        LeaveRequest.user_id == user_id
    ).order_by(LeaveRequest.created_at.desc()).all()
    return [_format(r) for r in reqs]


def get_my_approved_leaves(db: Session, user_id: int):
    reqs = db.query(LeaveRequest).filter(
        LeaveRequest.user_id == user_id,
        LeaveRequest.status == "APPROVED",
    ).all()
    return [_format(r) for r in reqs]


def cancel_leave_request(db: Session, user_id: int, leave_id: int):
    req = db.query(LeaveRequest).filter(LeaveRequest.id == leave_id, LeaveRequest.user_id == user_id).first()
    if not req:
        raise HTTPException(status_code=404, detail="신청 내역을 찾을 수 없습니다.")
    if req.status != "PENDING":
        raise HTTPException(status_code=400, detail="대기 중인 신청만 취소할 수 있습니다.")
    db.delete(req)
    db.commit()
    return {"message": "취소되었습니다."}


# ── 관리자 ──────────────────────────────────────────────────────

def get_all_leave_requests(db: Session):
    reqs = db.query(LeaveRequest).order_by(LeaveRequest.created_at.desc()).all()
    user_ids = {r.user_id for r in reqs}
    users = {u.id: u for u in db.query(User).filter(User.id.in_(user_ids)).all()}
    return [_format(r, users.get(r.user_id)) for r in reqs]


def approve_leave_request(db: Session, leave_id: int, admin_comment: str = None):
    req = db.query(LeaveRequest).filter(LeaveRequest.id == leave_id).first()
    if not req:
        raise HTTPException(status_code=404, detail="신청 내역을 찾을 수 없습니다.")
    if req.status != "PENDING":
        raise HTTPException(status_code=400, detail="대기 중인 신청만 처리할 수 있습니다.")

    # 승인 시 잔여 연차 재확인 (병가 제외)
    if req.leave_type in ("ANNUAL", "HALF_AM", "HALF_PM"):
        year = req.start_date.year
        balance = get_or_create_balance(db, req.user_id, year)
        used = get_used_days(db, req.user_id, year)
        remaining = balance.total_days - used
        requested = calc_leave_days(req)
        if requested > remaining:
            raise HTTPException(
                status_code=400,
                detail=f"잔여 연차 부족으로 승인할 수 없습니다. (잔여: {remaining}일, 필요: {requested}일)"
            )

    req.status = "APPROVED"
    req.admin_comment = admin_comment
    db.commit()
    return _format(req)


def reject_leave_request(db: Session, leave_id: int, admin_comment: str = None):
    req = db.query(LeaveRequest).filter(LeaveRequest.id == leave_id).first()
    if not req:
        raise HTTPException(status_code=404, detail="신청 내역을 찾을 수 없습니다.")
    if req.status != "PENDING":
        raise HTTPException(status_code=400, detail="대기 중인 신청만 처리할 수 있습니다.")
    req.status = "REJECTED"
    req.admin_comment = admin_comment
    db.commit()
    return _format(req)


def get_all_balances(db: Session, year: int):
    users = db.query(User).all()
    result = []
    for u in users:
        summary = get_balance_summary(db, u.id, year)
        result.append({
            "user_id": u.id,
            "user_name": u.name,
            "hire_date": u.hire_date.isoformat() if u.hire_date else None,
            **summary,
        })
    return result


def set_balance(db: Session, user_id: int, year: int, total_days: float):
    balance = db.query(LeaveBalance).filter_by(user_id=user_id, year=year).first()
    if balance:
        balance.total_days = total_days
    else:
        balance = LeaveBalance(user_id=user_id, year=year, total_days=total_days)
        db.add(balance)
    db.commit()
    return get_balance_summary(db, user_id, year)
