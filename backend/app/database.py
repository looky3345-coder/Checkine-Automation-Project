import os
import urllib.parse
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, declarative_base, Session, with_loader_criteria
# 새로 만든 contextvar 파일을 임포트
from app.core.tenant import current_branch_id
from app.models.base import HasBranchColumn, Base

# 보안: 비밀번호는 환경변수로 관리하세요!
my_password = os.getenv("DB_PASSWORD")
safe_password = urllib.parse.quote_plus(my_password)
SQLALCHEMY_DATABASE_URL = f"mysql+pymysql://root:{safe_password}@db:3306/check_system?charset=utf8mb4"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    pool_pre_ping=True,   # 사용 전 연결 상태 확인 → stale connection 자동 재연결
    pool_recycle=1800,    # 30분마다 연결 갱신 (MySQL wait_timeout 기본값 대비)
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 💡 핵심: 모든 ORM 쿼리에 branch_id 필터 자동 주입
@event.listens_for(Session, "do_orm_execute")
def _add_filtering_criteria(execute_state):
    branch_id = current_branch_id.get()
    
    # 테넌트(사업장) 정보가 있고, SELECT 쿼리인 경우에만 필터링 적용
    if branch_id and execute_state.is_select and not execute_state.is_column_load:
        execute_state.statement = execute_state.statement.options(
            with_loader_criteria(
                HasBranchColumn,
                lambda cls: cls.branch_id == branch_id,
                include_aliases=True
            )
        )

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()