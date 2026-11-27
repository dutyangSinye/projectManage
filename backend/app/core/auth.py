"""认证上下文、Session/Bearer Token 签名校验与中间件。"""

from contextvars import ContextVar
import logging
import os

from fastapi import HTTPException
from fastapi.responses import JSONResponse
from itsdangerous import BadSignature, URLSafeTimedSerializer

from .config import env_bool

logger = logging.getLogger("uvicorn.error")

DEFAULT_DEV_SESSION_SECRET = "local-development-session-secret"
AUTH_TOKEN_SALT = "xinye-feishu-session-v1"
AUTH_COMPATIBILITY_HEADER = b"x-xinye-session"

session_user_id: ContextVar[int | None] = ContextVar("session_user_id", default=None)


def session_secret() -> str:
    """Return the shared secret used to sign browser sessions and bearer tokens."""
    return os.getenv("FEISHU_SESSION_SECRET", "").strip()


def resolve_session_middleware_secret() -> str:
    """校验并返回 SessionMiddleware 签名密钥；app 模式禁止弱密钥或空密钥。"""
    mode = os.getenv("FEISHU_MODE", "mock").strip().lower()
    secret = session_secret()
    if mode == "app":
        if not secret or secret == DEFAULT_DEV_SESSION_SECRET or len(secret) < 16:
            raise RuntimeError(
                "FEISHU_SESSION_SECRET must be configured with at least 16 non-default characters when FEISHU_MODE=app"
            )
        return secret
    return secret or DEFAULT_DEV_SESSION_SECRET


def auth_token_max_age() -> int:
    """Return the bearer-token lifetime in seconds, matching the cookie session."""
    return max(60, int(os.getenv("FEISHU_SESSION_MAX_AGE", "28800")))


def issue_auth_token(user_id: int) -> str:
    """Issue a time-limited signed token after a successful Feishu code exchange."""
    secret = session_secret()
    if not secret:
        raise RuntimeError("FEISHU_SESSION_SECRET is not configured")
    serializer = URLSafeTimedSerializer(secret_key=secret, salt=AUTH_TOKEN_SALT)
    return serializer.dumps({"v": 1, "user_id": user_id})


def verify_auth_token(token: str) -> int | None:
    """Validate a signed bearer token and return its local user ID."""
    secret = session_secret()
    if not secret or not token:
        return None
    serializer = URLSafeTimedSerializer(secret_key=secret, salt=AUTH_TOKEN_SALT)
    try:
        payload = serializer.loads(token, max_age=auth_token_max_age())
    except BadSignature:
        return None
    if not isinstance(payload, dict) or payload.get("v") != 1:
        return None
    raw_user_id = payload.get("user_id")
    return int(raw_user_id) if str(raw_user_id).isdigit() else None


def request_auth_user_id(scope: dict) -> tuple[int | None, dict[str, bool | str]]:
    """Validate standard or WebView-compatible authentication headers."""
    headers = {key.lower(): value for key, value in scope.get("headers", [])}
    raw_header = headers.get(b"authorization", b"").decode("latin-1").strip()
    scheme, separator, token = raw_header.partition(" ")
    bearer_present = bool(raw_header)
    bearer_token = token.strip() if separator and scheme.lower() == "bearer" else ""
    compatibility_token = headers.get(AUTH_COMPATIBILITY_HEADER, b"").decode("latin-1").strip()
    user_id = verify_auth_token(bearer_token)
    source = "authorization" if user_id else ""
    if not user_id and compatibility_token:
        user_id = verify_auth_token(compatibility_token)
        source = "compatibility" if user_id else ""
    return user_id, {
        "authorization_present": bearer_present,
        "compatibility_present": bool(compatibility_token),
        "token_valid": bool(user_id),
        "source": source or "none",
    }


def bearer_user_id(scope: dict) -> int | None:
    """Backward-compatible helper returning the authenticated request user ID."""
    return request_auth_user_id(scope)[0]


class SessionUserMiddleware:
    """把签名会话中的本地用户 ID放入当前请求上下文，并保护 app 模式 API。"""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        path = scope.get("path", "")
        public_path = path == "/api/v1/auth/config" or path.startswith("/api/v1/auth/feishu/") or path == "/api/v1/auth/logout"
        session = scope.get("session") or {}
        raw_user_id = session.get("user_id")
        auth_diagnostic: dict[str, bool | str] = {
            "authorization_present": False,
            "compatibility_present": False,
            "token_valid": False,
            "source": "session" if str(raw_user_id).isdigit() else "none",
        }
        if not str(raw_user_id).isdigit():
            raw_user_id, auth_diagnostic = request_auth_user_id(scope)
        if path == "/api/v1/me":
            logger.info(
                "auth_diagnostic path=/api/v1/me session=%s authorization=%s compatibility=%s token_valid=%s source=%s",
                bool(session.get("user_id")),
                auth_diagnostic["authorization_present"],
                auth_diagnostic["compatibility_present"],
                auth_diagnostic["token_valid"],
                auth_diagnostic["source"],
            )
        token = session_user_id.set(int(raw_user_id) if str(raw_user_id).isdigit() else None)
        try:
            if os.getenv("FEISHU_MODE", "mock") == "app" and path.startswith("/api/v1/") and not public_path and scope.get("method") != "OPTIONS" and not session_user_id.get():
                response = JSONResponse(status_code=401, content={"detail": "AUTH_REQUIRED"})
                await response(scope, receive, send)
                return
            await self.app(scope, receive, send)
        finally:
            session_user_id.reset(token)
