from sqlalchemy.orm import Session
from models import User, Sweetword
import bcrypt

def get_user(db: Session, user_id: str):
    return db.query(User).filter(User.username == user_id).first()

def get_sweetwords(db: Session, user_id: int):
    return db.query(Sweetword).filter(Sweetword.user_id == user_id).all()

def verify_password(db: Session, user_id: int, password: str):
    sweetwords = get_sweetwords(db, user_id)
    
    for sw in sweetwords:
        if bcrypt.checkpw(password.encode(), sw.sweetword.encode()):
            # 앞에 True는 스위트워드에 있는가? 뒤에 is_genuine은 진짜 비밀번호인가? 허니워드인가? (T/F)
            return True, sw.is_genuine 
    
    return False, None 