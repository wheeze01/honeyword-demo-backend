from types import SimpleNamespace

import bcrypt

from services.honeyword import (
    PasswordKind,
    classify_password,
)


def make_sweetword(
    password: str,
    is_genuine: bool,
):
    hashed = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt(rounds=4),
    ).decode("utf-8")

    return SimpleNamespace(
        sweetword=hashed,
        is_genuine=is_genuine,
    )


def test_classify_genuine_password():
    sweetwords = [
        make_sweetword("Pass100", True),
        make_sweetword("Pass101", False),
    ]

    result = classify_password(
        "Pass100",
        sweetwords,
    )

    assert result == PasswordKind.GENUINE


def test_classify_honeyword():
    sweetwords = [
        make_sweetword("Pass100", True),
        make_sweetword("Pass101", False),
    ]

    result = classify_password(
        "Pass101",
        sweetwords,
    )

    assert result == PasswordKind.HONEYWORD


def test_classify_invalid_password():
    sweetwords = [
        make_sweetword("Pass100", True),
        make_sweetword("Pass101", False),
    ]

    result = classify_password(
        "WrongPassword",
        sweetwords,
    )

    assert result == PasswordKind.INVALID