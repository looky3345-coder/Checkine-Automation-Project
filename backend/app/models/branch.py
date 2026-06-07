# app/models/branch.py
from sqlalchemy import Column, String, DateTime
import datetime
from .base import Base  # 본인의 프로젝트에서 Base가 선언된 곳으로 맞추세요

class Branch(Base):
    __tablename__ = "branches"
    
    id = Column(String(50), primary_key=True)  # 사업장 고유 ID
    name = Column(String(100), nullable=False) # 사업장 이름
    invite_code = Column(String(20), unique=True, index=True, nullable=False) # 초대 코드
    created_at = Column(DateTime, default=datetime.datetime.utcnow)