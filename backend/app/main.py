from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import urllib.parse
from sqlalchemy import create_engine, func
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
    # 1. 과거 5일치 데이터 가져오기
    past_records = db.query(Attendance).filter(
        Attendance.user_id == user_id,
        Attendance.date < current_time.strftime("%Y-%m-%d")
    ).order_by(Attendance.date.desc()).limit(5).all()

    if len(past_records) < 3:
        return "아직 패턴을 분석하기엔 데이터가 부족해요. (최소 3일의 기록 필요)"

    # 2. 평균 출근 시간 계산
    total_minutes = sum((record.check_in_time.hour * 60 + record.check_in_time.minute) for record in past_records)
    avg_minutes = total_minutes / len(past_records)
    current_minutes = current_time.hour * 60 + current_time.minute
    diff_minutes = current_minutes - avg_minutes

    # 3. 💡 [핵심 추가] 바로 어제의 데이터 분석
    yesterday_record = past_records[0] # 내림차순 정렬이므로 0번 인덱스가 가장 최근(어제)
    yesterday_context = "특이사항 없음"
    
    if yesterday_record.check_out_time:
        # 어제 저녁 8시(20시) 이후에 퇴근했다면 야근으로 간주
        if yesterday_record.check_out_time.hour >= 20:
            yesterday_context = f"어제 밤 {yesterday_record.check_out_time.hour}시 넘어서 야근함"
        elif yesterday_record.work_seconds and yesterday_record.work_seconds > (9 * 3600):
            yesterday_context = "어제 9시간 이상 길게 근무함"
        else:
            yesterday_context = "어제 정상적으로 칼퇴근함"

    day_of_week = current_time.strftime("%A")

    # 4. 💡 더 정교해진 시스템 프롬프트
    prompt = f"""
    너는 개발팀의 멘탈 케어를 담당하는 유머러스하고 다정한 AI 매니저 'Checkine'이야.
    딱딱한 보고서 어투는 절대 금지! 1~2문장의 가벼운 대화체로, 이모지를 꼭 섞어서 말해줘.
    파이썬 개발자나 IT 직군이 공감할 만한 기술적 비유(빌드, 배포, 버그, 캐시 등)를 섞어주면 완벽해.

    [현재 유저 상태]
    - 오늘 요일: {day_of_week}
    - 평소보다 {int(diff_minutes)}분 {'늦게' if diff_minutes > 0 else '일찍'} 출근함.
    - 어제 상태: {yesterday_context}

    [반응 가이드라인]
    1. 어제 야근했는데 오늘 일찍 왔다면: 체력을 걱정하며 무리하지 말라는 따뜻한 격려 (예: "밤늦게까지 빌드하시더니 일찍 오셨네요! 오늘은 메모리 누수 조심하세요 ☕")
    2. 평소보다 매우 일찍 왔다면: 극찬과 함께 열정을 칭찬
    3. 월요일이라면: 한 주의 시작을 응원하는 긍정적인 메시지
    4. 어제 칼퇴하고 오늘 정시에 왔다면: 안정적인 리듬을 칭찬
    """

    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        print("AI 생성 오류:", e)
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

def analyze_monthly_stats(total_days: int, avg_check_in: str, avg_work_hours: float, chart_data: list):
    # 차트 데이터에서 근무 시간만 추출 (예: [8.5, 9.2, 10.1])
    recent_hours = [d["hours"] for d in chart_data]
    
    prompt = f"""
    너는 개발팀의 멘탈과 근태를 케어하는 다정한 AI 매니저 'Checkine'이야.
    유저의 이번 달 전체 근태 통계를 바탕으로 종합 리포트(조언)를 2~3문장으로 작성해줘.
    IT 업계 용어(리팩토링, 최적화, 런타임, 오버클럭 등)를 센스있게 활용해줘.

    [통계 데이터]
    - 이번 달 출석 일수: {total_days}일
    - 평균 출근 시간: {avg_check_in}
    - 일평균 근무 시간: {avg_work_hours}시간
    - 최근 일별 근무 시간 트렌드: {recent_hours}

    [가이드라인]
    1. 일평균 근무가 9시간이 넘거나 최근 트렌드가 상승세(야근 증가)라면 번아웃을 경고하며 '시스템 강제 종료'를 권장해.
    2. 출근 시간이 일정하다면 "안정적인 런타임"이나 "캐시 히트율이 높다" 같은 표현으로 칭찬해.
    3. 친근하고 따뜻한 존댓말을 사용하고, 이모지를 적절히 섞어줘.
    """
    
    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        print("AI 통계 리포트 생성 오류:", e)
        return "현재 데이터를 열심히 분석하고 있습니다. 오늘도 안정적인 하루 보내세요! ✨"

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

