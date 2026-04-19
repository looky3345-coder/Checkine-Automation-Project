import google.generativeai as genai
from sqlalchemy.orm import Session
from datetime import datetime
from models import Attendance
from database import get_kst_now

GEMINI_API_KEY = "AIzaSyA8pwd_frX0BpueSfdl34fCMr1jB3_7plE" 
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-2.5-flash-lite')

def analyze_commute_pattern(db: Session, user_id: int, current_time: datetime):
    past_records = db.query(Attendance).filter(
        Attendance.user_id == user_id,
        Attendance.date < current_time.strftime("%Y-%m-%d")
    ).order_by(Attendance.date.desc()).limit(5).all()

    if len(past_records) < 3:
        return "아직 패턴을 분석하기엔 데이터가 부족해요. (최소 3일의 기록 필요)"

    total_minutes = sum((record.check_in_time.hour * 60 + record.check_in_time.minute) for record in past_records)
    avg_minutes = total_minutes / len(past_records)
    current_minutes = current_time.hour * 60 + current_time.minute
    diff_minutes = current_minutes - avg_minutes

    yesterday_record = past_records[0]
    yesterday_context = "특이사항 없음"
    if yesterday_record.check_out_time:
        if yesterday_record.check_out_time.hour >= 20:
            yesterday_context = f"어제 밤 {yesterday_record.check_out_time.hour}시 넘어서 야근함"
        elif yesterday_record.work_seconds and yesterday_record.work_seconds > (9 * 3600):
            yesterday_context = "어제 9시간 이상 길게 근무함"
        else:
            yesterday_context = "어제 정상적으로 칼퇴근함"

    day_of_week = current_time.strftime("%A")
    prompt = f"""
    너는 개발팀의 멘탈 케어를 담당하는 유머러스하고 다정한 AI 매니저 'Checkine'이야.
    딱딱한 보고서 어투는 절대 금지! 1~2문장의 가벼운 대화체로, 이모지를 꼭 섞어서 말해줘.
    파이썬 개발자나 IT 직군이 공감할 만한 기술적 비유를 섞어주면 완벽해.
    오늘 요일: {day_of_week}, 평소보다 {int(diff_minutes)}분 {'늦게' if diff_minutes > 0 else '일찍'} 출근함. 어제: {yesterday_context}
    """
    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except:
        return "오늘도 활기찬 하루 보내세요! ✨"

def analyze_work_hours(db: Session, user_id: int, current_work_seconds: int):
    past_records = db.query(Attendance).filter(Attendance.user_id == user_id, Attendance.status == "DONE").order_by(Attendance.id.desc()).limit(5).all()
    if len(past_records) < 3: return "오늘 하루도 정말 고생 많으셨습니다! 조심히 들어가세요. 🌙"
    
    total_seconds = sum((record.work_seconds or 0) for record in past_records)
    avg_seconds = total_seconds / len(past_records)
    diff_minutes = (current_work_seconds - avg_seconds) / 60
    day_of_week = get_kst_now().strftime("%A")

    prompt = f"당신은 AI 비서 'Checkine'입니다. 오늘 고생한 직원에게 따뜻한 퇴근 인사 1문장. 요일: {day_of_week}, 근무차이: {int(diff_minutes)}분"
    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except:
        return "오늘 하루도 정말 고생 많으셨습니다! 조심히 들어가세요. 🌙"

def analyze_monthly_stats(total_days, avg_check_in, avg_work_hours, chart_data):
    recent_hours = [d["hours"] for d in chart_data]
    prompt = f"AI 매니저 'Checkine' 리포트 작성. 이번달 {total_days}일 출석, 평균출근 {avg_check_in}, 평균근무 {avg_work_hours}시간. 트렌드: {recent_hours}"
    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except:
        return "현재 데이터를 열심히 분석하고 있습니다. 오늘도 안정적인 하루 보내세요! ✨"