# Honeyword Demo Backend

Honeyword 기반 로그인 동작을 시연하기 위한 FastAPI 백엔드입니다.

이 프로젝트는 다음 세 가지 로그인 결과를 구분합니다.

- **정상 비밀번호**: 로그인 성공, `REAL_` 접두사가 붙은 JWT 반환
- **Honeyword**: 겉으로는 로그인 성공, `FAKE_` 접두사가 붙은 JWT 반환
- **잘못된 비밀번호**: HTTP `401` 반환

백엔드는 Cloudflare Pages에 배포된 프런트엔드와 연결되어, 논문 또는 연구 데모에서 정상 비밀번호·Honeyword·일반 오답의 차이를 보여주는 용도로 사용할 수 있습니다.

---

## 1. 프로젝트 목적

이 프로젝트의 목표는 단순한 로그인 서버를 제공하는 것뿐 아니라, Honeyword 관련 기능을 앞으로 쉽게 확장할 수 있는 최소한의 모듈 구조를 제공하는 것입니다.

현재 구조는 다음 원칙을 따릅니다.

- `main.py`는 HTTP 요청과 응답만 처리합니다.
- DB 조회는 `repositories.py`에 모읍니다.
- Honeyword 판정 알고리즘은 `services/honeyword.py`에 둡니다.
- 로그인 전체 흐름은 `services/authentication.py`에서 관리합니다.
- JWT 발급은 `security.py`에서 담당합니다.
- 테스트는 운영 DB와 분리된 테스트 전용 SQLite DB에서 수행합니다.

---

## 2. 전체 동작 구조

```text
Cloudflare Pages 프런트엔드
        │
        │ POST /api/login
        ▼
Cloudflare Pages Function
        │
        │ POST /login
        ▼
FastAPI 백엔드
        │
        ├─ 사용자 조회
        ├─ Sweetword 목록 조회
        ├─ bcrypt 비교
        ├─ 정상/Honeyword/오답 분류
        ├─ JWT 생성
        └─ JSON 응답 반환
```

백엔드 내부 흐름은 다음과 같습니다.

```text
main.py
  │
  ▼
services/authentication.py
  │
  ├─ repositories.py
  │    ├─ User 조회
  │    └─ Sweetword 조회
  │
  ├─ services/honeyword.py
  │    └─ 정상/Honeyword/오답 판정
  │
  └─ security.py
       └─ REAL_/FAKE_ JWT 생성
```

---

## 3. 프로젝트 구조

```text
backend/
├── main.py
├── database.py
├── models.py
├── schemas.py
├── repositories.py
├── security.py
│
├── services/
│   ├── __init__.py
│   ├── honeyword.py
│   └── authentication.py
│
├── tests/
│   ├── conftest.py
│   ├── test_honeyword.py
│   └── test_login.py
│
├── int_data.py
├── test.db
├── requirements.txt
└── README.md
```

### 파일별 역할

| 파일 | 역할 |
|---|---|
| `main.py` | FastAPI 앱, `/login`, `/health`, 쿠키 및 HTTP 응답 |
| `database.py` | SQLAlchemy Engine, Session, DB 의존성 |
| `models.py` | `User`, `Sweetword` ORM 모델 |
| `schemas.py` | FastAPI 요청 데이터 모델 |
| `repositories.py` | DB 조회 함수 |
| `security.py` | JWT 발급 |
| `services/honeyword.py` | 비밀번호 분류 알고리즘 |
| `services/authentication.py` | 로그인 전체 흐름 |
| `int_data.py` | 테스트 사용자 및 Sweetword 초기 데이터 생성 |
| `tests/conftest.py` | 테스트 DB와 TestClient 준비 |
| `tests/test_honeyword.py` | Honeyword 판정 단위 테스트 |
| `tests/test_login.py` | `/login`, `/health` API 테스트 |

---

## 4. 핵심 데이터 모델

### User

```python
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    password_hash = Column(String)
```

`password_hash`는 현재 호환성을 위해 남아 있지만, 실제 판정은 `Sweetword` 테이블에 저장된 해시들을 기준으로 수행합니다.

### Sweetword

```python
class Sweetword(Base):
    __tablename__ = "sweetwords"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer)
    sweetword = Column(String)
    is_genuine = Column(Boolean)
```

- `sweetword`: bcrypt로 해시된 정상 비밀번호 또는 Honeyword
- `is_genuine=True`: 실제 비밀번호
- `is_genuine=False`: Honeyword

