from uuid import UUID

from pydantic import EmailStr
from sqlalchemy.orm import Session
from app.utilities.security import verify_password
from app.user.models.user import User


def authenticate_user(username: str, password: str, db: Session) -> User | None:
    user = db.query(User).filter(User.username == username).first()
    if not user:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user

def get_user_by_email(email: EmailStr, db: Session) -> User | None:
    user = db.query(User).filter(User.email == email).first()
    return user

def get_user_by_username(username: str, db: Session) -> User | None:
    user = db.query(User).filter(User.username == username).first()
    return user

def get_user_by_id(user_id: UUID, db: Session) -> User | None:
    user = db.query(User).filter(User.id == user_id).first()
    return user