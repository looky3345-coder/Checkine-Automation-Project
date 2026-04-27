from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from database import get_db, get_kst_now
from models import Attendance
from schema import CheckInRequest, CheckOutRequest
from ai_service import analyze_commute_pattern, analyze_monthly_stats, analyze_work_hours, generate_weekly_scrum_report
from models import MonthlyReport, User
from pydantic import BaseModel
from typing import Optional

router = APIRouter(prefix="/api/attendance", tags=["Attendance"])

class CheckOutRequest(BaseModel):
    attendance_id: int
    daily_memo: Optional[str] = None

@router.get("/today/{user_id}")
def get_today_attendance(user_id: int, db: Session = Depends(get_db)):
    today_str = get_kst_now().strftime("%Y-%m-%d")
    record = db.query(Attendance).filter(Attendance.user_id == user_id, Attendance.date == today_str).first()
    return {"status": record.status if record else "BEFORE_WORK", "record": record}

@router.post("/check-in")
def check_in(req: CheckInRequest, db: Session = Depends(get_db)):
    today_str = get_kst_now().strftime("%Y-%m-%d")
    if db.query(Attendance).filter(Attendance.user_id == req.user_id, Attendance.date == today_str).first():
        raise HTTPException(status_code=400, detail="이미 오늘 출근 처리되었습니다.")
    
    now = get_kst_now()
    ai_insight = analyze_commute_pattern(db, req.user_id, now)
    new_record = Attendance(user_id=req.user_id, date=today_str, check_in_time=now.replace(tzinfo=None), status="WORKING", check_in_message=ai_insight)
    db.add(new_record); db.commit(); db.refresh(new_record)
    return {"message": "출근 완료", "record": new_record}

@router.put("/check-out")
def check_out(req: CheckOutRequest, db: Session = Depends(get_db)):
    record = db.query(Attendance).filter(Attendance.id == req.attendance_id).first()
    if not record or record.status == "DONE": 
        raise HTTPException(status_code=400, detail="잘못된 요청")
    
    # 💡 2. 마이크로초 제거 (MySQL DATETIME 충돌 에러 방지)
    now = get_kst_now().replace(microsecond=0)
    record.check_out_time = now.replace(tzinfo=None)
    
    # 상태 변경
    record.status = "DONE"
    
    # 💡 3. 프론트에서 넘겨준 한 줄 메모가 있다면 DB에 저장
    if req.daily_memo:
        record.daily_memo = req.daily_memo

    # 💡 4. 근무 시간 계산 및 AI 퇴근 메시지 분석 (기존 로직 완벽 유지)
    record.work_seconds = int((record.check_out_time - record.check_in_time).total_seconds())
    record.check_out_message = analyze_work_hours(db, record.user_id, record.work_seconds)
    
    db.commit()
    db.refresh(record)
    
    return {"message": "퇴근 완료", "record": record}


@router.get("/calendar/{user_id}")
def get_monthly_calendar(user_id: int, year: str, month: str, db: Session = Depends(get_db)):
    records = db.query(Attendance).filter(Attendance.user_id == user_id, Attendance.date.startswith(f"{year}-{month}")).all()
    data = [{"id": r.id, "date": r.date, "status": r.status, "check_in_time": r.check_in_time.strftime("%H:%M") if r.check_in_time else None, "check_out_time": r.check_out_time.strftime("%H:%M") if r.check_out_time else None, "check_in_message": r.check_in_message, "check_out_message": r.check_out_message} for r in records]
    return {"year": year, "month": month, "total_days": len(records), "records": data}

# routers/attendance.py

