# app/services/auth_service.py
from fastapi import HTTPException
from sqlalchemy.orm import Session
from firebase_admin import auth
import time
import secrets
import datetime

from crud import crud_user, crud_branch
from models.user import User
from models.password_reset_token import PasswordResetToken
from schemas.auth_schema import UserSignup, UserLogin, UserSignupWithInvite, UserGoogleSignup
from utils.security import get_password_hash, verify_password, create_access_token, create_refresh_token, decode_refresh_token
from utils.email import send_reset_email

def process_google_login(db: Session, token: str):
    try:
        decoded_token = auth.verify_id_token(token)
        uid = decoded_token.get('uid')
        email = decoded_token.get('email')
        name = decoded_token.get('name', '이름없음')
        google_picture = decoded_token.get('picture', None)

        # CRUD 계층을 통해 유저 조회
        user = crud_user.get_user_by_uid(db, uid)
        
        if not user:
           raise HTTPException(
                status_code=400,
                detail={
                    "message": "신규 가입이 필요한 계정입니다.",
                    "needs_onboarding": True,
                    "email" : email,
                    "name" : name,
                    "uid" : uid,
                    "picture" : google_picture
                }
            )
        else:
            # 기존 유저 업데이트 로직
            user.name = name 
            if not user.picture:
                user.picture = google_picture
            user = crud_user.update_user(db, user)

        jwt_token = create_access_token(user_id=user.id, branch_id=user.branch_id)
        refresh = create_refresh_token(user_id=user.id, branch_id=user.branch_id)
        return {
            "message": "구글 로그인 성공",
            "user_name": user.name,
            "email": email,
            "user_id": user.id,
            "role": user.role,
            "picture": user.picture,
            "department": user.department,
            "position": user.position,
            "token": jwt_token,
            "refresh_token": refresh,
        }
        
    except HTTPException as he:
        # 1. 우리가 의도한 400 에러(가입 필요)는 그대로 클라이언트로 보냄
        raise he 
    
    except Exception as e:
        # 2. 예상치 못한 진짜 서버 에러 — 실제 원인을 로그와 응답에 노출
        print(f"구글 로그인 에러: {type(e).__name__}: {e}")
        raise HTTPException(status_code=500, detail=f"서버 오류: {str(e)}")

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
    refresh = create_refresh_token(user_id=user.id, branch_id=user.branch_id)
    return {
        "message": "로그인 성공",
        "user_id": user.id,
        "user_name": user.name,
        "email": user.email,
        "role": user.role,
        "picture": user.picture,
        "department": user.department,
        "position": user.position,
        "token": token,
        "refresh_token": refresh,
    }

def process_invite_signup(db: Session, user_data: UserSignupWithInvite):
    existing_user = crud_user.get_user_by_email(db, user_data.email)
    if existing_user:
        raise HTTPException(status_code=400, detail="이미 사용 중인 이메일입니다.")

    branch = crud_branch.get_branch_by_invite_code(db, user_data.invite_code)
    if not branch:
        raise HTTPException(status_code=400, detail="유효하지 않은 초대 코드입니다.")

    new_user = User(
        email=user_data.email,
        name=user_data.name,
        hashed_password=get_password_hash(user_data.password),
        auth_provider="LOCAL",
        branch_id=branch.id
    )
    created_user = crud_user.create_user(db, new_user)
    token = create_access_token(user_id=created_user.id, branch_id=created_user.branch_id)
    refresh = create_refresh_token(user_id=created_user.id, branch_id=created_user.branch_id)
    return {
        "message": "회원가입 완료",
        "user_id": created_user.id,
        "user_name": created_user.name,
        "email": created_user.email,
        "role": created_user.role,
        "picture": created_user.picture,
        "department": created_user.department,
        "position": created_user.position,
        "token": token,
        "refresh_token": refresh,
    }

def process_google_signup(db: Session, user_data: UserGoogleSignup):
    # 1. 입력받은 초대 코드로 branch(사업장) 존재 여부 확인
    branch = crud_branch.get_branch_by_invite_code(db, user_data.invite_code)
    if not branch:
        raise HTTPException(status_code=400, detail="유효하지 않은 초대 코드입니다.")

    # 2. 이미 존재하는 유저인지 안전하게 한 번 더 체크
    existing_user = crud_user.get_user_by_uid(db, user_data.uid)
    if existing_user:
        raise HTTPException(status_code=400, detail="이미 가입된 구글 계정입니다.")

    # 3. 신규 구글 유저 객체 생성 (branch_id를 드디어 안전하게 바인딩!)
    new_user = User(
        uid=user_data.uid,
        email=user_data.email,
        name=user_data.name,
        picture=user_data.picture,
        auth_provider="GOOGLE",
        branch_id=branch.id,  # 💡 이제는 결코 NULL이 될 수 없습니다!
        role="USER"           # 기본 권한 설정
    )

    # 4. DB에 유저 저장
    saved_user = crud_user.create_user(db, new_user)

    return {
        "message": "구글 회원가입 및 로그인 성공",
        "user_name": saved_user.name,
        "email": saved_user.email,
        "user_id": saved_user.id,
        "role": saved_user.role,
        "picture": saved_user.picture,
        "department": saved_user.department,
        "position": saved_user.position,
    }

def process_forgot_password(db: Session, email: str):
    user = crud_user.get_user_by_email(db, email)
    if not user:
        return {"message": "이메일이 존재하면 재설정 링크를 발송합니다."}
    if user.auth_provider == "GOOGLE":
        raise HTTPException(status_code=400, detail="구글 계정은 비밀번호 재설정이 불가합니다. 구글 로그인을 이용해 주세요.")

    db.query(PasswordResetToken).filter(
        PasswordResetToken.user_id == user.id,
        PasswordResetToken.used == False
    ).update({"used": True})
    db.commit()

    token = secrets.token_urlsafe(32)
    expires_at = datetime.datetime.utcnow() + datetime.timedelta(minutes=30)
    reset_token = PasswordResetToken(user_id=user.id, token=token, expires_at=expires_at)
    db.add(reset_token)
    db.commit()

    send_reset_email(user.email, token)
    return {"message": "이메일이 존재하면 재설정 링크를 발송합니다."}


def process_reset_password(db: Session, token: str, new_password: str):
    reset_token = db.query(PasswordResetToken).filter(
        PasswordResetToken.token == token,
        PasswordResetToken.used == False
    ).first()

    if not reset_token:
        raise HTTPException(status_code=400, detail="유효하지 않은 재설정 링크입니다.")
    if reset_token.expires_at < datetime.datetime.utcnow():
        reset_token.used = True
        db.commit()
        raise HTTPException(status_code=400, detail="만료된 링크입니다. 다시 요청해주세요.")

    user = db.query(User).filter(User.id == reset_token.user_id).first()
    user.hashed_password = get_password_hash(new_password)
    reset_token.used = True
    db.commit()
    return {"message": "비밀번호가 변경되었습니다."}


def process_refresh_token(refresh_token: str):
    payload = decode_refresh_token(refresh_token)
    user_id = int(payload["sub"])
    branch_id = payload["branch_id"]
    new_access = create_access_token(user_id=user_id, branch_id=branch_id)
    new_refresh = create_refresh_token(user_id=user_id, branch_id=branch_id)
    return {"token": new_access, "refresh_token": new_refresh}