import os
from pathlib import Path


# 중요:
# database.py와 main.py를 import하기 전에
# 테스트 DB 환경변수를 설정해야 합니다.
TEST_DB_PATH = (
    Path(__file__).parent
    / "test_backend.db"
).resolve()

if TEST_DB_PATH.exists():
    TEST_DB_PATH.unlink()

os.environ["DATABASE_URL"] = (
    f"sqlite:///{TEST_DB_PATH}"
)

os.environ["JWT_SECRET_KEY"] = "T" * 64
os.environ["JWT_ALGORITHM"] = "HS256"
os.environ["JWT_EXPIRE_HOURS"] = "1"


import bcrypt
import pytest
from fastapi.testclient import TestClient

from database import (
    Base,
    SessionLocal,
    engine,
)
from main import app
from models import Sweetword, User


@pytest.fixture(
    scope="session",
    autouse=True,
)
def prepare_test_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        user = User(
            username="user1",
            password_hash="dummy",
        )

        db.add(user)
        db.commit()
        db.refresh(user)

        test_sweetwords = [
            ("Pass100", True),
            ("Pass101", False),
            ("Pass102", False),
        ]

        for password, is_genuine in test_sweetwords:
            hashed = bcrypt.hashpw(
                password.encode("utf-8"),
                bcrypt.gensalt(rounds=4),
            ).decode("utf-8")

            db.add(
                Sweetword(
                    user_id=user.id,
                    sweetword=hashed,
                    is_genuine=is_genuine,
                )
            )

        db.commit()

    finally:
        db.close()

    yield

    Base.metadata.drop_all(bind=engine)
    engine.dispose()

    if TEST_DB_PATH.exists():
        TEST_DB_PATH.unlink()


@pytest.fixture()
def client():
    with TestClient(app) as test_client:
        yield test_client