from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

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