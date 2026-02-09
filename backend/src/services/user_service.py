from sqlmodel import Session
from backend.src.models.user import User, UserCreate
from backend.src.security import get_password_hash

def create_user(*, user_create: UserCreate, session: Session) -> User:
    hashed_password = get_password_hash(user_create.password)
    user = User(email=user_create.email, hashed_password=hashed_password)
    session.add(user)
    session.commit()
    session.refresh(user)
    return user

def get_user_by_email(*, email: str, session: Session) -> User | None:
    return session.query(User).filter(User.email == email).first()
