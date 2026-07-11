from sqlalchemy import Column, Integer, Float, ForeignKey, UniqueConstraint
from .base import Base, HasBranchColumn


class LeaveBalance(Base, HasBranchColumn):
    __tablename__ = "leave_balances"
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    year = Column(Integer, nullable=False)
    total_days = Column(Float, nullable=False, default=15.0)
    __table_args__ = (
        UniqueConstraint("user_id", "year", "branch_id", name="uix_leave_balance"),
    )
