from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import urllib.parse
from sqlalchemy import create_engine
# 💡 Firebase Admin 모듈
import firebase_admin
from firebase_admin import credentials, auth

# 💡 MySQL & SQLAlchemy (출석체크용 DB) 모듈 추가
from sqlalchemy import create_engine, Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import sessionmaker, declarative_base, Session
from datetime import datetime
import pytz
from datetime import timedelta

import google.generativeai as genai
import os

# ==========================================
# 1. Firebase Admin 초기화
# ==========================================
# 주의: firebase-key.json 파일이 main.py와 같은 경로에 있어야 합니다.
cred = credentials.Certificate("firebase-key.json")
firebase_admin.initialize_app(cred)

# ==========================================
# 2. 데이터베이스 설정 (MySQL 연결)
# ==========================================
# root와 1234 자리에 본인의 MySQL 아이디/비밀번호를 넣으세요.
my_password = "Altmxpfl12"
safe_password = urllib.parse.quote_plus(my_password)
SQLALCHEMY_DATABASE_URL = "mysql+pymysql://root:Altmxpfl12@localhost:3306/check_system"

engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# --- 데이터베이스 테이블 (모델) 정의 ---
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    uid = Column(String(100), unique=True, index=True) # 구글(Firebase) 고유 ID 저장용
    name = Column(String(50))
    email = Column(String(100), unique=True, index=True)

class Attendance(Base):
    __tablename__ = "attendances"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    date = Column(String(10)) 
    check_in_time = Column(DateTime)
    check_out_time = Column(DateTime, nullable=True)
    status = Column(String(20), default="WORKING")
    work_seconds = Column(Integer, default=0)
    check_in_message = Column(String(255), nullable=True)
    check_out_message = Column(String(255), nullable=True)

# 💡 1. Gemini API 설정 (발급받은 API 키를 문자열 안에 넣어주세요)
# 실제 서비스에서는 보안을 위해 꼭 .env 파일로 빼야 합니다!
GEMINI_API_KEY = "AIzaSyA8pwd_frX0BpueSfdl34fCMr1jB3_7plE" 
genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel('gemini-2.5-flash-lite')

# ==========================================
#  AI 근태 패턴 분석 헬퍼 함수
# ==========================================
def analyze_commute_pattern(db: Session, user_id: int, current_time: datetime):
    past_records = db.query(Attendance).filter(
        Attendance.user_id == user_id,
        Attendance.date < current_time.strftime("%Y-%m-%d")
    ).order_by(Attendance.id.desc()).limit(5).all()

    if len(past_records) < 3:
        return "아직 패턴을 분석하기엔 데이터가 부족해요. (최소 3일의 기록 필요)"

    total_minutes = sum((record.check_in_time.hour * 60 + record.check_in_time.minute) for record in past_records)
    avg_minutes = total_minutes / len(past_records)
    current_minutes = current_time.hour * 60 + current_time.minute
    diff_minutes = current_minutes - avg_minutes

    day_of_week = current_time.strftime("%A") # 현재 요일 (예: Monday)

    # 💡 LLM에게 지시할 프롬프트 (명령어) 작성
    prompt = f"""
    당신은 스마트한 AI 출퇴근 비서 'Checkine(체킨)'입니다.
    당신의 임무는 직원의 출근 패턴을 분석하여 아주 재치 있고 기분 좋은 아침 인사를 건네는 것입니다.

    [상황 데이터]
    - 오늘 요일: {day_of_week}
    - 평소보다 {int(diff_minutes)}분 차이 발생

    [가이드라인]
    - 본인을 'Checkine'이라고 부르며 대화를 시작해도 좋습니다.
    - 파이썬 개발자나 IT 직군이 좋아할 만한 기술적 비유를 섞어주세요. (예: "엔진 예열 완료", "빌드 성공")
    - 응답은 반드시 1문장의 친절한 존댓말로, 이모지를 포함해 작성하세요.
    """

    try:
        # Gemini API 호출
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        print("AI 생성 오류:", e)
        # API 오류가 나더라도 서버가 뻗지 않도록 기본 메시지 반환
        return "오늘도 활기찬 하루 보내세요! ✨"

def analyze_work_hours(db: Session, user_id: int, current_work_seconds: int):
    past_records = db.query(Attendance).filter(
        Attendance.user_id == user_id,
        Attendance.status == "DONE"
    ).order_by(Attendance.id.desc()).limit(5).all()

    if len(past_records) < 3:
        return "아직 퇴근 패턴을 분석하기엔 데이터가 부족해요."

    total_seconds = sum((record.work_seconds or 0) for record in past_records)
    avg_seconds = total_seconds / len(past_records)
    diff_minutes = (current_work_seconds - avg_seconds) / 60
    
    day_of_week = get_kst_now().strftime("%A")

    # 💡 퇴근용 프롬프트 작성
    prompt = f"""
    당신은 직원의 워라밸을 수호하는 AI 비서 'Checkine'입니다.
    오늘 고생한 직원에게 따뜻한 퇴근 인사 1문장을 건네주세요.

    [상황 데이터]
    - 오늘 요일: {day_of_week}
    - 근무 시간 차이: {int(diff_minutes)}분

    [가이드라인]
    - 'Checkine'답게 스마트하고 다정하게 말하세요.
    - 야근했다면 "시스템 셧다운하고 푹 쉬세요" 같은 비유를 사용해 보세요.
    """

    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        print("AI 생성 오류:", e)
        return "오늘 하루도 정말 고생 많으셨습니다! 조심히 들어가세요. 🌙"

