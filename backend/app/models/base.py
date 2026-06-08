from sqlalchemy import Column, String, event
from sqlalchemy.orm import declarative_base, declared_attr
from app.core.tenant import current_branch_id

Base = declarative_base()

class HasBranchColumn:
    @declared_attr
    def branch_id(cls):
        return Column(String(50), nullable=False, index=True)

# INSERT 전 ContextVar에서 branch_id 자동 주입
@event.listens_for(Base, "before_insert", propagate=True)
def auto_set_branch_id(mapper, connection, target):
    if isinstance(target, HasBranchColumn) and target.branch_id is None:
        bid = current_branch_id.get()
        if bid:
            target.branch_id = bid