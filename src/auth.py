import base64
import secrets
from dataclasses import dataclass

import jwt
from fastapi import Depends, HTTPException, Security, status
from fastapi.security import APIKeyHeader, HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import Engine, text

from config import settings
from dependencies import get_db_engine

ADMIN_ROLE = "ADMIN"

bearer_scheme = HTTPBearer(auto_error=False)
api_key_scheme = APIKeyHeader(name="X-API-Key", auto_error=False)

_ROLE_QUERY = text("""
    SELECT r.name
    FROM users u JOIN roles r ON r.role_id = u.role_id
    WHERE u.email = :email AND u.is_active AND u.deleted_on IS NULL
""")


@dataclass(frozen=True)
class CurrentUser:
    email: str
    role: str


def _unauthorized(detail: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Security(bearer_scheme),
    engine: Engine = Depends(get_db_engine),
) -> CurrentUser:
    if credentials is None:
        raise _unauthorized("Missing bearer token")
    try:
        payload = jwt.decode(
            credentials.credentials,
            base64.b64decode(settings.JWT_SECRET_KEY),
            algorithms=["HS256"],
            options={"require": ["sub", "exp"]},
        )
    except jwt.InvalidTokenError:
        raise _unauthorized("Invalid or expired token")

    with engine.connect() as conn:
        role = conn.execute(_ROLE_QUERY, {"email": payload["sub"]}).scalar_one_or_none()
    if role is None:
        raise _unauthorized("User not found or inactive")
    return CurrentUser(email=payload["sub"], role=role)


def require_admin(user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
    if user.role != ADMIN_ROLE:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Administrator role required")
    return user


def verify_api_key(api_key: str | None = Security(api_key_scheme)) -> None:
    if api_key is None or not secrets.compare_digest(api_key, settings.OCR_API_KEY):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API key")
