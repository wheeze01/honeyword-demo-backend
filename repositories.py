from sqlalchemy.orm import Session

from models import Sweetword, User


def get_user_by_username(
    db: Session,
    username: str,
) -> User | None:
    return (
        db.query(User)
        .filter(User.username == username)
        .first()
    )


def get_sweetwords_by_user_id(
    db: Session,
    user_id: int,
) -> list[Sweetword]:
    return (
        db.query(Sweetword)
        .filter(Sweetword.user_id == user_id)
        .order_by(Sweetword.id.asc())
        .all()
    )