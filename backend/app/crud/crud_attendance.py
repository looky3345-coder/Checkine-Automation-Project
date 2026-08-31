# app/crud/crud_attendance.py
from sqlalchemy.orm import Session
from models import Attendance, MonthlyReport, User

def get_user(db: Session, user_id: int):
    return db.query(User).filter(User.id == user_id).first()

def get_attendance_by_date(db: Session, user_id: int, date_str: str):
    return db.query(Attendance).filter(Attendance.user_id == user_id, Attendance.date == date_str).first()

def get_unfinished_previous_record(db: Session, user_id: int, today_str: str):
    return db.query(Attendance).filter(
        Attendance.user_id == user_id,
        Attendance.status == "WORKING",
        Attendance.date < today_str
    ).first()

def get_attendance_by_id(db: Session, attendance_id: int):
    return db.query(Attendance).filter(Attendance.id == attendance_id).first()

def create_attendance(db: Session, record: Attendance):
    db.add(record)
    db.commit()
    db.refresh(record)
    return record

def update_record(db: Session, record):
    db.commit()
    db.refresh(record)
    return record

def get_today_all_records(db: Session, date_str: str):
    return db.query(Attendance).filter(Attendance.date == date_str).all()

def get_monthly_records(db: Session, user_id: int, year_month: str):
    return db.query(Attendance).filter(
        Attendance.user_id == user_id, 
        Attendance.date.startswith(year_month)
    ).all()

def get_recent_records(db: Session, user_id: int, limit: int = 7):
    return db.query(Attendance).filter(Attendance.user_id == user_id).order_by(Attendance.date.desc()).limit(limit).all()

def get_weekly_records(db: Session, user_id: int, start_date: str, end_date: str):
    return db.query(Attendance).filter(
        Attendance.user_id == user_id,
        Attendance.date >= start_date,
        Attendance.date <= end_date
    ).order_by(Attendance.date.asc()).all()

def get_monthly_report(db: Session, user_id: int, year_month: str):
    return db.query(MonthlyReport).filter(
        MonthlyReport.user_id == user_id,
        MonthlyReport.year_month == year_month
    ).first()

def save_monthly_report(db: Session, report: MonthlyReport):
    db.add(report)
    db.commit()
    return report