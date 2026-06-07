from google import genai
from sqlalchemy.orm import Session
from datetime import datetime
from models.attendance import Attendance
from utils.kst import get_kst_now
from google.genai.errors import APIError
from services.slack_service import get_today_deep_work_metrics
import time
# 🚨 주의: 실제 서비스 배포 시 API 키는 .env 파일로 숨기는 것을 권장합니다!
GEMINI_API_KEY = "AIzaSyA8pwd_frX0BpueSfdl34fCMr1jB3_7plE" 

# 💡 모델 객체 생성 방식이 Client 인스턴스 방식으로 변경되었습니다.
client = genai.Client(api_key=GEMINI_API_KEY)
MODEL_ID = 'gemini-2.5-flash-lite'

def generate_with_retry(prompt, max_retries=5):
    """503 에러 발생 시 최대 max_retries 만큼 재시도하는 래퍼 함수"""
    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model=MODEL_ID,
                contents=prompt
            )
            return response.text.strip()
            
        except APIError as e:
            if e.code in [503, 429]:
                # 대기 시간을 2초 -> 4초 -> 8초 -> 16초로 더 길게 줍니다.
                wait_time = 2 ** (attempt + 1) 
                print(f"🚨 서버 과부하 감지 (503/429). {wait_time}초 후 재시도 합니다... ({attempt + 1}/{max_retries})")
                time.sleep(wait_time)
                continue
            else:
                raise e
        except Exception as e:
            raise e

    raise Exception("Gemini 서버가 현재 너무 혼잡하여 응답할 수 없습니다.")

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
    너는 스마트 근태 관리 시스템 'Checkine'의 AI 매니저야. 
    오늘의 주인공은 파이썬을 주력으로 사용하는 'QA 엔지니어'이자 '자동화 스크립트 전문가'야.

    [상황 데이터]
    - 오늘 요일: {day_of_week}
    - 평소보다: {abs(int(diff_minutes))}분 {'늦게' if diff_minutes > 0 else '일찍'} 체크인함
    - 어제 상황: {yesterday_context}

    [출력 규칙]
    1. 1~2문장의 유머러스한 대화체로 말해. (반말/존댓말 섞인 친근한 어투)
    2. IT/개발/QA 용어를 하나 이상 섞어서 비유해. (예: 버그, asyncio, Selenium, 배포, 핫픽스, 롤백, 무한루프 등)
    3. 이모지를 2개 이상 꼭 섞어줘.
    """
    try:
        # 💡 호출 방식이 client.models.generate_content 로 변경되었습니다.
        response = client.models.generate_content(
            model=MODEL_ID,
            contents=prompt
        )
        return response.text.strip()
    except Exception as e:
        print(f"GEMINI ERROR: {str(e)}") 
        return "AI 매니저가 잠시 디버깅 중이에요! 🛠️ 곧 위트 있는 분석을 가져올게요."


def analyze_work_hours(db: Session, user_id: int, current_work_seconds: int):
    past_records = db.query(Attendance).filter(Attendance.user_id == user_id, Attendance.status == "DONE").order_by(Attendance.id.desc()).limit(5).all()
    if len(past_records) < 3: return "오늘 하루도 정말 고생 많으셨습니다! 조심히 들어가세요. 🌙"
    
    total_seconds = sum((record.work_seconds or 0) for record in past_records)
    avg_seconds = total_seconds / len(past_records)
    diff_minutes = (current_work_seconds - avg_seconds) / 60
    day_of_week = get_kst_now().strftime("%A")
    hours = current_work_seconds / 3600

    slack_metrics = get_today_deep_work_metrics() or {"dnd_active": False, "status_text": ""}
    dnd_status = "Used Deepwork" if slack_metrics.get("dnd_active") else "Not Used"

    prompt = f"""
    너는 AI 비서 'Checkine'이야. 오늘 하루 고생한 QA 엔지니어에게 퇴근 인사를 해줘.
    - 요일: {day_of_week}
    - 오늘 총 근무시간: {hours:.1f}시간
    - 평소보다 근무량 차이: {int(diff_minutes)}분
    - 슬랙 방해금지(DND) 사용 여부: {dnd_status}
    - 오늘 슬랙 상태창 메시지: {slack_metrics.get('status_text')}

    위 데이터를 바탕으로 오늘의 '딥워크 몰입도'를 평가하는 퇴근 멘트를 짧게 한 문장으로 말해줘. 😊
    추가 사항 : "만약 총 근무시간이 5시간 이하라면, 반차나 특별한 일정이 있었을 수 있으므로 '몰입도 부족'을 지적하기보다는 가벼운 안부를 묻는 방향으로 작성할 것."
    """
    try:
        # 💡 여기도 신규 문법 적용
        response = client.models.generate_content(
            model=MODEL_ID,
            contents=prompt
        )
        return response.text.strip()
    except Exception as e:
        print(f"GEMINI ERROR: {str(e)}") 
        return "AI 매니저가 잠시 디버깅 중이에요! 🛠️ 곧 위트 있는 분석을 가져올게요."


def analyze_monthly_stats(total_days, avg_check_in, avg_work_hours, chart_data):
    recent_hours = [d["hours"] for d in chart_data]
    
    # 💡 1. 현재 한국 시간 기준으로 연도와 월 추출
    today = get_kst_now()
    current_year = today.year
    current_month = today.month

    slack_metrics = get_today_deep_work_metrics() or {"dnd_active": False, "status_text": ""}

    # 💡 2. 프롬프트에 명시적으로 보고서 기준 날짜를 박아줍니다.
    prompt = f"""
    AI 매니저 'Checkine' 월간 리포트를 마크다운 형식으로 작성해줘. 
    
    [보고서 기본 데이터]
    - 보고 기준 연월: {current_year}년 {current_month}월
    - 총 출석: {total_days}일
    - 평균 출근 시간: {avg_check_in}
    - 평균 근무 시간: {avg_work_hours}시간
    - 최근 근무 시간 트렌드: {recent_hours}
    - 오늘의 슬랙 상태창 : {slack_metrics.get('status_text')}
    
    주의: 반드시 주어진 '보고 기준 연월'을 사용하여 리포트 제목과 기간을 명시할 것.
    """
    
    try:
        response = client.models.generate_content(
            model=MODEL_ID,
            contents=prompt
        )
        return response.text.strip()
    except Exception as e:
        print(f"GEMINI ERROR: {str(e)}") 
        return "AI 매니저가 잠시 디버깅 중이에요! 🛠️ 곧 위트 있는 분석을 가져올게요."
    

def generate_weekly_scrum_report(user_name: str, weekly_records: list):
    """일주일치 메모와 근무 시간을 바탕으로 주간 보고서를 생성합니다."""
    
    # AI에게 던져줄 데이터를 보기 좋게 텍스트로 정리
    records_text = ""
    total_hours = 0
    
    for r in weekly_records:
        date_str = r['date']
        hours = round(r['hours'], 1)
        memo = r['memo'] or "특별한 메모 없음"
        
        records_text += f"- {date_str} ({hours}시간 근무): {memo}\n"
        total_hours += hours

    prompt = f"""
    너는 IT 회사의 훌륭한 AI 매니저 'Checkine'이야.
    아래는 우리 팀 '{user_name}' 님의 이번 주 일일 업무 메모와 근무 시간 데이터야.
    
    [이번 주 업무 데이터]
    {records_text}
    총 근무 시간: {total_hours:.1f}시간
    
    이 데이터를 바탕으로 팀장님이나 동료들에게 바로 공유할 수 있는 [주간 업무 스크럼 보고서]를 작성해줘.
    
    [작성 규칙]
    1. 마크다운 포맷을 사용해서 가독성 좋게 작성해 (제목, 불릿 포인트 등).
    2. 파편화된 일일 메모들을 논리적으로 묶어서 '핵심 성과'와 '진행 상황'으로 분류해줘.
    3. 총 근무 시간 데이터를 바탕으로 '이번 주 몰입도 요약'을 덧붙여줘.
    4. 프로페셔널하지만 딱딱하지 않은, IT 스타트업 느낌의 세련된 문투를 사용해줘.
    """
    
    try:
        # 우리가 만들어둔 재시도 함수 사용!
        return generate_with_retry(prompt)
    except Exception as e:
        print(f"WEEKLY REPORT AI ERROR: {str(e)}")
        return "보고서 생성 중 오류가 발생했습니다. 잠시 후 다시 시도해주세요."