현재 구조는 연구 데모용 단순 구조입니다. 실제 Honeyword 위협 모델을 엄격히 구현하려면 `is_genuine` 정보를 별도 Honeychecker로 분리하는 것이 바람직합니다.

---

## 5. 로그인 요청과 응답

### 요청

```http
POST /login
Content-Type: application/json
```

```json
{
  "user_id": "user1",
  "password": "Pass100"
}
```

### 정상 비밀번호 응답

```json
{
  "status": 200,
  "success": true,
  "message": "로그인을 성공했습니다.",
  "accessToken": "REAL_<JWT>",
  "tokenType": "Bearer",
  "hasCookie": true,
  "sessionId": "<UUID>"
}
```

HTTP 상태:

```text
200 OK
```

### Honeyword 응답

```json
{
  "status": 200,
  "success": true,
  "message": "로그인을 성공했습니다. (honey)",
  "accessToken": "FAKE_<JWT>",
  "tokenType": "Bearer",
  "hasCookie": true,
  "sessionId": "<UUID>"
}
```

HTTP 상태:

```text
200 OK
```

### 잘못된 비밀번호 응답

```json
{
  "status": 401,
  "success": false,
  "message": "로그인을 실패했습니다."
}
```

HTTP 상태:

```text
401 Unauthorized
```

### 상태 확인

```http
GET /health
```

응답:

```json
{
  "status": "ok"
}
```

---

## 6. 로그인 처리 과정

`POST /login` 요청이 들어오면 다음 순서로 처리됩니다.

### 1. FastAPI Router

`main.py`가 요청 JSON을 `LoginRequest`로 검증합니다.

```python
class LoginRequest(BaseModel):
    user_id: str
    password: str
```

### 2. Authentication Service 호출

```python
result = authenticate_user(
    db=db,
    user_id=request.user_id,
    password=request.password,
)
```

`main.py`는 bcrypt 또는 DB 쿼리 방법을 직접 알지 않습니다.

### 3. 사용자 조회

`services/authentication.py`가 `repositories.py`를 호출합니다.

```python
user = get_user_by_username(db, user_id)
```

사용자가 없으면 `INVALID` 결과를 반환합니다.

### 4. Sweetword 조회

```python
sweetwords = get_sweetwords_by_user_id(
    db,
    user.id,
)
```

### 5. 비밀번호 분류

```python
password_kind = classify_password(
    password,
    sweetwords,
)
```

결과는 다음 Enum 중 하나입니다.

```python
PasswordKind.GENUINE
PasswordKind.HONEYWORD
PasswordKind.INVALID
```

### 6. JWT 생성

정상 비밀번호 또는 Honeyword이면 JWT를 생성합니다.

```python
access_token = generate_jwt_token(
    user_id=user.username,
    is_genuine=is_genuine,
)
```

- 정상 비밀번호: `REAL_`
- Honeyword: `FAKE_`

### 7. 응답 및 쿠키 설정

`main.py`가 HTTP 상태 코드, JSON 응답, `sessionId` 쿠키를 생성합니다.

---

## 7. Honeyword 판정 로직

판정 로직은 `services/honeyword.py`에 있습니다.

```python
class PasswordKind(str, Enum):
    INVALID = "invalid"
    GENUINE = "genuine"
    HONEYWORD = "honeyword"
```

핵심 함수:

```python
def classify_password(
    password: str,
    sweetwords: Sequence[Sweetword],
) -> PasswordKind:
```

처리 방식:

1. 입력 비밀번호를 UTF-8 bytes로 변환
2. 각 Sweetword bcrypt 해시와 비교
3. 일치한 레코드의 `is_genuine` 확인
4. 결과를 `GENUINE`, `HONEYWORD`, `INVALID`로 반환

현재 구현은 첫 일치에서 즉시 반환하지 않고 모든 Sweetword를 검사합니다.

```python
for sweetword in sweetwords:
    is_match = bcrypt.checkpw(...)
```

정확히 하나만 일치했을 때만 정상 결과로 처리합니다.

```python
if len(matches) != 1:
    return PasswordKind.INVALID
```

이는 중복되거나 잘못된 데이터가 있을 때 방어적으로 실패하도록 하기 위함입니다.

---

## 8. JWT 구조

JWT 생성은 `security.py`에서 담당합니다.

JWT payload 예:

