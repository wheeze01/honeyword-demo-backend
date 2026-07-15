import os
from datetime import (
    datetime,
    timedelta,
    timezone,
)

import jwt


SECRET_KEY = os.getenv(
    "JWT_SECRET_KEY",
    "honeyguard-secret-key",
)

JWT_ALGORITHM = os.getenv(
    "JWT_ALGORITHM",
    "HS256",
)

JWT_EXPIRE_HOURS = int(
    os.getenv(
        "JWT_EXPIRE_HOURS",
        "1",
    )
)


def generate_jwt_token(
    user_id: str,
    is_genuine: bool,
) -> str:
    now = datetime.now(timezone.utc)

    payload = {
        "user_id": user_id,
        "is_genuine": is_genuine,
        "iat": now,
        "exp": now + timedelta(
            hours=JWT_EXPIRE_HOURS
        ),
    }

    token = jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=JWT_ALGORITHM,
    )

    prefix = (
        "REAL_"
        if is_genuine
        else "FAKE_"
    )

    return f"{prefix}{token}"