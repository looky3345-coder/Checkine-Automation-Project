import requests
import json
import time

SLACK_WEBHOOK_URL = "https://hooks.slack.com/services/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"

def send_slack_notification(user_name, status, ai_message=""):
    try:
        # 상태에 따른 이모지 설정
        status_emoji = "✅" if status == "출근" else "🚪"
        
        # 슬랙이 권장하는 Block Kit 구조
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
                        # 💡 엑박 방지를 위해 더 안정적인 PNG 기반의 로봇 이미지로 교체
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
        
        print(f"SLACK RESPONSE: {response.status_code} - {response.text}")
        return response.status_code

    except Exception as e:
        print(f"SLACK ERROR: {str(e)}")
        return 500