# app/schemas/auth_schema.py
from pydantic import BaseModel, EmailStr

class UserSignup(BaseModel):
    email: EmailStr
    password: str
    name: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class GoogleToken(BaseModel):
    token: str


class UserSignupWithInvite(BaseModel):
    email: EmailStr
    password: str
    name: str
    invite_token: str = Field(..., description="회사에서 발급받은 UUID 초대 토큰")