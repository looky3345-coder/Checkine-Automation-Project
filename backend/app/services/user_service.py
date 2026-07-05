# app/services/user_service.py
import os
from fastapi import HTTPException, UploadFile
from sqlalchemy.orm import Session
from crud import crud_user

UPLOAD_DIR = "static/profiles"
os.makedirs(UPLOAD_DIR, exist_ok=True)

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "gif", "webp"}

# 파일 매직 바이트 → 허용 MIME 타입
MAGIC_SIGNATURES = {
    b"\xff\xd8\xff": "jpg",
    b"\x89PNG": "png",
    b"GIF8": "gif",
    b"RIFF": "webp",  # RIFF....WEBP 형식
}

def _validate_image(contents: bytes, filename: str) -> str:
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"허용되지 않는 파일 형식입니다. ({', '.join(ALLOWED_EXTENSIONS)} 만 가능)")

    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="파일 크기는 5MB 이하만 허용됩니다.")

    # 매직 바이트로 실제 이미지 타입 검증
    for magic, img_type in MAGIC_SIGNATURES.items():
        if contents.startswith(magic):
            if img_type == "webp" and b"WEBP" not in contents[:12]:
                continue
            return ext

    raise HTTPException(status_code=400, detail="유효하지 않은 이미지 파일입니다.")

async def update_user_profile(db: Session, user_id: int, name: str, profile_image: UploadFile = None):
    user = crud_user.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="유저를 찾을 수 없습니다.")

    user.name = name

    if profile_image and profile_image.filename:
        contents = await profile_image.read()
        ext = _validate_image(contents, profile_image.filename)

        file_name = f"user_{user_id}.{ext}"
        file_path = os.path.join(UPLOAD_DIR, file_name)
        with open(file_path, "wb") as f:
            f.write(contents)

        user.picture = f"/static/profiles/{file_name}"

    return crud_user.update_user(db, user)