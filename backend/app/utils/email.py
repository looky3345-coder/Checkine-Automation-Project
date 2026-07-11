import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
FRONTEND_URL = os.getenv("FRONTEND_URL", "https://checkine.org")


def send_reset_email(to_email: str, token: str):
    reset_link = f"{FRONTEND_URL}/reset-password?token={token}"

    msg = MIMEMultipart("alternative")
    msg["Subject"] = "[Checkine] 비밀번호 재설정 안내"
    msg["From"] = f"Checkine <{EMAIL_USER}>"
    msg["To"] = to_email

    html = f"""
    <div style="font-family: sans-serif; max-width: 480px; margin: 0 auto; padding: 32px 24px;">
      <div style="text-align: center; margin-bottom: 24px;">
        <span style="font-size: 24px; font-weight: 900; color: #1d4ed8;">Checkine</span>
      </div>
      <h2 style="font-size: 20px; color: #18181b; margin-bottom: 8px;">비밀번호 재설정</h2>
      <p style="color: #71717a; line-height: 1.6;">아래 버튼을 클릭하여 비밀번호를 재설정하세요.<br>이 링크는 <strong style="color: #18181b;">30분</strong> 후 만료됩니다.</p>
      <div style="text-align: center; margin: 32px 0;">
        <a href="{reset_link}"
           style="display: inline-block; padding: 14px 32px; background: #1d4ed8; color: white;
                  border-radius: 12px; text-decoration: none; font-weight: 700; font-size: 15px;">
          비밀번호 재설정하기
        </a>
      </div>
      <p style="color: #a1a1aa; font-size: 12px; margin-top: 24px; border-top: 1px solid #f4f4f5; padding-top: 16px;">
        본인이 요청하지 않은 경우 이 이메일을 무시하세요.<br>링크를 클릭하지 않으면 기존 비밀번호가 유지됩니다.
      </p>
    </div>
    """

    msg.attach(MIMEText(html, "html", "utf-8"))

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(EMAIL_USER, EMAIL_PASSWORD)
        server.sendmail(EMAIL_USER, to_email, msg.as_string())
