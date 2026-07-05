from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.orm import Session

from database import get_db
from schemas.attendance_schema import CheckInRequest, CheckOutRequest
from services import attendance_service
from crud import crud_user

router = APIRouter(prefix="/api/attendance", tags=["Attendance"])

@router.get("/today/{user_id}")
def get_today_attendance(user_id: int, db: Session = Depends(get_db)):
    return attendance_service.get_today_status(db, user_id)

@router.post("/check-in")
def check_in(req: CheckInRequest, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    record = attendance_service.process_check_in(db, req.user_id, req.latitude, req.longitude)
    user = crud_user.get_user_by_id(db, req.user_id)
    user_name = user.name if user else "사용자"
    background_tasks.add_task(
        attendance_service.run_checkin_ai,
        record.id, req.user_id, record.check_in_time, user_name
    )
    return {"message": "출근 완료", "record": record}

@router.put("/check-out")
def check_out(req: CheckOutRequest, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    record = attendance_service.process_check_out(db, req.attendance_id, req.daily_memo, req.latitude, req.longitude)
    user = crud_user.get_user_by_id(db, record.user_id)
    user_name = user.name if user else "사용자"
    background_tasks.add_task(
        attendance_service.run_checkout_ai,
        record.id, record.user_id, record.work_seconds, user_name
    )
    return {"message": "퇴근 완료", "record": record}

@router.get("/calendar/{user_id}")
def get_monthly_calendar(user_id: int, year: str, month: str, db: Session = Depends(get_db)):
    return attendance_service.get_calendar_data(db, user_id, year, month)

@router.get("/stats/{user_id}")
def get_user_stats(user_id: int, db: Session = Depends(get_db)):
    return attendance_service.get_stats_data(db, user_id)

@router.get("/weekly-report/{user_id}")
def get_weekly_report(user_id: int, db: Session = Depends(get_db)):
    return attendance_service.generate_weekly_report(db, user_id)
