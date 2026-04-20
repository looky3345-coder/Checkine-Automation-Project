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

# (수정 제안 부분)
@router.put("/profile")
async def update_profile(
    user_id: int = Form(...),
    name: str = Form(...),
    profile_image: UploadFile = File(None),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="유저를 찾을 수 없습니다.")

    user.name = name 
    
    # 💡 프로필 이미지가 넘어왔고, 파일 이름이 존재하는지 확실히 체크
    if profile_image and profile_image.filename:
        file_extension = profile_image.filename.split(".")[-1]
        file_name = f"user_{user_id}.{file_extension}"
        file_path = os.path.join(UPLOAD_DIR, file_name)
        
        # 🚀 [핵심 수정] shutil 대신 비동기로 파일의 처음부터 끝까지 확실하게 읽어오기
        contents = await profile_image.read() 
        
        # 파일 물리적 덮어쓰기 (바이너리 모드)
        with open(file_path, "wb") as f:
            f.write(contents)
            
        print(f"✅ 파일 저장 성공: {file_name} ({len(contents)} bytes)") # 터미널 확인용 로그
        
        # 새 URL 생성 및 DB 반영
        image_url = f"http://localhost:8000/static/profiles/{file_name}"
        user.picture = image_url

    db.commit()
    db.refresh(user)
    
    return {
        "message": "성공",
        "userName": user.name,
        "picture": user.picture
    }