# app/models/branch.py
from sqlalchemy import Column, String, DateTime, Float, Integer
import datetime
from .base import Base

class Branch(Base):
    __tablename__ = "branches"

    id = Column(String(50), primary_key=True)
    name = Column(String(100), nullable=False)
    invite_code = Column(String(20), unique=True, index=True, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    latitude = Column(Float, nullable=True, default=None)
    longitude = Column(Float, nullable=True, default=None)
    radius = Column(Integer, nullable=True, default=300)  # 미터 단위
    work_start_time = Column(String(5), default="09:00")
    work_end_time = Column(String(5), default="18:00")