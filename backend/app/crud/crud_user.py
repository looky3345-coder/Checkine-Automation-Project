# app/crud/crud_user.py
from sqlalchemy.orm import Session
from models import User

def get_user_by_email(db: Session, email: str):
    """이메일로 유저 조회 (로컬 로그인용)"""
    return db.query(User).filter(User.email == email).first()

def get_user_by_uid(db: Session, uid: str):
    """Firebase UID로 유저 조회 (구글 로그인용)"""
    return db.query(User).filter(User.uid == uid).first()

def create_user(db: Session, user: User):
    """새 유저 DB에 저장"""
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def update_user(db: Session, user: User):
    """기존 유저 정보 갱신"""
    db.commit()
    db.refresh(user)
    return user

def get_user_by_id(db: Session, user_id: int):
    """ID로 유저 조회 (프로필 업데이트용)"""
    return db.query(User).filter(User.id == user_id).first()

def get_all_users(db: Session):
    """모든 유저 정보 조회 (관리자용)"""
    return db.query(User).all()