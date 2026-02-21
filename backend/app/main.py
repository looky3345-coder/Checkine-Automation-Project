from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
# 💡 Firebase Admin 추가
import firebase_admin
from firebase_admin import credentials, auth

app = FastAPI()

# CORS 설정: 프론트엔드(Vue)와 백엔드(Python)의 포트가 다를 때 통신을 허용해줍니다.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 실제 서비스에서는 Vue 주소(예: http://localhost:5173)만 허용해야 합니다.
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 프론트엔드에서 받을 데이터 형식 정의
class LoginRequest(BaseModel):
    username: str
    password: str

# 💡 Firebase Admin 초기화 (서버 켜질 때 한 번만 실행됨)
# 주의: firebase-key.json 파일이 main.py와 같은 경로에 있어야 합니다.
cred = credentials.Certificate("firebase-key.json")
firebase_admin.initialize_app(cred)

# Vue에서 받을 데이터 형식 (구글 토큰)
class GoogleToken(BaseModel):
    token: str

@app.post("/api/auth/google")
def google_login(request: GoogleToken):
    try:
        # 1. 전달받은 토큰이 진짜인지 Firebase를 통해 검증
        decoded_token = auth.verify_id_token(request.token)
        
        # 2. 검증이 완료되면 유저 정보 빼내기
        uid = decoded_token.get('uid')
        email = decoded_token.get('email')
        name = decoded_token.get('name', '이름없음')

        # ✅ TODO: 여기서 데이터베이스(DB)를 조회합니다.
        # 1. DB에 이 email(또는 uid)이 없으면 -> 회원가입 처리 (DB에 저장)
        # 2. DB에 이미 있으면 -> 로그인 처리
        
        print(f"로그인 시도 유저: {name} ({email}) / UID: {uid}")

        # 3. 성공 응답 (실제로는 여기서 우리 서비스만의 JWT 토큰을 새로 만들어 줍니다)
        return {
            "message": "구글 로그인 성공",
            "user_name": name,
            "email": email
        }

    except Exception as e:
        # 토큰이 조작되었거나 만료된 경우
        print("토큰 검증 에러:", e)
        raise HTTPException(status_code=401, detail="유효하지 않은 구글 토큰입니다.")

@app.post("/api/login")
def login(request: LoginRequest):
    # 임시 데이터베이스 역할 (실제로는 여기서 DB를 조회합니다)
    db_user = "admin"
    db_pass = "1234"

    # 아이디와 비밀번호 확인
    if request.username == db_user and request.password == db_pass:
        return {"message": f"{request.username}님, 환영합니다!", "token": "fake-jwt-token-123"}
    else:
        # 틀렸을 경우 에러(401) 반환
        raise HTTPException(status_code=401, detail="아이디 또는 비밀번호가 틀렸습니다.")