from datetime import datetime
import urllib.parse
import pytz
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

my_password = "Altmxpfl12"
safe_password = urllib.parse.quote_plus(my_password)
SQLALCHEMY_DATABASE_URL = f"mysql+pymysql://root:{safe_password}@localhost:3306/check_system"

engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# 한국 시간 구하는 헬퍼 함수
def get_kst_now():
    return datetime.now(pytz.timezone('Asia/Seoul'))