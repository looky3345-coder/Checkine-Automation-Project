from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from database import get_db

from schemas.auth_schema import GoogleToken, UserSignup, UserLogin, UserSignupWithInvite, UserGoogleSignup, RefreshTokenRequest, ForgotPasswordRequest, ResetPasswordRequest
from services import auth_service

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

@router.post("/signup/google", status_code=status.HTTP_201_CREATED)
def google_signup(user_data: UserGoogleSignup, db: Session = Depends(get_db)):
    return auth_service.process_google_signup(db, user_data)

@router.post("/refresh")
def refresh_token(request: RefreshTokenRequest):
    return auth_service.process_refresh_token(request.refresh_token)

@router.post("/forgot-password")
def forgot_password(request: ForgotPasswordRequest, db: Session = Depends(get_db)):
    return auth_service.process_forgot_password(db, request.email)

@router.post("/reset-password")
def reset_password(request: ResetPasswordRequest, db: Session = Depends(get_db)):
    return auth_service.process_reset_password(db, request.token, request.new_password)
