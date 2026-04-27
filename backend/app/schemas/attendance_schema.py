# app/schemas/attendance_schema.py
from pydantic import BaseModel
from typing import Optional

class CheckInRequest(BaseModel):
    user_id: int

class CheckOutRequest(BaseModel):
    attendance_id: int
    daily_memo: Optional[str] = None # 💡 드디어 제자리를 찾았습니다!