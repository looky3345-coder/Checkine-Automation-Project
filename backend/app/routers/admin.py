from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db, get_kst_now
from models import User, Attendance

router = APIRouter(prefix="/api/admin", tags=["Admin"])

@router.get("/users/today")
def get_all_users_today(db: Session = Depends(get_db)):
    today_str = get_kst_now().strftime("%Y-%m-%d")
    users = db.query(User).all()
    result = []
    for u in users:
        record = db.query(Attendance).filter(Attendance.user_id == u.id, Attendance.date == today_str).first()
        result.append({
            "id": u.id, "name": u.name, "email": u.email, "picture": u.picture,
            "status": record.status if record else "BEFORE_WORK",
            "check_in_time": record.check_in_time.strftime("%H:%M") if record and record.check_in_time else "--:--",
            "check_out_time": record.check_out_time.strftime("%H:%M") if record and record.check_out_time else "--:--",
        })
    return result