# app/routers/admin.py
from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from pydantic import BaseModel

from database import get_db
from services import admin_service
from crud import crud_user
from utils.security import jwt, SECRET_KEY, ALGORITHM

router = APIRouter(prefix="/api/admin", tags=["Admin"])


def _get_current_user_id(authorization: str = Header(...)):
    token = authorization.split(" ")[1]
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    return int(payload.get("sub"))


def require_admin(db: Session = Depends(get_db), user_id: int = Depends(_get_current_user_id)):
    user = crud_user.get_user_by_id(db, user_id)
    if not user or user.role != "ADMIN":
        raise HTTPException(status_code=403, detail="관리자 권한이 필요합니다.")
    return user


class RoleUpdate(BaseModel):
    role: str

class MemberUpdate(BaseModel):
    role: str
    department: str
    position: str

class LocationUpdate(BaseModel):
    latitude: float
    longitude: float
    radius: int = 300


@router.get("/users/today")
def get_all_users_today(db: Session = Depends(get_db)):
    return admin_service.get_today_users_status(db)


@router.get("/branch")
def get_branch_info(db: Session = Depends(get_db), _=Depends(require_admin)):
    return admin_service.get_branch_info(db)


@router.post("/branch/invite-code/regenerate")
def regenerate_invite_code(db: Session = Depends(get_db), _=Depends(require_admin)):
    return admin_service.regenerate_invite_code(db)


@router.get("/branch/members")
def get_branch_members(db: Session = Depends(get_db), _=Depends(require_admin)):
    return admin_service.get_branch_members(db)


@router.patch("/branch/members/{user_id}/role")
def update_member_role(user_id: int, body: RoleUpdate, db: Session = Depends(get_db), current_admin=Depends(require_admin)):
    return admin_service.update_member_role(db, user_id, body.role, current_admin.id)


@router.patch("/branch/members/{user_id}")
def update_member(user_id: int, body: MemberUpdate, db: Session = Depends(get_db), current_admin=Depends(require_admin)):
    return admin_service.update_member(db, user_id, body, current_admin.id)

@router.delete("/branch/members/{user_id}")
def remove_member(user_id: int, db: Session = Depends(get_db), current_admin=Depends(require_admin)):
    return admin_service.remove_member(db, user_id, current_admin.id)


@router.patch("/branch/location")
def update_branch_location(body: LocationUpdate, db: Session = Depends(get_db), _=Depends(require_admin)):
    return admin_service.update_branch_location(db, body.latitude, body.longitude, body.radius)


@router.delete("/branch/location")
def delete_branch_location(db: Session = Depends(get_db), _=Depends(require_admin)):
    return admin_service.update_branch_location(db, None, None, 300)