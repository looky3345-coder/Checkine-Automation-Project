from datetime import timedelta, datetime, time
from fastapi import HTTPException
from sqlalchemy.orm import Session
from utils.kst import get_kst_now
from utils.geo import haversine_distance
from models.attendance import Attendance
from models.monthly_report import MonthlyReport
from models.branch import Branch
from core.tenant import current_branch_id
from crud import crud_attendance
from services.ai_service import (
    analyze_commute_pattern,
    analyze_monthly_stats,
    analyze_work_hours,
    generate_weekly_scrum_report
)

def _get_branch(db: Session) -> Branch:
    branch_id = current_branch_id.get()
    return db.query(Branch).filter(Branch.id == branch_id).first()

def _detect_late(branch: Branch, check_in_time: datetime) -> bool:
    if not branch or not branch.work_start_time:
        return False
    h, m = map(int, branch.work_start_time.split(":"))
    work_start = check_in_time.replace(hour=h, minute=m, second=0, microsecond=0)
    return check_in_time > work_start

def _detect_early_leave(branch: Branch, check_out_time: datetime) -> bool:
    if not branch or not branch.work_end_time:
        return False
    h, m = map(int, branch.work_end_time.split(":"))
    work_end = check_out_time.replace(hour=h, minute=m, second=0, microsecond=0)
    return check_out_time < work_end

def _validate_location(db: Session, latitude: float, longitude: float):
    """사업장 위치가 설정된 경우 반경 검증. 미설정 시 통과."""
    branch = _get_branch(db)
    if not branch or branch.latitude is None or branch.longitude is None:
        return
    distance = haversine_distance(latitude, longitude, branch.latitude, branch.longitude)
    radius = branch.radius or 300
    if distance > radius:
        raise HTTPException(
            status_code=403,
            detail=f"사업장 반경 {radius}m 밖에 있습니다. (현재 거리: {int(distance)}m)"
        )

def get_today_status(db: Session, user_id: int):
    today_str = get_kst_now().strftime("%Y-%m-%d")
    record = crud_attendance.get_attendance_by_date(db, user_id, today_str)
    return {"status": record.status if record else "BEFORE_WORK", "record": record}

def _auto_close_unfinished(db: Session, user_id: int, today_str: str):
    unfinished = crud_attendance.get_unfinished_previous_record(db, user_id, today_str)
    if not unfinished:
        return
    prev_date = datetime.strptime(unfinished.date, "%Y-%m-%d").date()
    auto_checkout = datetime.combine(prev_date, time(23, 59, 59))
    unfinished.check_out_time = auto_checkout
    unfinished.status = "DONE"
    unfinished.work_seconds = max(0, int((auto_checkout - unfinished.check_in_time).total_seconds()))
    unfinished.check_out_message = "자동 퇴근 처리 (전날 미퇴근)"
    crud_attendance.update_record(db, unfinished)

def process_check_in(db: Session, user_id: int, latitude: float = None, longitude: float = None):
    today_str = get_kst_now().strftime("%Y-%m-%d")
    if crud_attendance.get_attendance_by_date(db, user_id, today_str):
        raise HTTPException(status_code=400, detail="이미 오늘 출근 처리되었습니다.")

    _auto_close_unfinished(db, user_id, today_str)

    if latitude is not None and longitude is not None:
        _validate_location(db, latitude, longitude)

    now = get_kst_now()
    branch = _get_branch(db)
    new_record = Attendance(
        user_id=user_id,
        date=today_str,
        check_in_time=now.replace(tzinfo=None),
        status="WORKING",
        is_late=_detect_late(branch, now.replace(tzinfo=None)),
    )
    return crud_attendance.create_attendance(db, new_record)

def run_checkin_ai(record_id: int, user_id: int, check_in_time: datetime, user_name: str):
    from database import SessionLocal
    from services.slack_service import send_slack_notification
    db = SessionLocal()
    try:
        record = crud_attendance.get_attendance_by_id(db, record_id)
        if not record:
            return
        ai_message = analyze_commute_pattern(db, user_id, check_in_time)
        record.check_in_message = ai_message
        crud_attendance.update_record(db, record)
        send_slack_notification(user_name, "출근", ai_message)
    except Exception:
        pass
    finally:
        db.close()

def process_check_out(db: Session, attendance_id: int, daily_memo: str = None, latitude: float = None, longitude: float = None):
    record = crud_attendance.get_attendance_by_id(db, attendance_id)
    if not record or record.status == "DONE":
        raise HTTPException(status_code=400, detail="잘못된 요청")

    if latitude is not None and longitude is not None:
        _validate_location(db, latitude, longitude)

    now = get_kst_now().replace(microsecond=0)
    branch = _get_branch(db)
    record.check_out_time = now.replace(tzinfo=None)
    record.status = "DONE"
    record.is_early_leave = _detect_early_leave(branch, now.replace(tzinfo=None))
    if daily_memo:
        record.daily_memo = daily_memo
    record.work_seconds = int((record.check_out_time - record.check_in_time).total_seconds())

    return crud_attendance.update_record(db, record)

