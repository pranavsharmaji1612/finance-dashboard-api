from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.user import UserCreate, UserOut, UserUpdate
from app.services.user_service import UserService
from app.middleware.auth import get_active_user, require_admin
from app.models.user import User

router = APIRouter(prefix="/users", tags=["User Management"])


@router.get("/", response_model=List[UserOut])
def list_users(
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    """[ADMIN] List all users."""
    return UserService.get_all_users(db)


@router.post("/", response_model=UserOut, status_code=201)
def create_user(
    data: UserCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    """[ADMIN] Create a new user with any role."""
    return UserService.create_user(db, data)


@router.get("/{user_id}", response_model=UserOut)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_active_user),
):
    """Get user by ID. Admins can view any user; others can only view themselves."""
    from app.models.user import UserRole
    from fastapi import HTTPException, status
    if current_user.role != UserRole.ADMIN and current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only view your own profile.",
        )
    return UserService.get_user_by_id(db, user_id)


@router.patch("/{user_id}", response_model=UserOut)
def update_user(
    user_id: int,
    data: UserUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
):
    """[ADMIN] Update user role or status."""
    return UserService.update_user(db, user_id, data)


@router.delete("/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """[ADMIN] Permanently delete a user."""
    return UserService.delete_user(db, user_id, current_user)
