from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.user import UserCreate, TokenOut, LoginRequest, UserOut
from app.services.user_service import UserService
from app.middleware.auth import get_active_user
from app.models.user import User

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserOut, status_code=201)
def register(data: UserCreate, db: Session = Depends(get_db)):
    """
    Register a new user.
    - Default role is **viewer**
    - Only admins should create analyst/admin users (enforced via separate user-management endpoint)
    """
    return UserService.create_user(db, data)


@router.post("/login", response_model=TokenOut)
def login(data: LoginRequest, db: Session = Depends(get_db)):
    """Authenticate and receive a JWT Bearer token."""
    user = UserService.authenticate(db, data.email, data.password)
    token = UserService.get_token(user)
    return TokenOut(access_token=token, user=user)


@router.get("/me", response_model=UserOut)
def me(current_user: User = Depends(get_active_user)):
    """Returns the currently logged-in user's profile."""
    return current_user
