from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from app.core.tenant import current_branch_id

class TenantMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # 💡 보안 주의: 헤더는 위조 가능합니다. 실제 운영 시에는 
        # JWT 토큰(decode)에서 추출한 branch_id를 사용해야 합니다.
        branch_id = request.headers.get("X-Branch-ID") 
        
        token = current_branch_id.set(branch_id)
        try:
            response = await call_next(request)
            if request.method == "OPTIONS":
                return await call_next(request)
            return response
        finally:
            current_branch_id.reset(token)