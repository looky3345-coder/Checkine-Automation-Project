# app/core/tenant.py
from contextvars import ContextVar
from typing import Optional

# 전역적으로 현재 요청의 branch_id를 관리하는 변수
current_branch_id: ContextVar[Optional[str]] = ContextVar("current_branch_id", default=None)