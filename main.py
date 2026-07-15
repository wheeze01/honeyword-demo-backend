import uuid

from fastapi import Depends, FastAPI
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

import models
from database import (
    Base,
    engine,
    get_db,
)
from schemas import LoginRequest
from services.authentication import (
    authenticate_user,
)
from services.honeyword import PasswordKind


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Honeyword Demo API",
)


@app.get("/health")
def health():
    return {
        "status": "ok",
    }


@app.post("/login")
def login(
    request: LoginRequest,
    db: Session = Depends(get_db),
):
    result = authenticate_user(
        db=db,
        user_id=request.user_id,
        password=request.password,
    )

    if not result.success:
        return JSONResponse(
            status_code=401,
            content={
                "status": 401,
                "success": False,
                "message": "로그인을 실패했습니다.",
            },
        )

    if result.access_token is None:
        return JSONResponse(
            status_code=500,
            content={
                "status": 500,
                "success": False,
                "message": "토큰 생성에 실패했습니다.",
            },
        )

    session_id = str(uuid.uuid4())

    is_genuine = (
        result.kind
        == PasswordKind.GENUINE
    )

    message = (
        "로그인을 성공했습니다."
        if is_genuine
        else "로그인을 성공했습니다. (honey)"
    )

    response = JSONResponse(
        status_code=200,
        content={
            "status": 200,
            "success": True,
            "message": message,
            "accessToken": result.access_token,
            "tokenType": "Bearer",
            "hasCookie": True,
            "sessionId": session_id,
        },
    )

    response.set_cookie(
        key="sessionId",
        value=session_id,
        max_age=3600,
        httponly=True,
        path="/",
    )

    return response


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
    )