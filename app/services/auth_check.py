from __future__ import annotations

from pathlib import Path
from typing import Any

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.config import settings

bearer_scheme = HTTPBearer(auto_error=False)


def _read_public_key(path: str | Path | None = None) -> str:
    key_path = Path(path or settings.jwt.JWT_PUBLIC_KEY_PATH)
    return key_path.read_text(encoding="utf-8")


def decode_jwt_token(
    token: str | bytes,
    *,
    public_key: str | None = None,
    algorithm: str | None = None,
) -> dict[str, Any]:
    public_key = public_key or _read_public_key()
    algorithm = algorithm or settings.jwt.JWT_ALGORITHM

    return jwt.decode(token, public_key, algorithms=[algorithm])


def extract_bearer_token(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> str:
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authorization token",
        )

    if credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization scheme",
        )

    return credentials.credentials


def get_current_token_payload(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> dict[str, Any]:
    token = extract_bearer_token(credentials)

    try:
        payload = decode_jwt_token(token)
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
        )

    if payload.get("type") != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type",
        )

    if not payload.get("sub"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token missing subject",
        )

    return payload


def get_current_user_id(
    payload: dict[str, Any] = Depends(get_current_token_payload),
) -> int:
    try:
        return int(payload["sub"])
    except (KeyError, TypeError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid user id in token",
        )


def get_current_user_role(
    payload: dict[str, Any] = Depends(get_current_token_payload),
) -> str:
    role = payload.get("role")
    if not role:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token missing role",
        )
    return str(role)


def get_current_user_info(
    payload: dict[str, Any] = Depends(get_current_token_payload),
) -> dict[str, Any]:
    return {
        "id": int(payload["sub"]),
        "phone": payload.get("phone"),
        "name": payload.get("name"),
        "role": payload.get("role"),
    }


def require_roles(*allowed_roles: str):
    def dependency(
        payload: dict[str, Any] = Depends(get_current_token_payload),
    ) -> dict[str, Any]:
        role = payload.get("role")
        if role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Forbidden",
            )
        return payload

    return dependency