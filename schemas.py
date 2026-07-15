from pydantic import BaseModel

class LoginRequest(BaseModel):
    user_id: str
    password: str

# LoginResponse 지움 (JSONResponse로 직접 반환. status_code 직접 설정하기 위해서 바꿈.)