# ==========================================
# 7. API 라우터 (캘린더 조회 파트)
# ==========================================
@app.get("/api/attendance/calendar/{user_id}")
def get_monthly_calendar(
    user_id: int, 
    year: str = Query(..., description="연도 (예: 2026)"), 
    month: str = Query(..., description="월 (예: 04)"), 
    db: Session = Depends(get_db)
):
    # 검색할 날짜 접두사 만들기 (예: "2026-04")
    year_month = f"{year}-{month}"
    
    # 해당 유저의 특정 연-월에 해당하는 모든 기록 가져오기
    records = db.query(Attendance).filter(
        Attendance.user_id == user_id,
        Attendance.date.startswith(year_month)
    ).order_by(Attendance.date.asc()).all()
    
    # 프론트엔드에서 달력을 그리기 편하게 가공해서 보내주기
    calendar_data = []
    for r in records:
        calendar_data.append({
            "id": r.id,
            "date": r.date,
            "status": r.status,
            # 시간을 보기 좋게 시:분 형태로 자르기
            "check_in_time": r.check_in_time.strftime("%H:%M") if r.check_in_time else None,
            "check_out_time": r.check_out_time.strftime("%H:%M") if r.check_out_time else None,
            "check_in_message": r.check_in_message,
            "check_out_message": r.check_out_message
        })
        
    return {
        "year": year,
        "month": month,
        "total_days": len(records),
        "records": calendar_data
    }

@app.get("/api/attendance/stats/{user_id}")
def get_user_stats(user_id: int, db: Session = Depends(get_db)):
    today = get_kst_now()
    first_day_of_month = today.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    
    # 1. 이번 달 모든 기록 가져오기
    records = db.query(Attendance).filter(
        Attendance.user_id == user_id,
        Attendance.check_in_time >= first_day_of_month
    ).all()

    if not records:
        return {"has_data": False}

    # 2. 통계 계산
    total_days = len(records)
    total_seconds = sum(r.work_seconds for r in records if r.work_seconds)
    avg_work_hours = round((total_seconds / total_days) / 3600, 1) if total_days > 0 else 0
    
    check_in_minutes = [(r.check_in_time.hour * 60 + r.check_in_time.minute) for r in records]
    avg_check_in_min = sum(check_in_minutes) / total_days
    avg_check_in_str = f"{int(avg_check_in_min // 60):02d}:{int(avg_check_in_min % 60):02d}"

    recent_7_days = db.query(Attendance).filter(
        Attendance.user_id == user_id
    ).order_by(Attendance.date.desc()).limit(7).all()
    
    chart_data = [
        {"date": r.date[5:], "hours": round(r.work_seconds / 3600, 1)} 
        for r in reversed(recent_7_days)
    ]

    # 💡 [핵심 추가] AI에게 통계 데이터를 던져서 맞춤형 리포트 생성!
    ai_report_text = analyze_monthly_stats(total_days, avg_check_in_str, avg_work_hours, chart_data)

    return {
        "has_data": True,
        "summary": {
            "total_days": total_days,
            "avg_check_in": avg_check_in_str,
            "total_work_hours": round(total_seconds / 3600, 1),
            "avg_work_hours": avg_work_hours
        },
        "chart_data": chart_data,
        "ai_report": ai_report_text # 💡 응답에 추가
    }