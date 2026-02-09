from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session, SQLModel # Import SQLModel for Token model

from backend.src.database import get_session
from backend.src.models.user import UserCreate, UserPublic, User
from backend.src.services.user_service import create_user, get_user_by_email
from backend.src.services.auth_service import authenticate_user, create_user_access_token
from backend.src.security import create_access_token # Using create_access_token from security directly for now
from backend.src.dependencies import get_current_user # Import get_current_user

router = APIRouter()

# Placeholder for Token model from OpenAPI
class Token(SQLModel):
    access_token: str
    token_type: str

@router.post("/register", response_model=UserPublic, status_code=status.HTTP_201_CREATED)
def register_user(user_create: UserCreate, session: Session = Depends(get_session)):
    db_user = get_user_by_email(email=user_create.email, session=session)
    if db_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")
    
    user = create_user(user_create=user_create, session=session)
    return user

@router.post("/login", response_model=Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), session: Session = Depends(get_session)):
    user = authenticate_user(session, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_user_access_token(user)
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/logout")
async def logout(current_user: User = Depends(get_current_user)):
    # In a JWT-based system, logout usually means client-side token deletion.
    # For server-side invalidation, a token blacklist mechanism would be needed.
    # For now, simply confirming successful authentication is sufficient for "logout".
    return {"message": f"User {current_user.email} logged out successfully."}
