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
    id = Column(Integer, primary_key=True, index=True)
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

# ==========================================
#  AI 근태 패턴 분석 헬퍼 함수
# ==========================================
def analyze_commute_pattern(db: Session, user_id: int, current_time: datetime):
    # 최근 5번의 출근 기록을 가져옵니다 (오늘 제외)
    past_records = db.query(Attendance).filter(
        Attendance.user_id == user_id,
        Attendance.date < current_time.strftime("%Y-%m-%d")
    ).order_by(Attendance.id.desc()).limit(5).all()

    # 데이터가 부족할 때의 처리
    if len(past_records) < 3:
        return "아직 패턴을 분석하기엔 데이터가 부족해요. (최소 3일의 기록 필요)"

    # 과거 출근 시간들을 '자정 기준 몇 분(minute)'인지로 환산하여 평균을 구합니다.
    total_minutes = 0
    for record in past_records:
        minutes = record.check_in_time.hour * 60 + record.check_in_time.minute
        total_minutes += minutes
    
    avg_minutes = total_minutes / len(past_records)
    current_minutes = current_time.hour * 60 + current_time.minute

    # 패턴 비교 로직 (60분 이상 차이가 날 경우 이상 탐지)
    diff_minutes = current_minutes - avg_minutes

    if diff_minutes >= 60:
        return f"💡 평소 평균보다 {int(diff_minutes)}분 늦게 출근하셨네요. 혹시 오전 반차이신가요?"
    elif diff_minutes <= -60:
        return f"💡 평소 평균보다 {int(abs(diff_minutes))}분이나 일찍 오셨네요! 무리하지 마세요."
    else:
        return "✅ 늘 오시던 익숙한 시간에 출근하셨네요. 오늘도 화이팅!"
    
def analyze_work_hours(db: Session, user_id: int, current_work_seconds: int):
    # 최근 5번의 퇴근(DONE) 기록을 가져옵니다
    past_records = db.query(Attendance).filter(
        Attendance.user_id == user_id,
        Attendance.status == "DONE"
    ).order_by(Attendance.id.desc()).limit(5).all()

    if len(past_records) < 3:
        return "아직 퇴근 패턴을 분석하기엔 데이터가 부족해요."

    # 과거 평균 근무 시간(초) 계산
    total_seconds = sum((record.work_seconds or 0) for record in past_records)
    avg_seconds = total_seconds / len(past_records)

    # 차이 계산 (분 단위로 변환)
    diff_seconds = current_work_seconds - avg_seconds
    diff_minutes = diff_seconds / 60

    if diff_minutes >= 60:
        return f"🔥 평소보다 {int(diff_minutes)}분이나 더 일하셨네요! 오늘 정말 고생 많으셨습니다."
    elif diff_minutes <= -60:
        return f"🏃 평소보다 {int(abs(diff_minutes))}분 일찍 퇴근하시네요. 남은 하루 푹 쉬세요!"
    else:
        return "🌙 오늘도 평소처럼 알차게 근무하셨네요. 조심히 들어가세요!"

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