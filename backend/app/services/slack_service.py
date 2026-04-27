# app/services/slack_service.py
import os
import requests
import json
import time
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError
from dotenv import load_dotenv

load_dotenv()

SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL")
SLACK_USER_TOKEN = os.getenv("SLACK_USER_TOKEN")

# SDK 클라이언트 초기화
client = WebClient(token=SLACK_USER_TOKEN) if SLACK_USER_TOKEN else None

def send_slack_notification(user_name, status, ai_message=""):
    """
    [기능 1] 웹훅을 이용해 슬랙 채널로 근태 알림 메시지 전송
    """
    if not SLACK_WEBHOOK_URL:
        print("⚠️ SLACK_WEBHOOK_URL이 설정되지 않았습니다.")
        return 500

    try:
        status_emoji = "✅" if status == "출근" else "🚪"
        message = {
            "blocks": [
                {
                    "type": "header",
                    "text": {
                        "type": "plain_text",
                        "text": f"{status_emoji} 근태 알림: {status} 완료",
                        "emoji": True
                    }
                },
                {
                    "type": "section",
                    "fields": [
                        {"type": "mrkdwn", "text": f"*사용자:*\n{user_name}"},
                        {"type": "mrkdwn", "text": f"*상태:*\n{status}"}
                    ]
                },
                {
                    "type": "divider"
                },
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": f"🤖 *Checkine AI 인사이트*\n> {ai_message}"
                    },
                    "accessory": {
                        "type": "image",
                        "image_url": f"https://api.dicebear.com/7.x/bottts/png?seed={user_name}&backgroundColor=b6e3f4", 
                        "alt_text": "AI 매니저"
                    }
                },
                {
                    "type": "context",
                    "elements": [
                        {
                            "type": "mrkdwn",
                            "text": f"Checkine AI Engine | {time.strftime('%Y-%m-%d %H:%M:%S')}"
                        }
                    ]
                }
            ]
        }

        response = requests.post(
            SLACK_WEBHOOK_URL,
            data=json.dumps(message, ensure_ascii=False).encode('utf-8'),
            headers={'Content-Type': 'application/json'}
        )
        return response.status_code

    except Exception as e:
        print(f"SLACK WEBHOOK ERROR: {str(e)}")
        return 500


def get_today_deep_work_metrics(slack_user_id: str = None):
    """
    [기능 2] 슬랙 SDK를 이용해 사용자의 오늘의 활동/상태 데이터 수집
    """
    if not client:
        print("⚠️ SLACK_USER_TOKEN이 설정되지 않았습니다.")
        return None

    try:
        metrics = {
            "dnd_active": False,
            "dnd_next_end_time": None,
            "status_text": "",
        }
        
        # 1. 방해금지(DND) 모드 상태 확인 (사용자가 집중하려고 노력했는가?)
        dnd_response = client.dnd_info()
        metrics["dnd_active"] = dnd_response.get("snooze_enabled", False)
        
        # 2. 현재 프로필 상태 확인 (회의중인지, 휴가중인지 등)
        profile_response = client.users_profile_get()
        profile = profile_response.get("profile", {})
        metrics["status_text"] = profile.get("status_text", "")

        return metrics
    
    except SlackApiError as e:
        print(f"SLACK API ERROR: {e.response['error']}")
        return None