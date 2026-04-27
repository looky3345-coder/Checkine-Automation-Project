# app/services/notification_service.py
from fastapi import HTTPException
import traceback
from services.slack_service import send_slack_notification 

async def process_slack_notification(user_name: str, status: str, ai_message: str):
    try:
        print(f"DEBUG: 슬랙 전송 요청 -> {user_name}, {status}")
        
        # 실제 슬랙 전송 함수 호출
        status_code = send_slack_notification(user_name, status, ai_message)
        
        if status_code == 200:
            return {"message": "Success"}
        else:
            # 슬랙 서버에서 거부했을 경우
            raise HTTPException(status_code=status_code, detail="Slack API rejected the request")
            
    except HTTPException:
        raise # 이미 처리된 HTTP 에러는 그대로 통과
    except Exception as e:
        # 예상치 못한 에러(Traceback) 출력
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))