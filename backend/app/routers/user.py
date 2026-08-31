# app/routers/user.py
from fastapi import APIRouter, UploadFile, File, Form, Depends, Header
from sqlalchemy.orm import Session

from database import get_db
from services import user_service
from crud import crud_user
from utils.security import jwt, SECRET_KEY, ALGORITHM

router = APIRouter(prefix="/api/user", tags=["User Profile"])


@router.get("/me")
def get_me(db: Session = Depends(get_db), authorization: str = Header(...)):
    token = authorization.split(" ")[1]
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    user_id = int(payload.get("sub"))
    user = crud_user.get_user_by_id(db, user_id)
    return {
        "user_id": user.id,
        "user_name": user.name,
        "email": user.email,
        "role": user.role,
        "picture": user.picture,
        "department": user.department,
        "position": user.position,
    }

@router.put("/profile")
async def update_profile(
    user_id: int = Form(...),
    name: str = Form(...),
    profile_image: UploadFile = File(None),
    db: Session = Depends(get_db)
):
    # 💡 모든 로직을 서비스로 위임 (비동기 함수이므로 await를 꼭 붙여야 합니다!)
    updated_user = await user_service.update_user_profile(
        db=db, 
        user_id=user_id, 
        name=name, 
        profile_image=profile_image
    )
    
    # 프론트엔드가 요구하는 규격에 맞춰 리턴
    return {
        "message": "성공",
        "userName": updated_user.name,
        "picture": updated_user.picture
    }