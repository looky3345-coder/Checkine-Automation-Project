from sqlalchemy import Column, ForeignKeyConstraint, Integer, String, DateTime, Text, ForeignKey
from .base import HasBranchColumn, Base
import datetime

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
