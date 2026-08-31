# app/schemas/auth_schema.py
from pydantic import BaseModel, EmailStr, Field
from typing import Optional

class UserSignup(BaseModel):
    email: EmailStr
    password: str
    name: str
    invite_code : str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class GoogleToken(BaseModel):
    token: str


class UserSignupWithInvite(BaseModel):
    email: EmailStr
    password: str
    name: str
    # 💡 프론트가 보내는 이름 inviteCode와 백엔드의 변수명 매핑
    invite_code: str = Field(..., alias="inviteCode") 
    tempUserData: Optional[dict] = None

    class Config:
        populate_by_name = True

# app/schemas/auth_schema.py 맨 아래에 추가

class UserGoogleSignup(BaseModel):
    uid: str
    email: EmailStr
    name: str
    picture: Optional[str] = None
    invite_code: str = Field(..., alias="inviteCode")

    class Config:
        populate_by_name = True

class RefreshTokenRequest(BaseModel):
    refresh_token: str

class ForgotPasswordRequest(BaseModel):
    email: EmailStr

class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str