```json
{
  "user_id": "user1",
  "is_genuine": true,
  "iat": 1710000000,
  "exp": 1710003600
}
```

JWT 앞에는 로그인 유형에 따라 접두사가 붙습니다.

```text
REAL_<JWT>
FAKE_<JWT>
```

### 주의

JWT는 서명된 토큰이지 암호화된 토큰이 아닙니다. payload 내용은 클라이언트가 디코딩해서 볼 수 있습니다.

현재 `is_genuine`과 `REAL_`/`FAKE_` 구분은 연구 데모 및 기존 실험 코드와의 호환성을 위한 것입니다. 실제 운영 인증 시스템에서는 이런 판정 정보를 클라이언트에 노출하지 않는 것이 안전합니다.

---

## 9. 환경변수

### DATABASE_URL

기본값:

```text
sqlite:///./test.db
```

설정 예:

```bash
export DATABASE_URL="sqlite:////home/work/honey/backend/test.db"
```

리눅스 절대경로를 SQLite URL로 사용할 때는 슬래시가 네 개입니다.

```text
sqlite:////absolute/path/to/database.db
```

### JWT_SECRET_KEY

운영 서버에서는 반드시 32바이트 이상의 키를 사용해야 합니다.

생성:

```bash
python3 -c 'import secrets; print(secrets.token_urlsafe(48))'
```

설정:

```bash
export JWT_SECRET_KEY='생성된_긴_랜덤_문자열'
```

키 길이 확인:

```bash
python3 -c 'import os; print(len(os.environ["JWT_SECRET_KEY"].encode()))'
```

32 이상이어야 합니다.

### JWT_ALGORITHM

기본값:

```text
HS256
```

```bash
export JWT_ALGORITHM="HS256"
```

### JWT_EXPIRE_HOURS

기본값:

```text
1
```

```bash
export JWT_EXPIRE_HOURS="1"
```

---

## 10. 운영용 환경변수 파일

리눅스 서버에서는 systemd와 별도 환경변수 파일을 사용하는 것을 권장합니다.

```bash
sudo nano /etc/honeyword-api.env
```

예:

```dotenv
JWT_SECRET_KEY=<긴_랜덤_키>
JWT_ALGORITHM=HS256
JWT_EXPIRE_HOURS=1
DATABASE_URL=sqlite:////home/work/honey/backend/test.db
```

권한 제한:

```bash
sudo chmod 600 /etc/honeyword-api.env
sudo chown root:root /etc/honeyword-api.env
```

키 파일은 Git에 커밋하지 마세요.

---

## 11. 설치

### 가상환경 생성

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Conda를 사용 중이라면 기존 환경을 활성화합니다.

```bash
conda activate py310
```

### 패키지 설치

```bash
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt
```

필수 패키지는 대략 다음과 같습니다.

```text
fastapi
uvicorn
sqlalchemy
bcrypt
PyJWT
pytest
httpx
```

---

## 12. 초기 데이터 생성

`int_data.py`는 테스트용 사용자를 DB에 삽입합니다.

```bash
python3 int_data.py
```

기본 데이터 예:

| 사용자 | 정상 비밀번호 | Honeyword |
|---|---|---|
| `user1` | `Pass100` | `Pass101` ~ `Pass104` |
| `user2` | `Pass200` | `Pass201` ~ `Pass204` |
| `user3` | `Pass300` | `Pass301` ~ `Pass304` |

스크립트는 `user1`이 이미 존재하면 중복 삽입을 중단합니다.

새 데이터로 완전히 초기화하려면, DB를 백업한 뒤 삭제하고 다시 실행할 수 있습니다.

```bash
cp -a test.db "test.db.backup-$(date +%Y%m%d-%H%M%S)"
rm test.db
python3 int_data.py
```

---

## 13. 서버 실행

개발 실행:

```bash
python3 -m uvicorn \
  main:app \
  --host 127.0.0.1 \
  --port 8000 \
  --reload
```

외부에서 직접 접근하게 해야 하는 환경:

```bash
python3 -m uvicorn \
  main:app \
  --host 0.0.0.0 \
  --port 8000
```

운영에서는 일반적으로 Uvicorn을 외부에 직접 노출하기보다 Nginx, Cloudflare Tunnel 또는 다른 HTTPS 리버스 프록시 뒤에 둡니다.

Swagger UI:

```text
http://127.0.0.1:8000/docs
```

상태 확인:

```bash
curl -sS http://127.0.0.1:8000/health
```

