from sqlalchemy import Column, Integer, String, Boolean
from database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    password_hash = Column(String)

class Sweetword(Base):
    __tablename__ = "sweetwords"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer)
    sweetword = Column(String)       # 해시된 sweetword 저장
    is_genuine = Column(Boolean)     # True: 진짜, False: 허니워드