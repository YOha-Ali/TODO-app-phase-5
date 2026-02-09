from datetime import timedelta

from fastapi import HTTPException, status
from sqlmodel import Session
from backend.src.models.user import User
from backend.src.security import verify_password, create_access_token

ACCESS_TOKEN_EXPIRE_MINUTES = 30 # From security.py, can be configured in .env

def authenticate_user(session: Session, email: str, password: str) -> User | None:
    user = session.query(User).filter(User.email == email).first()
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user

def create_user_access_token(user: User) -> str:
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    return create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
