from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from database import get_db, get_kst_now
from models import Attendance
from schema import CheckInRequest, CheckOutRequest
from ai_service import analyze_commute_pattern, analyze_work_hours, analyze_monthly_stats

router = APIRouter(prefix="/api/attendance", tags=["Attendance"])

@router.get("/today/{user_id}")
def get_today_attendance(user_id: int, db: Session = Depends(get_db)):
    today_str = get_kst_now().strftime("%Y-%m-%d")
    record = db.query(Attendance).filter(Attendance.user_id == user_id, Attendance.date == today_str).first()
    return {"status": record.status if record else "BEFORE_WORK", "record": record}

@router.post("/check-in")
def check_in(req: CheckInRequest, db: Session = Depends(get_db)):
    today_str = get_kst_now().strftime("%Y-%m-%d")
    if db.query(Attendance).filter(Attendance.user_id == req.user_id, Attendance.date == today_str).first():
        raise HTTPException(status_code=400, detail="이미 오늘 출근 처리되었습니다.")
    
    now = get_kst_now()
    ai_insight = analyze_commute_pattern(db, req.user_id, now)
    new_record = Attendance(user_id=req.user_id, date=today_str, check_in_time=now.replace(tzinfo=None), status="WORKING", check_in_message=ai_insight)
    db.add(new_record); db.commit(); db.refresh(new_record)
    return {"message": "출근 완료", "record": new_record}

@router.put("/check-out")
def check_out(req: CheckOutRequest, db: Session = Depends(get_db)):
    record = db.query(Attendance).filter(Attendance.id == req.attendance_id).first()
    if not record or record.status == "DONE": raise HTTPException(status_code=400, detail="잘못된 요청")
    
    now = get_kst_now()
    record.check_out_time = now.replace(tzinfo=None)
    record.status = "DONE"
    record.work_seconds = int((record.check_out_time - record.check_in_time).total_seconds())
    record.check_out_message = analyze_work_hours(db, record.user_id, record.work_seconds)
    db.commit(); db.refresh(record)
    return {"message": "퇴근 완료", "record": record}

@router.get("/calendar/{user_id}")
def get_monthly_calendar(user_id: int, year: str, month: str, db: Session = Depends(get_db)):
    records = db.query(Attendance).filter(Attendance.user_id == user_id, Attendance.date.startswith(f"{year}-{month}")).all()
    data = [{"id": r.id, "date": r.date, "status": r.status, "check_in_time": r.check_in_time.strftime("%H:%M") if r.check_in_time else None, "check_out_time": r.check_out_time.strftime("%H:%M") if r.check_out_time else None, "check_in_message": r.check_in_message, "check_out_message": r.check_out_message} for r in records]
    return {"year": year, "month": month, "total_days": len(records), "records": data}

@router.get("/stats/{user_id}")
def get_user_stats(user_id: int, db: Session = Depends(get_db)):
    today = get_kst_now()
    records = db.query(Attendance).filter(Attendance.user_id == user_id, Attendance.check_in_time >= today.replace(day=1, hour=0, minute=0)).all()
    if not records: return {"has_data": False}
    
    total_days = len(records)
    total_seconds = sum(r.work_seconds for r in records if r.work_seconds)
    avg_hours = round((total_seconds / total_days) / 3600, 1)
    
    recent = db.query(Attendance).filter(Attendance.user_id == user_id).order_by(Attendance.date.desc()).limit(7).all()
    chart = [{"date": r.date[5:], "hours": round(r.work_seconds / 3600, 1)} for r in reversed(recent)]
    
    return {"has_data": True, "summary": {"total_days": total_days, "avg_work_hours": avg_hours}, "chart_data": chart, "ai_report": analyze_monthly_stats(total_days, "09:00", avg_hours, chart)}