---

## 14. curl 테스트

### 정상 비밀번호

```bash
curl -sS -i \
  -X POST \
  "http://127.0.0.1:8000/login" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user1",
    "password": "Pass100"
  }'
```

확인:

```text
HTTP 200
accessToken이 REAL_로 시작
```

### Honeyword

```bash
curl -sS -i \
  -X POST \
  "http://127.0.0.1:8000/login" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user1",
    "password": "Pass101"
  }'
```

확인:

```text
HTTP 200
accessToken이 FAKE_로 시작
```

### 잘못된 비밀번호

```bash
curl -sS -i \
  -X POST \
  "http://127.0.0.1:8000/login" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user1",
    "password": "WrongPassword"
  }'
```

확인:

```text
HTTP 401
accessToken 없음
```

---

## 15. 테스트 구조

테스트는 운영용 `test.db`를 사용하지 않습니다.

`tests/conftest.py`가 다음 테스트 DB를 생성합니다.

```text
tests/test_backend.db
```

테스트가 끝나면 자동으로 삭제됩니다.

테스트 시작 전에 환경변수가 설정됩니다.

```python
os.environ["DATABASE_URL"] = "sqlite:///..."
os.environ["JWT_SECRET_KEY"] = "32바이트 이상 테스트 키"
```

중요한 점은 `database.py`와 `main.py`가 import되기 전에 이 환경변수들이 설정되어야 한다는 것입니다.

---

## 16. 테스트 실행

전체 테스트:

```bash
python3 -m pytest -q
```

상세 출력:

```bash
python3 -m pytest -vv
```

로그인 API 테스트만:

```bash
python3 -m pytest \
  tests/test_login.py \
  -vv
```

Honeyword 판정 테스트만:

```bash
python3 -m pytest \
  tests/test_honeyword.py \
  -vv
```

특정 Honeyword 로그인 테스트만:

```bash
python3 -m pytest \
  tests/test_login.py::test_login_with_honeyword \
  -vv
```

정상 결과 예:

```text
6 passed
```

### 현재 보호되는 API 계약

테스트는 다음 규칙을 자동으로 검증합니다.

```text
정상 비밀번호 → HTTP 200 + REAL_
Honeyword     → HTTP 200 + FAKE_
오답          → HTTP 401
없는 사용자   → HTTP 401
password 누락 → HTTP 422
/health       → HTTP 200
```

Cloudflare 프런트엔드는 이 계약에 의존합니다.

---

## 17. Cloudflare 프런트엔드 연동

Cloudflare Pages Function의 환경변수는 기존 백엔드 `/login` 주소를 가리킵니다.

```text
BACKEND_LOGIN_URL=https://<backend-domain>/login
```

프런트엔드 흐름:

```text
브라우저
→ POST /api/login
→ Cloudflare Pages Function
→ POST https://<backend-domain>/login
→ REAL_/FAKE_/401 분류
→ Researcher Console에 표시
```

백엔드 API 주소와 응답 계약을 유지하면 프런트엔드 수정은 필요하지 않습니다.

---

## 18. 어디를 수정해야 하는가

### Honeyword 판정 알고리즘을 바꾸고 싶을 때

수정 파일:

```text
services/honeyword.py
```

예:

- bcrypt 대신 Argon2 사용
- Sweetword 순서 무작위화
- 새로운 판정 알고리즘 추가
- 별도 Honeychecker 호출
- 사용자별 판정 정책 추가

변경 후 반드시 실행:

```bash
python3 -m pytest \
  tests/test_honeyword.py \
  tests/test_login.py \
  -vv
```

---

### 로그인 처리 순서를 바꾸고 싶을 때

수정 파일:

```text
services/authentication.py
```

예:

- 로그인 시도 제한
- Honeyword 경보 서비스 호출
- 감사 로그 저장
- 세션 정책 추가
- 로그인 결과에 추가 정보 포함

이 파일은 다음 흐름을 관리합니다.

```text
사용자 조회
→ Sweetword 조회
→ 비밀번호 분류
→ JWT 생성
```

---

### DB 조회 방식을 바꾸고 싶을 때

수정 파일:

```text
repositories.py
```

예:

- 사용자 검색 조건 변경
- Sweetword 정렬 변경
- PostgreSQL 전환
- 별도 DB 또는 Honeychecker 조회
- Soft delete 조건 추가

인증 알고리즘과 HTTP 응답 코드는 수정하지 않아도 됩니다.

