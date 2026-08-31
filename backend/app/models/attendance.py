from sqlalchemy import Column, ForeignKeyConstraint, Integer, String, DateTime, Text, ForeignKey, UniqueConstraint, Boolean
from .base import HasBranchColumn, Base
import datetime

class Attendance(Base, HasBranchColumn):
    __tablename__ = "attendances"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    __table_args__ = (
        ForeignKeyConstraint(['user_id', 'branch_id'], ['users.id', 'users.branch_id']),
        UniqueConstraint('user_id', 'branch_id', 'date', name='uix_user_branch_date'),
    )
    date = Column(String(10)) 
    check_in_time = Column(DateTime)
    check_out_time = Column(DateTime, nullable=True)
    status = Column(String(20), default="WORKING")
    work_seconds = Column(Integer, default=0)
    check_in_message = Column(Text, nullable=True)
    check_out_message = Column(Text, nullable=True)
    daily_memo = Column(Text, nullable=True)
    is_late = Column(Boolean, default=False)
    is_early_leave = Column(Boolean, default=False)
