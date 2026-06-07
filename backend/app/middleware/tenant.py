from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from app.core.tenant import current_branch_id
from utils.security import jwt, SECRET_KEY, ALGORITHM # (인증에 사용할 설정)

class TenantMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # 1. OPTIONS 요청은 무조건 통과 (CORS 프리플라이트)
        if request.method == "OPTIONS":
            return await call_next(request)

        # 2. 인증이 필요 없는 경로 설정
        public_paths = ["/api/auth/login/local", "/api/auth/signup/invite", "/api/auth/google", "/api/auth/signup/google"]
        if request.url.path in public_paths:
            return await call_next(request)

        # 3. 그 외 경로는 JWT 토큰 확인 및 branch_id 추출
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="인증이 필요합니다.")

        token = auth_header.split(" ")[1]
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            branch_id = payload.get("branch_id") # 토큰에서 branch_id 추출
            
            if not branch_id:
                raise HTTPException(status_code=403, detail="소속 사업장 정보를 찾을 수 없습니다.")

            # ContextVar에 설정
            token_context = current_branch_id.set(branch_id)
            
            # 4. 중요한 부분: 처리가 끝난 뒤 반드시 결과를 반환해야 함!
            response = await call_next(request)
            return response
            
        except Exception as e:
            raise HTTPException(status_code=401, detail="유효하지 않은 토큰입니다.")
        finally:
            # ContextVar 초기화
            if 'token_context' in locals():
                current_branch_id.reset(token_context)