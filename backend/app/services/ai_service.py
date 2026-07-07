from groq import Groq, APIStatusError
from sqlalchemy.orm import Session
from datetime import datetime
from models.attendance import Attendance
from utils.kst import get_kst_now
from services.slack_service import get_today_deep_work_metrics
import time

import os
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
client = Groq(api_key=GROQ_API_KEY)
MODEL_ID = "llama-3.3-70b-versatile"

SYSTEM_KO = "당신은 근태 관리 AI 'Checkine'입니다. 반드시 한국어로만 답변하세요. 영어, 러시아어, 중국어 등 다른 언어 사용은 절대 금지입니다."

def generate_with_retry(prompt, max_retries=5, system_prompt=SYSTEM_KO, max_tokens=None):
    """429(rate limit) 에러 발생 시 최대 max_retries 만큼 재시도하는 래퍼 함수"""
    for attempt in range(max_retries):
        try:
            kwargs = dict(
                model=MODEL_ID,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ]
            )
            if max_tokens:
                kwargs["max_tokens"] = max_tokens
            response = client.chat.completions.create(**kwargs)
            return response.choices[0].message.content.strip()

        except APIStatusError as e:
            if e.status_code in [429, 503]:
                wait_time = 2 ** (attempt + 1)
                print(f"🚨 Groq 과부하 감지 ({e.status_code}). {wait_time}초 후 재시도... ({attempt + 1}/{max_retries})")
                time.sleep(wait_time)
                continue
            else:
                raise e
        except Exception as e:
            raise e

    raise Exception("Groq 서버가 현재 너무 혼잡하여 응답할 수 없습니다.")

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

    # 120분 초과 차이는 "매우 다른 시간"으로 처리 (이상값 방지)
    if abs(diff_minutes) > 120:
        diff_desc = f"평소와 매우 다른 시간에 {'늦게' if diff_minutes > 0 else '일찍'} 출근함"
    else:
        diff_desc = f"평소보다 {abs(int(diff_minutes))}분 {'늦게' if diff_minutes > 0 else '일찍'} 체크인함"

    yesterday_record = past_records[0]
    yesterday_context = "특이사항 없음"
    if yesterday_record.check_out_time:
        if yesterday_record.check_out_time.hour >= 20:
            yesterday_context = f"어제 밤 {yesterday_record.check_out_time.hour}시 넘어서 야근함"
        elif yesterday_record.work_seconds and yesterday_record.work_seconds > (9 * 3600):
            yesterday_context = "어제 9시간 이상 길게 근무함"
        else:
            yesterday_context = "어제 정상적으로 칼퇴근함"

    요일_map = {"Monday": "월요일", "Tuesday": "화요일", "Wednesday": "수요일",
               "Thursday": "목요일", "Friday": "금요일", "Saturday": "토요일", "Sunday": "일요일"}
    day_of_week = 요일_map.get(current_time.strftime("%A"), current_time.strftime("%A"))
    prompt = f"""아래 [출력 예시]와 똑같은 스타일로, [상황]에 맞는 출근 인사를 작성해.

[출력 예시 — 이 형식을 반드시 따를 것]
예시1: "오늘은 목요일인데 이렇게 일찍 출근하다니, 완전 자동화 배포 스크립트급이야! 🚀 오늘도 버그 없이 순항하길 바랄게! 😄"
예시2: "수요일 아침부터 핫픽스 올리듯 빠르게 등장했네, 역시 QA 장인답다! ⚡ 오늘 하루도 롤백 없는 하루 되길! 🙌"
예시3: "평소보다 조금 늦었지만 Selenium처럼 정확하게 제시간에 나타났어! 😎 오늘도 꼼꼼한 하루 기대할게! 🎯"

[절대 하면 안 되는 것]
- 영어 단어를 문장 중간에 섞기 ("Already", "Keep going" 등)
- 한자나 일본어 섞기 ("突然", "自動" 등)
- 숫자(몇 분, 몇 시간)를 임의로 만들어 넣기
- 3문장 이상 작성

[상황]
- 요일: {day_of_week}
- 출근 상황: {diff_desc}
- 어제 상황: {yesterday_context}

위 상황에 맞게 예시와 같은 스타일로 딱 2문장만 작성해:"""
    try:
        return generate_with_retry(prompt, max_tokens=120)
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

    요일_map = {"Monday": "월요일", "Tuesday": "화요일", "Wednesday": "수요일",
               "Thursday": "목요일", "Friday": "금요일", "Saturday": "토요일", "Sunday": "일요일"}
    day_of_week = 요일_map.get(day_of_week, day_of_week)
    work_summary = f"오늘 {hours:.1f}시간 근무"
    if hours <= 5:
        work_summary += " (반차 또는 단축 근무 가능성)"
    prompt = f"""아래 [출력 예시]와 똑같은 스타일로, [상황]에 맞는 퇴근 인사를 작성해.

[출력 예시 — 이 형식을 반드시 따를 것]
예시1: "오늘도 버그 없이 전 기능을 배포한 것처럼 완벽한 하루였어, 수고했어! 🌙"
예시2: "딥워크 모드로 집중한 덕분에 오늘 하루 무결점 릴리즈 성공, 퇴근하자! 🎉"
예시3: "오늘은 일찍 마무리하는 날이네, 내일을 위한 재충전 타임이야! 😊"

[절대 하면 안 되는 것]
- 영어 단어를 문장 중간에 섞기
- 한자나 일본어 섞기
- 2문장 이상 작성

[상황]
- 요일: {day_of_week}
- {work_summary}
- 딥워크 집중 여부: {'집중함' if dnd_status == 'Used Deepwork' else '집중 안 함'}
- 슬랙 상태창: {slack_metrics.get('status_text') or '없음'}

위 상황에 맞게 예시와 같은 스타일로 딱 1문장만 작성해:"""
    try:
        return generate_with_retry(prompt, max_tokens=80)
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
        return generate_with_retry(prompt)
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