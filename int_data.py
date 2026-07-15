from database import engine, SessionLocal, Base
from models import User, Sweetword
import bcrypt

Base.metadata.create_all(bind=engine)

db = SessionLocal()

if db.query(User).filter(User.username == "user1").first():
    print("이미 테스트 계정이 있습니다!")
    db.close()
    exit()

# 테스트용 계정 추가
users_data = [
    ("user1", [("Pass100", True), ("Pass101", False), ("Pass102", False), ("Pass103", False), ("Pass104", False)]),
    ("user2", [("Pass200", True), ("Pass201", False), ("Pass202", False), ("Pass203", False), ("Pass204", False)]),
    ("user3", [("Pass300", True), ("Pass301", False), ("Pass302", False), ("Pass303", False), ("Pass304", False)]),
    ("user4", [("Pass400", True), ("Pass401", False), ("Pass402", False), ("Pass403", False), ("Pass404", False)]),
    ("user5", [("Pass500", True), ("Pass501", False), ("Pass502", False), ("Pass503", False), ("Pass504", False)]),
    ("user6", [("Pass600", True), ("Pass601", False), ("Pass602", False), ("Pass603", False), ("Pass604", False)]),
    ("user7", [("Pass700", True), ("Pass701", False), ("Pass702", False), ("Pass703", False), ("Pass704", False)]),
    ("user8", [("Pass800", True), ("Pass801", False), ("Pass802", False), ("Pass803", False), ("Pass804", False)]),
    ("user9", [("Pass900", True), ("Pass901", False), ("Pass902", False), ("Pass903", False), ("Pass904", False)]),
    ("user10", [("Pass1000", True), ("Pass1001", False), ("Pass1002", False), ("Pass1003", False), ("Pass1004", False)]),
]

for username, sweetwords_list in users_data:
    user = User(
        username=username,
        password_hash="dummy"
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    
    for password, is_genuine in sweetwords_list:
        hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        
        sweetword = Sweetword(
            user_id=user.id,
            sweetword=hashed,
            is_genuine=is_genuine
        )
        db.add(sweetword)
    
    db.commit()
    print(f" {username} 생성 완료")

print("\n 모든 테스트 계정 생성 완료!")
db.close()