---

### DB 연결 설정을 바꾸고 싶을 때

수정 파일:

```text
database.py
```

또는 환경변수:

```text
DATABASE_URL
```

예:

```bash
export DATABASE_URL="postgresql+psycopg://user:password@host/dbname"
```

PostgreSQL로 변경할 경우 해당 DB 드라이버도 설치해야 합니다.

---

### JWT 정책을 바꾸고 싶을 때

수정 파일:

```text
security.py
```

예:

- 만료시간 변경
- 알고리즘 변경
- payload claim 추가
- `REAL_`/`FAKE_` 정책 변경
- 토큰 발급기를 외부 서비스로 교체

주의: `REAL_`/`FAKE_` 접두사를 바꾸면 Cloudflare Pages Function의 분류 로직도 함께 수정해야 합니다.

---

### API 주소 또는 응답 형식을 바꾸고 싶을 때

수정 파일:

```text
main.py
```

예:

- `/login`을 `/api/login`으로 변경
- 응답 필드명 변경
- 쿠키 설정 변경
- HTTP 상태 코드 변경

주의: 다음 항목을 바꾸면 프런트엔드와 테스트도 함께 변경해야 합니다.

```text
/login
accessToken
REAL_
FAKE_
success
message
HTTP 200
HTTP 401
```

---

### 요청 필드를 바꾸고 싶을 때

수정 파일:

```text
schemas.py
```

현재 요청:

```json
{
  "user_id": "user1",
  "password": "Pass100"
}
```

예를 들어 `user_id`를 `username`으로 변경하면 다음도 함께 수정해야 합니다.

```text
main.py
services/authentication.py
Cloudflare Pages Function
프런트엔드 app.js
tests/test_login.py
```

---

### 사용자 또는 Sweetword 컬럼을 바꾸고 싶을 때

수정 파일:

```text
models.py
```

테이블 구조를 바꾸면 `Base.metadata.create_all()`만으로 기존 DB가 자동 마이그레이션되지는 않습니다.

테스트 DB만 사용하는 초기 단계라면 DB를 삭제 후 재생성할 수 있습니다.

운영 데이터가 있다면 Alembic 같은 마이그레이션 도구를 사용해야 합니다.

---

### 테스트 사용자를 바꾸고 싶을 때

수정 파일:

```text
int_data.py
```

프런트엔드의 Demo Scenario 버튼도 같은 계정을 사용한다면 프런트엔드의 `public/app.js`도 함께 수정합니다.

---

## 19. 새 기능 추가 예시

### Honeyword 감지 경보

새 파일:

```text
services/alerting.py
```

예시 인터페이스:

```python
class AlertService:
    def honeyword_detected(
        self,
        username: str,
    ) -> None:
        ...
```

`services/authentication.py`에서:

```python
if password_kind == PasswordKind.HONEYWORD:
    alert_service.honeyword_detected(
        user.username
    )
```

실제 Slack, 이메일, DB 저장 등은 `alerting.py`에 둡니다.

---

### 로그인 감사 로그

새 파일:

```text
services/audit.py
```

예시:

```python
def record_login_attempt(
    username: str,
    result: PasswordKind,
) -> None:
    ...
```

주의: 평문 비밀번호를 로그에 남기면 안 됩니다.

---

### 별도 Honeychecker

권장 구조 예:

```text
services/honeychecker.py
```

```python
class HoneycheckerClient:
    def check(
        self,
        user_id: int,
        matched_sweetword_id: int,
    ) -> PasswordKind:
        ...
```

이 경우 `services/honeyword.py`는 일치한 Sweetword ID를 찾고, 실제 여부는 Honeychecker가 판단하도록 바꿀 수 있습니다.

---

## 20. systemd 운영 예시

환경변수 파일:

```text
/etc/honeyword-api.env
```

서비스 파일 예:

```ini
[Unit]
Description=Honeyword FastAPI Server
After=network.target

[Service]
User=work
WorkingDirectory=/home/work/honey/backend
EnvironmentFile=/etc/honeyword-api.env
ExecStart=/home/work/miniconda3/envs/py310/bin/python \
    -m uvicorn main:app \
    --host 127.0.0.1 \
    --port 8000
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
```

설정 반영:

```bash
sudo systemctl daemon-reload
sudo systemctl restart honeyword-api
```

상태 확인:

```bash
sudo systemctl status \
  honeyword-api \
  --no-pager
```

