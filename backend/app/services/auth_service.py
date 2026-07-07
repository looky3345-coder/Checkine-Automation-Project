# app/services/auth_service.py
from fastapi import HTTPException
from sqlalchemy.orm import Session
from firebase_admin import auth
import time

from crud import crud_user, crud_branch
from models.user import User
from schemas.auth_schema import UserSignup, UserLogin, UserSignupWithInvite, UserGoogleSignup # (만약 schema 폴더를 분리했다면 경로 수정)
from utils.security import get_password_hash, verify_password, create_access_token, create_refresh_token, decode_refresh_token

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
    # 1. 이미 존재하는 이메일인지 확인
    existing_user = crud_user.get_user_by_email(db, user_data.email)
    if existing_user:
        raise HTTPException(status_code=400, detail="이미 사용 중인 이메일입니다.")

    # 2. 초대 코드로 사업장(Branch) 조회
    branch = crud_branch.get_branch_by_invite_code(db, user_data.invite_code)
    
    # 3. 초대 코드가 존재하지 않으면 에러 반환
    if not branch:
        raise HTTPException(status_code=400, detail="유효하지 않은 초대 코드입니다.")

    # 4. 사용자 생성 (branch_id 매핑)
    new_user = User(
        email=user_data.email, 
        name=user_data.name, 
        hashed_password=get_password_hash(user_data.password), 
        auth_provider="LOCAL",
        branch_id=branch.id  # 💡 이게 핵심! 가입과 동시에 사업장 소속 고정
    )
    
    created_user = crud_user.create_user(db, new_user)
    
    return {"message": "회원가입 완료", "user_id": created_user.id}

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

def process_refresh_token(refresh_token: str):
    payload = decode_refresh_token(refresh_token)
    user_id = int(payload["sub"])
    branch_id = payload["branch_id"]
    new_access = create_access_token(user_id=user_id, branch_id=branch_id)
    new_refresh = create_refresh_token(user_id=user_id, branch_id=branch_id)
    return {"token": new_access, "refresh_token": new_refresh}