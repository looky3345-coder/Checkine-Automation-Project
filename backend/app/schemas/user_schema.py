# app/schemas/user_schema.py
from pydantic import BaseModel
from typing import Optional

class ProfileUpdate(BaseModel):
    name: Optional[str] = None
    password: Optional[str] = None
    picture: Optional[str] = None