로그 확인:

```bash
sudo journalctl \
  -u honeyword-api \
  -n 100 \
  --no-pager
```

실시간 로그:

```bash
sudo journalctl \
  -u honeyword-api \
  -f
```

---

## 21. 배포 전 확인 순서

권장 순서:

```text
1. Python 문법 검사
2. pytest 전체 통과
3. 8001 포트에서 임시 서버 실행
4. curl로 세 시나리오 확인
5. 운영 서비스 재시작
6. /health 확인
7. 공개 백엔드 URL 확인
8. Cloudflare Pages에서 최종 테스트
```

문법 검사:

```bash
python3 -m compileall \
  main.py \
  database.py \
  models.py \
  repositories.py \
  schemas.py \
  security.py \
  services
```

테스트:

```bash
python3 -m pytest -q
```

임시 서버:

```bash
python3 -m uvicorn \
  main:app \
  --host 127.0.0.1 \
  --port 8001
```

---

## 22. 트러블슈팅

### `InsecureKeyLengthWarning`

원인:

```text
JWT_SECRET_KEY가 32바이트보다 짧음
```

해결:

```bash
python3 -c 'import secrets; print(secrets.token_urlsafe(48))'
```

생성된 값을 `JWT_SECRET_KEY`로 설정합니다.

---

### `ModuleNotFoundError: No module named 'services'`

프로젝트 루트에서 실행하고 있는지 확인합니다.

```bash
pwd
ls
```

다음 파일이 있어야 합니다.

```text
services/__init__.py
```

서버 실행도 프로젝트 루트에서 수행합니다.

```bash
python3 -m uvicorn main:app --reload
```

---

### 테스트가 운영 DB를 건드리는 것 같음

`tests/conftest.py`에서 환경변수 설정이 import보다 먼저 있는지 확인합니다.

올바른 순서:

```python
os.environ["DATABASE_URL"] = ...

from database import ...
from main import app
```

잘못된 순서:

```python
from main import app

os.environ["DATABASE_URL"] = ...
```

---

### Cloudflare 페이지에서 `Backend URL is not configured`

Cloudflare Pages 프로젝트의 Production 환경에 다음 변수가 있는지 확인합니다.

```text
BACKEND_LOGIN_URL
```

값에는 `/login`까지 포함되어야 합니다.

```text
https://<backend-domain>/login
```

---

### Cloudflare 페이지에서 백엔드 연결 실패

확인 항목:

```text
백엔드 공개 URL이 HTTPS인지
FastAPI 서비스가 실행 중인지
Nginx 또는 방화벽 설정
BACKEND_LOGIN_URL 오타
/login 경로 누락
```

백엔드 직접 확인:

```bash
curl -i https://<backend-domain>/health
```

```bash
curl -i \
  -X POST \
  https://<backend-domain>/login \
  -H "Content-Type: application/json" \
  -d '{"user_id":"user1","password":"Pass100"}'
```

---

### Honeyword가 `unknown`으로 표시됨

Cloudflare Function은 다음 접두사를 사용해 분류합니다.

```text
REAL_
FAKE_
```

`security.py`의 접두사 또는 응답 필드 `accessToken`이 바뀌지 않았는지 확인합니다.

---

## 23. 보안 주의사항

### 평문 비밀번호 로그 금지

다음 코드를 추가하지 마세요.

```python
print(password)
logger.info(password)
logger.info(request)
```

요청 객체 전체를 기록하면 평문 비밀번호가 포함될 수 있습니다.

로그에는 결과와 식별자만 기록하는 것이 좋습니다.

```python
logger.info(
    "login_result user=%s kind=%s",
    user_id,
    password_kind.value,
)
```

### JWT 키 Git 커밋 금지

다음 파일 또는 값을 Git에 올리지 마세요.

```text
.env
/etc/honeyword-api.env
실제 JWT_SECRET_KEY
```

### SQLite 권한

운영 SQLite 파일은 불필요한 사용자에게 읽기 권한을 주지 않는 것이 좋습니다.

```bash
chmod 600 test.db
```

실행 사용자에게 소유권을 부여합니다.

### 실제 서비스 비밀번호 입력 금지

이 시스템은 공개 연구 데모이므로 프런트엔드에 다음 안내를 유지해야 합니다.

```text
실제 서비스에서 사용하는 비밀번호를 입력하지 마세요.
제공된 데모 계정만 사용하세요.
```

