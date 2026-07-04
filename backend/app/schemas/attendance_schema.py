from pydantic import BaseModel
from typing import Optional

class CheckInRequest(BaseModel):
    user_id: int
    latitude: Optional[float] = None
    longitude: Optional[float] = None

class CheckOutRequest(BaseModel):
    attendance_id: int
    daily_memo: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
