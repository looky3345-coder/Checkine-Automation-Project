# app/services/auth_service.py
from fastapi import HTTPException
from sqlalchemy.orm import Session
from firebase_admin import auth
import time

from crud import crud_user
from models import User
from schemas.auth_schema import UserSignup, UserLogin # (만약 schema 폴더를 분리했다면 경로 수정)
from utils.security import get_password_hash, verify_password, create_access_token

def process_google_login(db: Session, token: str):
    try:
        time.sleep(1) # (참고: 실제 서비스 배포 시에는 로딩 지연을 막기 위해 지워주세요)
        decoded_token = auth.verify_id_token(token)
        uid = decoded_token.get('uid')
        email = decoded_token.get('email')
        name = decoded_token.get('name', '이름없음')
        google_picture = decoded_token.get('picture', None)

        # CRUD 계층을 통해 유저 조회
        user = crud_user.get_user_by_uid(db, uid)
        
        if not user:
            # 신규 유저 생성
            new_user = User(uid=uid, email=email, name=name, picture=google_picture, auth_provider="GOOGLE")
            user = crud_user.create_user(db, new_user)
        else:
            # 기존 유저 업데이트 로직
            user.name = name 
            if not user.picture:
                user.picture = google_picture
            user = crud_user.update_user(db, user)

        return {
            "message": "구글 로그인 성공", 
            "user_name": user.name, 
            "email": email, 
            "user_id": user.id, 
            "role": user.role, 
            "picture": user.picture 
        }
        
    except Exception as e:
        print("구글 로그인 에러:", e)
        raise HTTPException(status_code=401, detail="유효하지 않은 구글 토큰입니다.")

def process_local_signup(db: Session, user_data: UserSignup):
    existing_user = crud_user.get_user_by_email(db, user_data.email)
    if existing_user:
        raise HTTPException(status_code=400, detail="이미 사용 중인 이메일입니다.")

    new_user = User(
        email=user_data.email, 
        name=user_data.name, 
        hashed_password=get_password_hash(user_data.password), 
        auth_provider="LOCAL",
        branch_id=user_data.branch_id
    )
    created_user = crud_user.create_user(db, new_user)
    
    return {"message": "회원가입 완료", "user_id": created_user.id}

def process_local_login(db: Session, user_data: UserLogin):
    user = crud_user.get_user_by_email(db, user_data.email)
    
    if not user:
        raise HTTPException(status_code=401, detail="가입되지 않은 이메일입니다.")
    if user.auth_provider == "GOOGLE":
        raise HTTPException(status_code=401, detail="구글로 가입된 계정입니다. 구글 로그인을 이용해 주세요.")
    if not verify_password(user_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="비밀번호가 올바르지 않습니다.")
    token = create_access_token(user_id=user.id, branch_id=user.branch_id)
    return {
        "message": "로그인 성공", 
        "user_id": user.id, 
        "user_name": user.name, 
        "email": user.email, 
        "role": user.role, 
        "picture": user.picture,
        "token": token
    }