### 현재 Honeychecker 구조의 한계

현재 DB에는 다음 값이 함께 있습니다.

```text
sweetword hash
is_genuine
```

DB 전체가 탈취되면 공격자가 실제 비밀번호 행을 구분할 수 있습니다.

논문 위협 모델이 비밀번호 DB 탈취를 포함한다면 최종 버전에서는 `is_genuine` 정보를 별도 Honeychecker에 분리해야 합니다.

---

## 24. 코드 변경 체크리스트

코드를 수정한 후 최소한 다음을 수행하세요.

```bash
python3 -m compileall \
  main.py \
  database.py \
  models.py \
  repositories.py \
  schemas.py \
  security.py \
  services
```

```bash
python3 -m pytest -q
```

그리고 다음 세 요청을 확인합니다.

```text
user1 / Pass100       → REAL_
user1 / Pass101       → FAKE_
user1 / WrongPassword → HTTP 401
```

Cloudflare 페이지에서도 같은 세 시나리오를 확인합니다.

---

## 25. API 호환성 체크리스트

Cloudflare 프런트엔드를 수정하지 않고 유지하려면 다음 계약을 지켜야 합니다.

```text
[ ] POST /login 경로 유지
[ ] 요청 필드 user_id 유지
[ ] 요청 필드 password 유지
[ ] 성공 시 HTTP 200
[ ] 실패 시 HTTP 401
[ ] 응답 필드 success 유지
[ ] 응답 필드 accessToken 유지
[ ] 정상 JWT 접두사 REAL_ 유지
[ ] Honeyword JWT 접두사 FAKE_ 유지
```

이 중 하나를 바꾸면 다음도 함께 수정해야 합니다.

```text
Cloudflare Pages Function
프런트엔드 JavaScript
tests/test_login.py
README API 문서
```

---

## 26. 권장 향후 개선

현재 구조를 유지하면서 다음 순서로 발전시키는 것을 권장합니다.

1. `is_genuine` 정보를 별도 Honeychecker로 분리
2. Honeyword 감지 경보 서비스 추가
3. 로그인 시도 및 감지 이벤트 감사 로그
4. Rate limiting
5. SQLite에서 PostgreSQL로 전환
6. Alembic DB migration 도입
7. JWT 분류 정보의 클라이언트 노출 제거
8. 운영용 및 논문 데모용 API 분리
9. CI에서 pytest 자동 실행
10. 배포 버전과 Git tag 고정

---

## 27. 빠른 시작 요약

```bash
cd /home/work/honey/backend
conda activate py310
```

환경변수:

```bash
export DATABASE_URL="sqlite:////home/work/honey/backend/test.db"
export JWT_SECRET_KEY="<32바이트 이상의 키>"
export JWT_ALGORITHM="HS256"
export JWT_EXPIRE_HOURS="1"
```

데이터 초기화:

```bash
python3 int_data.py
```

테스트:

```bash
python3 -m pytest -q
```

서버 실행:

```bash
python3 -m uvicorn \
  main:app \
  --host 127.0.0.1 \
  --port 8000
```

상태 확인:

```bash
curl http://127.0.0.1:8000/health
```

정상 로그인:

```bash
curl -X POST \
  http://127.0.0.1:8000/login \
  -H "Content-Type: application/json" \
  -d '{"user_id":"user1","password":"Pass100"}'
```

Honeyword:

```bash
curl -X POST \
  http://127.0.0.1:8000/login \
  -H "Content-Type: application/json" \
  -d '{"user_id":"user1","password":"Pass101"}'
```

오답:

```bash
curl -i -X POST \
  http://127.0.0.1:8000/login \
  -H "Content-Type: application/json" \
  -d '{"user_id":"user1","password":"WrongPassword"}'
```

---

## 28. 라이선스 및 연구용 사용

이 프로젝트가 논문 아티팩트로 공개되는 경우 다음을 함께 제공하는 것이 좋습니다.

- 소스 코드 라이선스
- 논문 제목 및 저자
- 공개 데모 URL
- 백엔드 API 버전
- Git tag 또는 commit hash
- 테스트 실행 방법
- 데모 계정 안내
- 개인정보 및 로그 정책
- 실제 비밀번호 입력 금지 안내

논문 제출 시점의 코드는 Git tag로 고정할 수 있습니다.

```bash
git tag -a v1.0.0-paper \
  -m "Version used in the paper"

git push origin v1.0.0-paper
```
