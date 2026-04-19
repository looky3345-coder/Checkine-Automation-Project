from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from firebase_admin import auth
import time
from database import get_db
from models import User
from schema import GoogleToken, UserSignup, UserLogin
from security import get_password_hash, verify_password

router = APIRouter(prefix="/api/auth", tags=["Auth"])

@router.post("/google")
def google_login(request: GoogleToken, db: Session = Depends(get_db)):
    try:
        time.sleep(1)
        decoded_token = auth.verify_id_token(request.token)
        uid = decoded_token.get('uid')
        email = decoded_token.get('email')
        name = decoded_token.get('name', '이름없음')
        picture = decoded_token.get('picture', None)

        user = db.query(User).filter(User.uid == uid).first()
        if not user:
            user = User(uid=uid, email=email, name=name, picture=picture, auth_provider="GOOGLE")
            db.add(user)
        else:
            user.picture = picture
        db.commit()
        db.refresh(user)

        return {"message": "구글 로그인 성공", "user_name": user.name, "email": email, "user_id": user.id, "role": user.role, "picture": user.picture}
    except:
        raise HTTPException(status_code=401, detail="유효하지 않은 구글 토큰입니다.")

@router.post("/signup", status_code=status.HTTP_201_CREATED)
def local_signup(user_data: UserSignup, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="이미 사용 중인 이메일입니다.")

    new_user = User(email=user_data.email, name=user_data.name, hashed_password=get_password_hash(user_data.password), auth_provider="LOCAL")
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"message": "회원가입 완료", "user_id": new_user.id}

@router.post("/login/local")
def local_login(user_data: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == user_data.email).first()
    if not user or user.auth_provider == "GOOGLE" or not verify_password(user_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="이메일 또는 비밀번호가 올바르지 않습니다.")
    return {"message": "로그인 성공", "user_id": user.id, "user_name": user.name, "email": user.email, "role": user.role, "picture": user.picture}