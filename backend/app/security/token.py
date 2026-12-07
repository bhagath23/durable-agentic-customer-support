from datetime import datetime, timedelta, timezone
from typing import Literal

import jwt
from jwt.exceptions import InvalidTokenError

from app.config import settings


# ============================================================
# CREATE ACCESS TOKEN
# ============================================================

def create_access_token(
    user_id: int,
    role: Literal["customer", "admin"]
) -> str:

    now = datetime.now(timezone.utc)

    expires_at = now + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(user_id),
        "role": role,
        "iat": now,
        "exp": expires_at
    }

    return jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )


# ============================================================
# DECODE ACCESS TOKEN
# ============================================================

def decode_access_token(token: str) -> dict:

    try:

        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
            options={
                "require": ["sub", "role", "iat", "exp"]
            }
        )

        user_id = int(payload["sub"])

        role = payload["role"]

        if user_id <= 0:
            raise ValueError("Invalid user ID.")

        if role not in ["customer", "admin"]:
            raise ValueError("Invalid user role.")

        return {
            "user_id": user_id,
            "role": role
        }

    except (
        InvalidTokenError,
        ValueError,
        TypeError,
        KeyError
    ) as error:

        raise ValueError(
            "Invalid or expired access token."
        ) from error