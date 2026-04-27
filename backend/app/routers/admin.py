# app/routers/admin.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from services import admin_service # 💡 핵심: 서비스 임포트

router = APIRouter(prefix="/api/admin", tags=["Admin"])

@router.get("/users/today")
def get_all_users_today(db: Session = Depends(get_db)):
    # 💡 모든 가공 로직을 서비스로 위임
    return admin_service.get_today_users_status(db)