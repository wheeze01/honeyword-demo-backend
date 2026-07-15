from datetime import (
    datetime,
    timedelta,
    timezone,
)

import jwt

from config import (
    JWT_ALGORITHM,
    JWT_EXPIRE_HOURS,
    JWT_SECRET_KEY,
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
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM,
    )

    prefix = (
        "REAL_"
        if is_genuine
        else "FAKE_"
    )

    return f"{prefix}{token}"