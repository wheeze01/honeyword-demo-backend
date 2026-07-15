from datetime import datetime, timedelta
import jwt

SECRET_KEY = "honeyguard-secret-key"

def generate_jwt_token(user_id: str, is_genuine: bool):
    """
    로그인 성공 시 토큰 생성
    is_genuine = True  -> real password (REAL_~~)
    is_genuine = False -> honeyword (FAKE_~~)
    openbullet2는 REAL_ / FAKE_ 이해 못함 (그냥 문자열로 인식)
    우리는 REAL_ / FAKE_ 이걸로 진짜 비번인지, 허니워드인지 구분함
    """
    payload = {
        "user_id": user_id,
        "is_genuine": is_genuine,
        "exp": datetime.utcnow() + timedelta(hours=1)
    }
    
    token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")
    
    if is_genuine:
        # 진짜 비밀번호
        return f"REAL_{token}"
    else:
        # 허니워드
        return f"FAKE_{token}"