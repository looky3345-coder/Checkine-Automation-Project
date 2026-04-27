# app/routers/user.py
from fastapi import APIRouter, UploadFile, File, Form, Depends
from sqlalchemy.orm import Session

from database import get_db 
from services import user_service # 💡 핵심: 서비스 임포트

router = APIRouter(prefix="/api/user", tags=["User Profile"])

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