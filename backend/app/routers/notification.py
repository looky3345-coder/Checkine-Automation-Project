# app/routers/notification.py
from fastapi import APIRouter
from pydantic import BaseModel

from services import notification_service # 💡 서비스 임포트

router = APIRouter(prefix="/api/notifications", tags=["Notification"])

class SlackRequest(BaseModel):
    userName: str
    status: str
    ai_message: str = ""

@router.post("/slack")
async def notify_slack(data: SlackRequest):
    # 모든 에러 처리와 전송 로직을 서비스로 위임
    return await notification_service.process_slack_notification(
        user_name=data.userName,
        status=data.status,
        ai_message=data.ai_message
    )