def run_checkout_ai(record_id: int, user_id: int, work_seconds: int, user_name: str):
    from database import SessionLocal
    from services.slack_service import send_slack_notification
    db = SessionLocal()
    try:
        record = crud_attendance.get_attendance_by_id(db, record_id)
        if not record:
            return
        ai_message = analyze_work_hours(db, user_id, work_seconds)
        record.check_out_message = ai_message
        crud_attendance.update_record(db, record)
        send_slack_notification(user_name, "퇴근", ai_message)
    except Exception:
        pass
    finally:
        db.close()

def get_calendar_data(db: Session, user_id: int, year: str, month: str):
    records = crud_attendance.get_monthly_records(db, user_id, f"{year}-{month}")
    data = [{
        "id": r.id, "date": r.date, "status": r.status,
        "check_in_time": r.check_in_time.strftime("%H:%M+09:00") if r.check_in_time else None,
        "check_out_time": r.check_out_time.strftime("%H:%M+09:00") if r.check_out_time else None,
        "check_in_message": r.check_in_message, "check_out_message": r.check_out_message,
        "work_seconds": r.work_seconds,
        "is_late": r.is_late or False,
        "is_early_leave": r.is_early_leave or False,
    } for r in records]
    return {"year": year, "month": month, "total_days": len(records), "records": data}

def get_stats_data(db: Session, user_id: int):
    today = get_kst_now()
    current_month = today.strftime("%Y-%m")
    
    user = crud_attendance.get_user(db, user_id)
    user_name = user.name if user else "사용자"

    records = crud_attendance.get_monthly_records(db, user_id, current_month)
    if not records:
        return {"has_data": False, "user_name": user_name}

    total_days = len(records)
    total_work_hours = round(sum((r.work_seconds or 0) for r in records) / 3600, 1)
    avg_hours = round(total_work_hours / total_days, 1)
    late_count = sum(1 for r in records if r.is_late)
    early_leave_count = sum(1 for r in records if r.is_early_leave)
    
    check_in_times = [r.check_in_time for r in records if r.check_in_time]
    if check_in_times:
        avg_minutes = sum(t.hour * 60 + t.minute for t in check_in_times) / len(check_in_times)
        avg_check_in = f"{int(avg_minutes // 60):02d}:{int(avg_minutes % 60):02d}"
    else:
        avg_check_in = "--:--"

    recent = crud_attendance.get_recent_records(db, user_id, limit=7)
    chart = [{"date": r.date[5:], "hours": round((r.work_seconds or 0) / 3600, 1)} for r in reversed(recent)]

    existing_report = crud_attendance.get_monthly_report(db, user_id, current_month)

    if existing_report and existing_report.updated_at.date() == today.date():
        ai_report = existing_report.report_content
    else:
        ai_report = analyze_monthly_stats(total_days, avg_check_in, avg_hours, chart)
        if existing_report:
            existing_report.report_content = ai_report
            existing_report.updated_at = today
            crud_attendance.update_record(db, existing_report)
        else:
            new_report = MonthlyReport(user_id=user_id, year_month=current_month, report_content=ai_report, updated_at=today)
            crud_attendance.save_monthly_report(db, new_report)

    return {
        "has_data": True, "user_name": user_name,
        "summary": {
            "total_days": total_days, "avg_work_hours": avg_hours,
            "total_work_hours": total_work_hours, "avg_check_in": avg_check_in,
            "late_count": late_count, "early_leave_count": early_leave_count,
        },
        "chart_data": chart, "ai_report": ai_report
    }

def generate_weekly_report(db: Session, user_id: int):
    user = crud_attendance.get_user(db, user_id)
    user_name = user.name if user else "팀원"

    today = get_kst_now()
    start_of_week = today - timedelta(days=today.weekday())
    
    records = crud_attendance.get_weekly_records(db, user_id, start_of_week.strftime("%Y-%m-%d"), today.strftime("%Y-%m-%d"))

    if not records:
        return {"has_data": False, "message": "이번 주 근무 기록이 없습니다."}

    weekly_data = [{"date": r.date, "hours": (r.work_seconds or 0) / 3600, "memo": r.daily_memo} for r in records]
    ai_report = generate_weekly_scrum_report(user_name, weekly_data)

    return {"has_data": True, "report_content": ai_report}