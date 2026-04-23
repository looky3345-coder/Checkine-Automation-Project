from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError
from datetime import datetime

# 실제 배포 시에는 .env로 관리할 것
SLACK_USER_TOKEN = "xoxp-10621419312561-10605080656037-10976626619845-5b3c14490f6871512cd06c874649d0b9"
client = WebClient(token=SLACK_USER_TOKEN)

def get_today_deep_work_metrics(slack_user_id : str = None):
    """
    오늘의 슬랙 활동 데이터를 수집하여 지표 생성
    """
    try:
        metrics = {
            "dnd_active" : False,
            "dnd_next_end_time" : None,
            "status_text" : "",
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