from collections.abc import Sequence
from enum import Enum

import bcrypt

from models import Sweetword


class PasswordKind(str, Enum):
    INVALID = "invalid"
    GENUINE = "genuine"
    HONEYWORD = "honeyword"


def classify_password(
    password: str,
    sweetwords: Sequence[Sweetword],
) -> PasswordKind:
    """
    입력 비밀번호가 다음 중 무엇인지 판정합니다.

    - GENUINE: 정상 비밀번호
    - HONEYWORD: Honeyword
    - INVALID: 어느 Sweetword와도 일치하지 않음
    """

    password_bytes = password.encode("utf-8")
    matches: list[PasswordKind] = []

    for sweetword in sweetwords:
        stored_hash = sweetword.sweetword.encode(
            "utf-8"
        )

        is_match = bcrypt.checkpw(
            password_bytes,
            stored_hash,
        )

        if not is_match:
            continue

        if sweetword.is_genuine:
            matches.append(PasswordKind.GENUINE)
        else:
            matches.append(PasswordKind.HONEYWORD)

    # 정상 데이터에서는 정확히 하나만 일치해야 합니다.
    if len(matches) != 1:
        return PasswordKind.INVALID

    return matches[0]