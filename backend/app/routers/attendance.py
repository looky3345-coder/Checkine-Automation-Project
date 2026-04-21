from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from database import get_db, get_kst_now
from models import Attendance
from schema import CheckInRequest, CheckOutRequest
from ai_service import analyze_commute_pattern, analyze_work_hours, analyze_monthly_stats
from models import MonthlyReport, User

router = APIRouter(prefix="/api/attendance", tags=["Attendance"])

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
    if not record or record.status == "DONE": raise HTTPException(status_code=400, detail="잘못된 요청")
    
    now = get_kst_now()
    record.check_out_time = now.replace(tzinfo=None)
    record.status = "DONE"
    record.work_seconds = int((record.check_out_time - record.check_in_time).total_seconds())
    record.check_out_message = analyze_work_hours(db, record.user_id, record.work_seconds)
    db.commit(); db.refresh(record)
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