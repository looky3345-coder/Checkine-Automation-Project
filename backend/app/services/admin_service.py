# app/services/admin_service.py
from sqlalchemy.orm import Session
from utils.kst import get_kst_now
from crud import crud_user, crud_attendance

def get_today_users_status(db: Session):
    today_str = get_kst_now().strftime("%Y-%m-%d")
    
    # 1. DB에서 모든 유저 가져오기
    users = crud_user.get_all_users(db)
    result = []
    
    # 2. 유저별로 오늘 출석 기록을 찾아 데이터 가공 (비즈니스 로직)
    for u in users:
        # 이전에 만들어둔 출결 CRUD 함수 재활용!
        record = crud_attendance.get_attendance_by_date(db, u.id, today_str)
        
        result.append({
            "id": u.id, 
            "name": u.name, 
            "email": u.email, 
            "picture": u.picture,
            "status": record.status if record else "BEFORE_WORK",
            "check_in_time": record.check_in_time.strftime("%H:%M") if record and record.check_in_time else "--:--",
            "check_out_time": record.check_out_time.strftime("%H:%M") if record and record.check_out_time else "--:--",
        })
        
    return result