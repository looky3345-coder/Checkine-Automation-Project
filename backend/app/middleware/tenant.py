from starlette.types import ASGIApp, Receive, Scope, Send
from starlette.requests import Request
from starlette.responses import JSONResponse
from app.core.tenant import current_branch_id
from utils.security import jwt, SECRET_KEY, ALGORITHM

PUBLIC_PATHS = {
    "/api/auth/login/local",
    "/api/auth/signup/invite",
    "/api/auth/google",
    "/api/auth/signup/google",
}

class TenantMiddleware:
    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request = Request(scope, receive)

        # OPTIONS 요청은 무조건 통과 (CORS 프리플라이트)
        if request.method == "OPTIONS":
            await self.app(scope, receive, send)
            return

        # 인증이 필요 없는 경로 통과
        if request.url.path in PUBLIC_PATHS:
            await self.app(scope, receive, send)
            return

        # JWT 토큰 확인
        auth_header = request.headers.get("Authorization")
        print(f"[TenantMiddleware] {request.method} {request.url.path} | auth_header={auth_header[:30] if auth_header else 'NONE'}")

        if not auth_header or not auth_header.startswith("Bearer "):
            print(f"[TenantMiddleware] 401 - Authorization 헤더 없음")
            response = JSONResponse(
                status_code=401,
                content={"detail": "인증이 필요합니다."}
            )
            await response(scope, receive, send)
            return

        token = auth_header.split(" ")[1]

        # JWT 디코딩만 try/except로 감싸기 (앱 내부 오류와 분리)
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        except Exception as e:
            print(f"[TenantMiddleware] 401 - 토큰 디코딩 실패 | {type(e).__name__}: {e}")
            response = JSONResponse(
                status_code=401,
                content={"detail": "유효하지 않은 토큰입니다."}
            )
            await response(scope, receive, send)
            return

        branch_id = payload.get("branch_id")
        if not branch_id:
            print(f"[TenantMiddleware] 403 - branch_id 없음 | payload={payload}")
            response = JSONResponse(
                status_code=403,
                content={"detail": "소속 사업장 정보를 찾을 수 없습니다."}
            )
            await response(scope, receive, send)
            return

        # ContextVar 설정 후 앱 실행 (예외는 그대로 전파)
        token_context = current_branch_id.set(branch_id)
        try:
            await self.app(scope, receive, send)
        finally:
            current_branch_id.reset(token_context)
