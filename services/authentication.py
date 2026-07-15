from dataclasses import dataclass

from sqlalchemy.orm import Session

from repositories import (
    get_sweetwords_by_user_id,
    get_user_by_username,
)
from security import generate_jwt_token
from services.honeyword import (
    PasswordKind,
    classify_password,
)


@dataclass(frozen=True)
class AuthenticationResult:
    success: bool
    kind: PasswordKind
    access_token: str | None = None


def authenticate_user(
    db: Session,
    user_id: str,
    password: str,
) -> AuthenticationResult:
    """
    로그인 전체 흐름을 처리합니다.

    1. 사용자 조회
    2. Sweetword 조회
    3. 비밀번호 분류
    4. 성공 시 JWT 발급
    """

    user = get_user_by_username(
        db,
        user_id,
    )

    if user is None:
        return AuthenticationResult(
            success=False,
            kind=PasswordKind.INVALID,
        )

    sweetwords = get_sweetwords_by_user_id(
        db,
        user.id,
    )

    password_kind = classify_password(
        password,
        sweetwords,
    )

    if password_kind == PasswordKind.INVALID:
        return AuthenticationResult(
            success=False,
            kind=PasswordKind.INVALID,
        )

    is_genuine = (
        password_kind
        == PasswordKind.GENUINE
    )

    access_token = generate_jwt_token(
        user_id=user.username,
        is_genuine=is_genuine,
    )

    return AuthenticationResult(
        success=True,
        kind=password_kind,
        access_token=access_token,
    )