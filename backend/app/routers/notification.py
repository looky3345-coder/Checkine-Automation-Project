from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from slack import send_slack_notification # 상위 폴더의 slack.py 호출

router = APIRouter(prefix="/api/notifications", tags=["Notification"])

class SlackRequest(BaseModel):
    userName: str
    status: str
    ai_message: str = ""

@router.post("/slack")
async def notify_slack(data: SlackRequest):
    try:
        print(f"DEBUG: 데이터 수신 완료 -> {data}")
        # 함수 호출
        status_code = send_slack_notification(data.userName, data.status, data.ai_message)
        
        if status_code == 200:
            return {"message": "Success"}
        else:
            # 슬랙 서버에서 거부했을 경우 (예: 400 Bad Request)
            raise HTTPException(status_code=status_code, detail="Slack API rejected the request")
            
    except Exception as e:
        # 💡 여기서 진짜 에러(Traceback)를 터미널에 찍어줍니다.
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))