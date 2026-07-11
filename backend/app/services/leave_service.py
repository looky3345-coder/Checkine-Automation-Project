from fastapi import HTTPException
from sqlalchemy.orm import Session
import datetime

from models.leave_request import LeaveRequest
from models.user import User


LEAVE_TYPE_LABELS = {
    "ANNUAL": "연차",
    "HALF_AM": "오전반차",
    "HALF_PM": "오후반차",
    "SICK": "병가",
}


def _format(req, user=None):
    return {
        "id": req.id,
        "user_id": req.user_id,
        "user_name": user.name if user else None,
        "leave_type": req.leave_type,
        "leave_type_label": LEAVE_TYPE_LABELS.get(req.leave_type, req.leave_type),
        "start_date": req.start_date.isoformat(),
        "end_date": req.end_date.isoformat(),
        "reason": req.reason,
        "status": req.status,
        "admin_comment": req.admin_comment,
        "created_at": req.created_at.isoformat() if req.created_at else None,
    }


def create_leave_request(db: Session, user_id: int, leave_type: str, start_date: str, end_date: str, reason: str):
    start = datetime.date.fromisoformat(start_date)
    end = datetime.date.fromisoformat(end_date)

    if end < start:
        raise HTTPException(status_code=400, detail="종료일이 시작일보다 빠를 수 없습니다.")

    # 같은 기간 중복 신청 방지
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


# ── 관리자 ──────────────────────────────────────────────────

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
