from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from database import engine, Base
from core.firebase_config import init_firebase
from routers import auth, attendance, user, admin, notification, leave
from app.middleware.tenant import TenantMiddleware

# DB 테이블 생성
Base.metadata.create_all(bind=engine)

# Firebase 초기화
init_firebase()

app = FastAPI(title="Checkine AI System")

# 미들웨어
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://checkine.org",
    "http://localhost:3000", # 로컬 개발용
    "http://localhost:5173",],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Tenant 미들웨어 추가
app.add_middleware(TenantMiddleware)


# 정적 파일 경로
app.mount("/static", StaticFiles(directory="static"), name="static")

# 라우터 연결
app.include_router(auth.router)
app.include_router(attendance.router)
app.include_router(user.router)
app.include_router(admin.router)
app.include_router(notification.router)
app.include_router(leave.router)

@app.get("/")
def root():
    return {"message": "Checkine API Server is Running!"}

@app.get("/api/health")
def health_check():
    return {"status": "ok"}