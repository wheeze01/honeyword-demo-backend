import os
from pathlib import Path

from dotenv import load_dotenv


# config.py가 위치한 백엔드 프로젝트 루트
BASE_DIR = Path(__file__).resolve().parent

# 프로젝트 루트의 .env를 읽습니다.
# override=False:
# systemd나 셸에서 이미 설정한 환경변수가 있으면
# .env보다 기존 환경변수를 우선합니다.
load_dotenv(
    dotenv_path=BASE_DIR / ".env",
    override=False,
)


# ---------------------------------------------------------
# Database
# ---------------------------------------------------------

# 환경변수가 없으면 프로젝트 루트의 test.db 사용
DEFAULT_DATABASE_PATH = BASE_DIR / "test.db"

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    f"sqlite:///{DEFAULT_DATABASE_PATH}",
)


# ---------------------------------------------------------
# JWT
# ---------------------------------------------------------

# 비밀 키에는 기본값을 두지 않습니다.
# 설정이 누락되면 서버가 시작되지 않도록 합니다.
JWT_SECRET_KEY = os.environ["JWT_SECRET_KEY"]

JWT_ALGORITHM = os.getenv(
    "JWT_ALGORITHM",
    "HS256",
)

try:
    JWT_EXPIRE_HOURS = int(
        os.getenv(
            "JWT_EXPIRE_HOURS",
            "1",
        )
    )
except ValueError as exc:
    raise RuntimeError(
        "JWT_EXPIRE_HOURS must be an integer."
    ) from exc


# HS256 키 길이 검증
if len(JWT_SECRET_KEY.encode("utf-8")) < 32:
    raise RuntimeError(
        "JWT_SECRET_KEY must be at least 32 bytes long."
    )

if JWT_EXPIRE_HOURS <= 0:
    raise RuntimeError(
        "JWT_EXPIRE_HOURS must be greater than zero."
    )