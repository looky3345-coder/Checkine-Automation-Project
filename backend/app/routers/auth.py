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
        time.sleep(1) # (참고: 실제 서비스 배포 시에는 로딩 지연을 막기 위해 지워주세요)
        decoded_token = auth.verify_id_token(request.token)
        uid = decoded_token.get('uid')
        email = decoded_token.get('email')
        name = decoded_token.get('name', '이름없음')
        
        # 💡 변수명을 google_picture로 변경하여 혼동을 방지합니다.
        google_picture = decoded_token.get('picture', None) 

        user = db.query(User).filter(User.uid == uid).first()
        
        if not user:
            # 1. 신규 유저: 구글 정보로 새로 생성
            user = User(uid=uid, email=email, name=name, picture=google_picture, auth_provider="GOOGLE")
            db.add(user)
        else:
            # 2. 기존 유저: 이름은 구글 최신 정보로 갱신하되, 
            user.name = name 
            
            # 💡 [핵심 수정] DB에 사진이 아예 비어있을 때만 구글 사진을 넣어줍니다!
            # (만약 직접 업로드한 "http://localhost:8000..." 주소가 있다면 덮어쓰지 않고 통과)
            if not user.picture:
                user.picture = google_picture
                
        db.commit()
        db.refresh(user)

        # 응답할 때는 반드시 DB에 최종 저장된 user.picture를 보냅니다.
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
    # 1. 이메일로 유저 찾기
    user = db.query(User).filter(User.email == user_data.email).first()
    
    # 2. 에러 세분화 (프론트엔드에 정확한 이유를 알려주기 위함)
    if not user:
        raise HTTPException(status_code=401, detail="가입되지 않은 이메일입니다.")
        
    if user.auth_provider == "GOOGLE":
        raise HTTPException(status_code=401, detail="구글로 가입된 계정입니다. 구글 로그인을 이용해 주세요.")
        
    if not verify_password(user_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="비밀번호가 올바르지 않습니다.")
        
    # 3. 성공 응답 (💡 프론트엔드 로직 호환을 위해 token 추가)
    return {
        "message": "로그인 성공", 
        "user_id": user.id, 
        "user_name": user.name, 
        "email": user.email, 
        "role": user.role, 
        "picture": user.picture,
        "token": "local-fake-token-123" # 프론트엔드가 토큰을 요구할 경우를 대비한 값
    }