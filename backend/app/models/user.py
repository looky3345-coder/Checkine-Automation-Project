from sqlalchemy import Column, ForeignKeyConstraint, UniqueConstraint, Integer, String, DateTime, Text, ForeignKey, Date
from .base import HasBranchColumn, Base
import datetime

class User(Base, HasBranchColumn):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    uid = Column(String(100), unique=True, index=True) # 구글(Firebase) 고유 ID 저장용
    name = Column(String(50))
    email = Column(String(100), unique=True, index=True)
    role = Column(String(20), default="USER")
    picture = Column(String(255), nullable=True)
    # 로컬과 구글을 분리하기 위한 추가 해시 컬럼
    hashed_password = Column(String(255), nullable=True)
    auth_provider = Column(String(20), default="LOCAL") # 'LOCAL' 또는 'GOOGLE'
    department = Column(String(50), nullable=True, default=None)
    position = Column(String(50), nullable=True, default=None)
    hire_date = Column(Date, nullable=True)
    __table_args__ = (
        UniqueConstraint("id", "branch_id", name="uix_user_id_branch"),
    )