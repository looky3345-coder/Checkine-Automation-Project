from sqlalchemy import Column, String
from sqlalchemy.orm import declarative_base, declared_attr

Base = declarative_base()

class HasBranchColumn:
    @declared_attr
    def branch_id(cls):
        return Column(String(50), nullable=False, index=True)