# app/routers/auth.py
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from database import get_db

from schemas.auth_schema import GoogleToken, UserSignup, UserLogin, UserSignupWithInvite, UserGoogleSignup
from services import auth_service # 💡 핵심: 서비스 임포트

router = APIRouter(prefix="/api/auth", tags=["Auth"])

@router.post("/google")
def google_login(request: GoogleToken, db: Session = Depends(get_db)):
    return auth_service.process_google_login(db, request.token)

@router.post("/signup", status_code=status.HTTP_201_CREATED)
def local_signup(user_data: UserSignup, db: Session = Depends(get_db)):
    return auth_service.process_local_signup(db, user_data)

@router.post("/login/local")
def local_login(user_data: UserLogin, db: Session = Depends(get_db)):
    return auth_service.process_local_login(db, user_data)

@router.post("/signup/invite", status_code=status.HTTP_201_CREATED)
def invite_signup(user_data: UserSignupWithInvite, db: Session = Depends(get_db)):
    return auth_service.process_invite_signup(db, user_data)

# app/routers/auth.py

@router.post("/signup/google", status_code=status.HTTP_201_CREATED)
def google_signup(user_data: UserGoogleSignup, db: Session = Depends(get_db)):
    # 1. user_data.inviteCode로 branch_id 조회
    # 2. 신규 유저 생성 (branch_id 채워서 DB에 Insert)
    # 3. 성공 응답 반환
    return auth_service.process_google_signup(db, user_data)