# 서버 켜질 때 DB에 테이블 자동 생성
Base.metadata.create_all(bind=engine)

# ==========================================
# 3. Pydantic 스키마 (프론트엔드 통신용 데이터 형식)
# ==========================================
# 기존 로그인용
class LoginRequest(BaseModel):
    username: str
    password: str

class GoogleToken(BaseModel):
    token: str

# 새로 추가된 출석체크용
class CheckInRequest(BaseModel):
    user_id: int

class CheckOutRequest(BaseModel):
    attendance_id: int

# ==========================================
# 4. FastAPI 앱 초기화 및 미들웨어
# ==========================================
app = FastAPI(title="Check System API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 실제 서비스에서는 Vue 주소(예: http://localhost:5173)만 허용
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# DB 세션 의존성 주입 (API가 호출될 때마다 DB 연결을 열고 닫아줌)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# 한국 시간 구하는 헬퍼 함수
def get_kst_now():
    return datetime.now(pytz.timezone('Asia/Seoul'))

# ==========================================
# 5. API 라우터 (인증 & 로그인 파트)
# ==========================================
@app.post("/api/auth/google")
def google_login(request: GoogleToken, db: Session = Depends(get_db)):
    try:
        # 1. 전달받은 토큰이 진짜인지 Firebase를 통해 검증
        decoded_token = auth.verify_id_token(request.token)
        
        # 2. 검증이 완료되면 유저 정보 빼내기
        uid = decoded_token.get('uid')
        email = decoded_token.get('email')
        name = decoded_token.get('name', '이름없음')

        # 💡 3. TODO 해결: DB에 회원정보 저장 및 조회 (MySQL 연동)
        user = db.query(User).filter(User.uid == uid).first()
        
        if not user:
            # DB에 없으면 새로 가입시킴 (INSERT)
            user = User(uid=uid, email=email, name=name)
            db.add(user)
            db.commit()
            db.refresh(user)
            print(f"[신규 가입] {name} ({email})")
        else:
            print(f"[기존 유저 로그인] {name} ({email})")

        # 4. 성공 응답 (프론트엔드가 출석체크에 쓸 수 있도록 user_id(DB의 PK)도 같이 넘겨줍니다)
        return {
            "message": "구글 로그인 성공",
            "user_name": name,
            "email": email,
            "user_id": user.id  # ✨ 핵심: 프론트엔드의 로컬 스토리지에 저장해두고 출석체크할 때 씁니다.
        }

    except Exception as e:
        print("토큰 검증 에러:", e)
        raise HTTPException(status_code=401, detail="유효하지 않은 구글 토큰입니다.")

@app.post("/api/login")
def login(request: LoginRequest):
    db_user = "admin"
    db_pass = "1234"
    if request.username == db_user and request.password == db_pass:
        return {"message": f"{request.username}님, 환영합니다!", "token": "fake-jwt-token-123"}
    else:
        raise HTTPException(status_code=401, detail="아이디 또는 비밀번호가 틀렸습니다.")

# ==========================================
# 6. API 라우터 (출석체크 파트)
# ==========================================
@app.get("/api/attendance/today/{user_id}")
def get_today_attendance(user_id: int, db: Session = Depends(get_db)):
    today_str = get_kst_now().strftime("%Y-%m-%d")
    record = db.query(Attendance).filter(Attendance.user_id == user_id, Attendance.date == today_str).first()
    
    if not record:
        return {"status": "BEFORE_WORK", "record": None}
    return {"status": record.status, "record": record}

@app.post("/api/attendance/check-in")
def check_in(req: CheckInRequest, db: Session = Depends(get_db)):
    today_str = get_kst_now().strftime("%Y-%m-%d")
    existing = db.query(Attendance).filter(Attendance.user_id == req.user_id, Attendance.date == today_str).first()
    if existing:
        raise HTTPException(status_code=400, detail="이미 오늘 출근 처리되었습니다.")
        
    now = get_kst_now()
    ai_insight = analyze_commute_pattern(db, req.user_id, now)
    
    new_record = Attendance(
        user_id=req.user_id,
        date=today_str,
        check_in_time=now.replace(tzinfo=None),
        status="WORKING",
        check_in_message=ai_insight # 💡 DB에 출근 AI 메시지 저장
    )
    db.add(new_record)
    db.commit()
    db.refresh(new_record)
    
    return {"message": "출근 처리되었습니다.", "record": new_record}

@app.put("/api/attendance/check-out")
def check_out(req: CheckOutRequest, db: Session = Depends(get_db)):
    record = db.query(Attendance).filter(Attendance.id == req.attendance_id).first()
    
    if not record:
        raise HTTPException(status_code=404, detail="출근 기록을 찾을 수 없습니다.")
    if record.status == "DONE":
        raise HTTPException(status_code=400, detail="이미 퇴근 처리되었습니다.")
        
    now = get_kst_now()
    record.check_out_time = now.replace(tzinfo=None)
    record.status = "DONE"
    
    # 근무 시간 계산
    time_diff = record.check_out_time - record.check_in_time
    work_seconds = int(time_diff.total_seconds())
    record.work_seconds = work_seconds
    
    # 💡 퇴근 AI 패턴 분석 및 DB 저장
    checkout_insight = analyze_work_hours(db, record.user_id, work_seconds)
    record.check_out_message = checkout_insight
    
    db.commit()
    db.refresh(record)
    
    return {"message": "퇴근 처리되었습니다.", "record": record}