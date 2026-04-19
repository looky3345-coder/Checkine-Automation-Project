import os
import shutil
from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
from sqlalchemy.orm import Session

# 💡 주의: 아래 두 줄은 동혁님의 실제 프로젝트 구조에 맞게 경로를 수정해야 합니다.
# 예시: from app.database import get_db
# 예시: from app.models import User
from database import get_db 
from models import User 

router = APIRouter(prefix="/api/user", tags=["User Profile"])

UPLOAD_DIR = "static/profiles"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.put("/profile")
async def update_profile(
    user_id: int = Form(...), # 💡 DB의 ID가 숫자형이라면 int로 변경하세요. (문자열이면 str)
    name: str = Form(...),
    profile_image: UploadFile = File(None),
    db: Session = Depends(get_db) # 💡 DB 세션(연결)을 주입받습니다.
):
    # 1. DB에서 해당 유저 찾기
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="유저를 찾을 수 없습니다.")

    # 2. 이름 업데이트 (DB 컬럼명에 맞게 대입하세요. 예: user.user_name = name)
    user.user_name = name 
    
    # 기본적으로 돌려줄 이미지는 '기존에 DB에 있던 이미지'로 설정
    image_url = user.picture 
    
    # 3. 새로운 사진이 업로드 된 경우에만 파일 저장 및 URL 갱신
    if profile_image:
        file_extension = profile_image.filename.split(".")[-1]
        file_name = f"user_{user_id}.{file_extension}"
        file_path = os.path.join(UPLOAD_DIR, file_name)
        
        # 파일 물리적 저장
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(profile_image.file, buffer)
        
        # 새 URL 생성 및 DB 객체에 반영
        image_url = f"http://localhost:8000/static/profiles/{file_name}"
        user.picture = image_url # 💡 DB 컬럼명에 맞게 수정하세요

    # 4. 🚀 [가장 중요] 변경사항을 DB에 영구 저장(Commit)
    db.commit()
    db.refresh(user) # 최신 상태로 동기화
    
    return {
        "message": "프로필 업데이트 성공",
        "userName": user.user_name,
        "picture": user.picture # 이제 진짜 DB에 박힌 주소가 프론트로 넘어갑니다.
    }