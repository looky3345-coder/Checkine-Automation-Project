# app/services/admin_service.py
from fastapi import HTTPException
from sqlalchemy.orm import Session
from utils.kst import get_kst_now
from crud import crud_user, crud_attendance
import uuid
from datetime import datetime
from models.branch import Branch
from models.user import User
from core.tenant import current_branch_id

def get_today_users_status(db: Session):
    today_str = get_kst_now().strftime("%Y-%m-%d")
    users = crud_user.get_all_users(db)
    records = crud_attendance.get_today_all_records(db, today_str)
    records_map = {r.user_id: r for r in records}

    return [
        {
            "id": u.id,
            "name": u.name,
            "email": u.email,
            "picture": u.picture,
            "status": records_map[u.id].status if u.id in records_map else "BEFORE_WORK",
            "attendance_id": records_map[u.id].id if u.id in records_map else None,
            "check_in_time": records_map[u.id].check_in_time.strftime("%H:%M") if u.id in records_map and records_map[u.id].check_in_time else "--:--",
            "check_out_time": records_map[u.id].check_out_time.strftime("%H:%M") if u.id in records_map and records_map[u.id].check_out_time else "--:--",
            "work_seconds": records_map[u.id].work_seconds if u.id in records_map else 0,
            "is_late": records_map[u.id].is_late if u.id in records_map else False,
            "is_early_leave": records_map[u.id].is_early_leave if u.id in records_map else False,
        }
        for u in users
    ]

def update_attendance_record(db: Session, attendance_id: int, check_in_time: str, check_out_time: str, is_late: bool, is_early_leave: bool):
    record = crud_attendance.get_attendance_by_id(db, attendance_id)
    if not record:
        raise HTTPException(status_code=404, detail="출퇴근 기록을 찾을 수 없습니다.")

    today_str = record.date
    base_date = datetime.strptime(today_str, "%Y-%m-%d")

    h_in, m_in = map(int, check_in_time.split(":"))
    record.check_in_time = base_date.replace(hour=h_in, minute=m_in, second=0)

    if check_out_time and check_out_time != "--:--":
        h_out, m_out = map(int, check_out_time.split(":"))
        record.check_out_time = base_date.replace(hour=h_out, minute=m_out, second=0)
        record.work_seconds = max(0, int((record.check_out_time - record.check_in_time).total_seconds()))
        record.status = "DONE"
    else:
        record.check_out_time = None
        record.work_seconds = 0
        record.status = "WORKING"

    record.is_late = is_late
    record.is_early_leave = is_early_leave
    db.commit()
    return {"message": "출퇴근 기록이 수정되었습니다."}


def get_branch_info(db: Session):
    bid = current_branch_id.get()
    branch = db.query(Branch).filter(Branch.id == bid).first()
    if not branch:
        raise HTTPException(status_code=404, detail="사업장을 찾을 수 없습니다.")
    member_count = db.query(User).count()
    return {
        "id": branch.id,
        "name": branch.name,
        "invite_code": branch.invite_code,
        "created_at": branch.created_at.strftime("%Y-%m-%d") if branch.created_at else None,
        "member_count": member_count,
        "latitude": branch.latitude,
        "longitude": branch.longitude,
        "radius": branch.radius or 300,
        "work_start_time": branch.work_start_time or "09:00",
        "work_end_time": branch.work_end_time or "18:00",
    }


def update_branch_location(db: Session, latitude, longitude, radius: int = 300):
    bid = current_branch_id.get()
    branch = db.query(Branch).filter(Branch.id == bid).first()
    if not branch:
        raise HTTPException(status_code=404, detail="사업장을 찾을 수 없습니다.")
    branch.latitude = latitude
    branch.longitude = longitude
    branch.radius = radius
    db.commit()
    return {"latitude": branch.latitude, "longitude": branch.longitude, "radius": branch.radius}


def update_branch_schedule(db: Session, work_start_time: str, work_end_time: str):
    bid = current_branch_id.get()
    branch = db.query(Branch).filter(Branch.id == bid).first()
    if not branch:
        raise HTTPException(status_code=404, detail="사업장을 찾을 수 없습니다.")
    branch.work_start_time = work_start_time
    branch.work_end_time = work_end_time
    db.commit()
    return {"work_start_time": branch.work_start_time, "work_end_time": branch.work_end_time}


def regenerate_invite_code(db: Session):
    bid = current_branch_id.get()
    branch = db.query(Branch).filter(Branch.id == bid).first()
    if not branch:
        raise HTTPException(status_code=404, detail="사업장을 찾을 수 없습니다.")
    branch.invite_code = f"CODE_{uuid.uuid4().hex[:6].upper()}"
    db.commit()
    db.refresh(branch)
    return {"invite_code": branch.invite_code}


def get_branch_members(db: Session):
    users = db.query(User).all()  # branch_id 자동 필터 적용
    return [
        {
            "id": u.id,
            "name": u.name,
            "email": u.email,
            "role": u.role,
            "picture": u.picture,
            "auth_provider": u.auth_provider,
            "department": u.department,
            "position": u.position,
            "hire_date": u.hire_date.isoformat() if u.hire_date else None,
        }
        for u in users
    ]


def update_member(db: Session, user_id: int, body, admin_id: int):
    import datetime
    if body.role not in ["USER", "ADMIN"]:
        raise HTTPException(status_code=400, detail="유효하지 않은 권한입니다. (USER 또는 ADMIN)")
    user = crud_user.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="사용자를 찾을 수 없습니다.")
    user.role = body.role
    user.department = body.department
    user.position = body.position
    if hasattr(body, "hire_date") and body.hire_date:
        user.hire_date = datetime.date.fromisoformat(body.hire_date)
    db.commit()
    return {
        "id": user.id, "name": user.name, "role": user.role,
        "department": user.department, "position": user.position,
        "hire_date": user.hire_date.isoformat() if user.hire_date else None,
    }


def update_member_role(db: Session, user_id: int, new_role: str, admin_id: int):
    if new_role not in ["USER", "ADMIN"]:
        raise HTTPException(status_code=400, detail="유효하지 않은 권한입니다. (USER 또는 ADMIN)")
    user = crud_user.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="사용자를 찾을 수 없습니다.")
    user.role = new_role
    db.commit()
    return {"id": user.id, "name": user.name, "role": user.role}


def remove_member(db: Session, user_id: int, admin_id: int):
    if user_id == admin_id:
        raise HTTPException(status_code=400, detail="자기 자신은 강퇴할 수 없습니다.")
    user = crud_user.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="사용자를 찾을 수 없습니다.")
    db.delete(user)
    db.commit()
    return {"message": f"{user.name} 님이 사업장에서 제거되었습니다."}


def create_new_branch(db: Session, branch_name: str):
    # 1. 초대 코드 자동 생성 (UUID 앞 8자리 또는 랜덤 문자열 사용)
    new_invite_code = f"CODE_{uuid.uuid4().hex[:6].upper()}"
    
    # 2. 브랜치 생성
    new_branch = Branch(
        id=str(uuid.uuid4()), # 고유 ID
        name=branch_name,
        invite_code=new_invite_code
    )
    
    db.add(new_branch)
    db.commit()
    db.refresh(new_branch)
    return new_branch