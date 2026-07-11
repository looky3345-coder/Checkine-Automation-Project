from sqlalchemy import Column, Integer, String, Date, DateTime, Text, ForeignKey
from .base import Base, HasBranchColumn
import datetime

class LeaveRequest(Base, HasBranchColumn):
    __tablename__ = "leave_requests"
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    leave_type = Column(String(20), nullable=False)  # ANNUAL, HALF_AM, HALF_PM, SICK
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    reason = Column(Text, nullable=True)
    status = Column(String(20), default="PENDING")  # PENDING, APPROVED, REJECTED
    admin_comment = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
