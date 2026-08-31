from sqlalchemy import Column, ForeignKeyConstraint, Integer, String, DateTime, Text, ForeignKey
from .base import HasBranchColumn, Base
import datetime

class MonthlyReport(Base, HasBranchColumn):
    __tablename__ = "monthly_reports"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    year_month = Column(String(7), index=True)  # 예: "2026-04"
    report_content = Column(Text, nullable=False)
    # 💡 오늘 이미 분석했는지 확인하기 위해 필요합니다.
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)