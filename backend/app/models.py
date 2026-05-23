from sqlalchemy import Column, ForeignKeyConstraint, Integer, String, DateTime, Text, ForeignKey
from backend.app.models.base import HasBranchColumn
from database import Base
import datetime

class Branch(Base):
    __tablename__ = "branches"
    
    id = Column(String(50), primary_key=True)  # 회사에서 지정한 고유 코드(예: 'companyA_hq')
    name = Column(String(100), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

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

class Attendance(Base, HasBranchColumn):
    __tablename__ = "attendances"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    __table_args__ = (
        ForeignKeyConstraint(['user_id', 'branch_id'], ['users.id', 'users.branch_id']),
        {},
    )
    date = Column(String(10)) 
    check_in_time = Column(DateTime)
    check_out_time = Column(DateTime, nullable=True)
    status = Column(String(20), default="WORKING")
    work_seconds = Column(Integer, default=0)
    check_in_message = Column(String(255), nullable=True)
    check_out_message = Column(String(255), nullable=True)
    daily_memo = Column(String(255), nullable=True)

class MonthlyReport(Base, HasBranchColumn):
    __tablename__ = "monthly_reports"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    year_month = Column(String(7), index=True)  # 예: "2026-04"
    report_content = Column(Text, nullable=False)
    # 💡 오늘 이미 분석했는지 확인하기 위해 필요합니다.
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)