@router.get("/stats/{user_id}")
def get_user_stats(user_id: int, db: Session = Depends(get_db)):
    today = get_kst_now()
    current_month = today.strftime("%Y-%m")
    
    # 💡 1. 사용자 정보 조회 (이름 가져오기)
    user = db.query(User).filter(User.id == user_id).first()
    # DB의 실제 컬럼명에 맞게 user.name 또는 user.username 등으로 수정해 주세요.
    user_name = user.name if user else "사용자" 

    # 2. 이번 달 전체 기록 조회
    records = db.query(Attendance).filter(
        Attendance.user_id == user_id, 
        Attendance.date.startswith(current_month)
    ).all()
    
    if not records: 
        # 💡 기록이 없더라도 이름은 프론트엔드에 전달하는 것이 좋습니다.
        return {"has_data": False, "user_name": user_name} 

    # --- [계산 로직 시작] ---
    total_days = len(records)
    total_seconds = sum((r.work_seconds or 0) for r in records)
    total_work_hours = round(total_seconds / 3600, 1)
    avg_hours = round(total_work_hours / total_days, 1)
    
    # 평균 출근 시간 계산 (HH:MM 포맷)
    check_in_times = [r.check_in_time for r in records if r.check_in_time]
    if check_in_times:
        avg_minutes = sum(t.hour * 60 + t.minute for t in check_in_times) / len(check_in_times)
        avg_check_in = f"{int(avg_minutes // 60):02d}:{int(avg_minutes % 60):02d}"
    else:
        avg_check_in = "--:--"

    # 최근 7일 차트 데이터 준비
    recent = db.query(Attendance).filter(Attendance.user_id == user_id).order_by(Attendance.date.desc()).limit(7).all()
    chart = [{"date": r.date[5:], "hours": round((r.work_seconds or 0) / 3600, 1)} for r in reversed(recent)]
    # --- [계산 로직 끝] ---

    # 3. 캐싱 로직: 오늘 이미 생성된 리포트가 있는지 확인
    existing_report = db.query(MonthlyReport).filter(
        MonthlyReport.user_id == user_id,
        MonthlyReport.year_month == current_month
    ).first()

    if existing_report and existing_report.updated_at.date() == today.date():
        ai_report = existing_report.report_content
        print(f"DEBUG: [{user_name}({user_id})] 캐시된 리포트 사용")
    else:
        # 💡 팁: analyze_monthly_stats 함수에 user_name을 인자로 넘겨주면, 
        # AI가 "홍길동님의 리포트입니다" 하고 더 똑똑하게 대답할 수 있습니다!
        ai_report = analyze_monthly_stats(total_days, avg_check_in, avg_hours, chart)
        
        if existing_report:
            existing_report.report_content = ai_report
            existing_report.updated_at = today 
        else:
            new_report = MonthlyReport(
                user_id=user_id,
                year_month=current_month,
                report_content=ai_report,
                updated_at=today
            )
            db.add(new_report)
        
        db.commit()
        print(f"DEBUG: [{user_name}({user_id})] 신규 AI 리포트 생성 완료")

    # 4. 프론트엔드 규격에 맞춰 리턴
    return {
        "has_data": True,
        "user_name": user_name, # 💡 최종 반환 데이터에 이름 추가!
        "summary": {
            "total_days": total_days,
            "avg_work_hours": avg_hours,
            "total_work_hours": total_work_hours,
            "avg_check_in": avg_check_in
        },
        "chart_data": chart,
        "ai_report": ai_report
    }

@router.get("/weekly-report/{user_id}")
def get_weekly_report(user_id: int, db: Session = Depends(get_db)):
    # 1. 유저 정보 가져오기
    user = db.query(User).filter(User.id == user_id).first()
    user_name = user.name if user else "팀원"

    # 2. 이번 주 월요일부터 일요일까지의 날짜 계산 (간단히 최근 7일로 구현 가능)
    today = get_kst_now()
    start_of_week = today - timedelta(days=today.weekday()) # 월요일
    
    # 3. 이번 주 출퇴근 기록 조회
    records = db.query(Attendance).filter(
        Attendance.user_id == user_id,
        Attendance.date >= start_of_week.strftime("%Y-%m-%d"),
        Attendance.date <= today.strftime("%Y-%m-%d")
    ).order_by(Attendance.date.asc()).all()

    if not records:
        return {"has_data": False, "message": "이번 주 근무 기록이 없습니다."}

    # 4. AI에게 던져줄 포맷으로 데이터 가공
    weekly_data = []
    for r in records:
        weekly_data.append({
            "date": r.date,
            "hours": (r.work_seconds or 0) / 3600,
            "memo": r.daily_memo
        })

    # 5. AI 호출하여 마크다운 리포트 생성
    ai_report = generate_weekly_scrum_report(user_name, weekly_data)

    return {
        "has_data": True,
        "report_content": ai_report
    }
