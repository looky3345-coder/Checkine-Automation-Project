# app/services/user_service.py
import os
from fastapi import HTTPException, UploadFile
from sqlalchemy.orm import Session
from crud import crud_user

UPLOAD_DIR = "static/profiles"
os.makedirs(UPLOAD_DIR, exist_ok=True)

async def update_user_profile(db: Session, user_id: int, name: str, profile_image: UploadFile = None):
    # 1. DB에서 유저 조회 (CRUD)
    user = crud_user.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="유저를 찾을 수 없습니다.")

    # 2. 이름 업데이트
    user.name = name 
    
    # 3. 이미지 파일이 있으면 디스크에 저장 (비즈니스 로직)
    if profile_image and profile_image.filename:
        file_extension = profile_image.filename.split(".")[-1]
        file_name = f"user_{user_id}.{file_extension}"
        file_path = os.path.join(UPLOAD_DIR, file_name)
        
        # 비동기로 파일 읽고 쓰기
        contents = await profile_image.read() 
        with open(file_path, "wb") as f:
            f.write(contents)
            
        print(f"✅ 파일 저장 성공: {file_name} ({len(contents)} bytes)") 
        
        # 새 URL 생성 (💡 나중에 localhost 대신 환경변수 API_BASE_URL 로 빼면 완벽합니다)
        image_url = f"http://localhost:8000/static/profiles/{file_name}"
        user.picture = image_url

    # 4. DB에 변경사항 저장 (CRUD)
    return crud_user.update_user(db, user)