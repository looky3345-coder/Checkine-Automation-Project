# app/crud/crud_branch.py
from sqlalchemy.orm import Session
from models.branch import Branch

def get_branch_by_invite_code(db: Session, invite_code: str):
    return db.query(Branch).filter(Branch.invite_code == invite_code).first()